from dataclasses import dataclass
from typing import List, Optional, Tuple
import requests
import json
from ruamel import yaml

GNS3_SERVER = "192.168.254.254"
GNS3_PORT = 3080
VEOS_IMAGE_NAME = "vEOS64-lab-4.32.0.1F"
CLOUD_GATEWAY_PORT = "br100"


@dataclass
class Node:
    avd_id: int
    hostname: str
    gns3_uuid: Optional[str] = None


@dataclass
class Link:
    src_hostname: str
    src_id: int
    src_port: str
    dst_hostname: str
    dst_id: int
    dst_port: str
    src_gns3_uuid: Optional[str] = None
    dst_gns3_uuid: Optional[str] = None
    gns3_uuid: Optional[str] = None


class GNS3Exeception(Exception):
    pass


class GNS3:
    host: str
    port: str

    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = str(port)

    def get_templates(self) -> dict:
        return self._get("v2/templates")

    def find_template_id(self, template_name: str) -> Optional[str]:
        for t in self.get_templates():
            if template_name == t["name"]:
                return t["template_id"]
        return None

    # Projects
    def get_projects(self) -> dict:
        return self._get("v2/projects")

    def add_project(self, name: str) -> dict:
        return self._post("v2/projects", data={"name": name})

    def delete_project(self, project_id: str) -> bool:
        return self._delete(f"v2/projects/{project_id}")

    # NODES
    def get_nodes(self, project_id: str) -> dict:
        return self._get(f"v2/projects/{project_id}/nodes")

    def add_node(self, project_id: str, name: str, template_id: str, id: Optional[int] = None) -> dict:
        """
        Adds a node and returns the node information.
        The ID field is used to set the base MAC address for ZTP if it is set.
        """
        # A nice intial grid layout based on ID
        if id is not None:
            x_offset = -995 + (id * 100)
            y_offset = 0
        else:
            x_offset = -995
            y_offset = -495
        data = {
            "compute_id": "local",
            "name": name,
            "x": x_offset,
            "y": y_offset,
        }
        node_data = self._post(f"v2/projects/{project_id}/templates/{template_id}", data=data)
        if id is not None:
            data["properties"] = {
                "mac_address": f"02:00:01:{id:02}:00:00",
            }
            node_id = node_data.get("node_id")
            node_data = self._put(f"v2/projects/{project_id}/nodes/{node_id}", data=data)
        return node_data

    def get_links(self, project_id: str) -> dict:
        return self._get(f"v2/projects/{project_id}/links")

    def add_link(
        self,
        project_id: str,
        source_node_uuid: str,
        source_port: str,
        target_node_uuid: str,
        target_port: str,
        hidden: bool = False,
    ) -> dict:
        """Adds a link between two nodes. May be set to invisible."""
        data = {
            "nodes": [
                {"adapter_number": int(source_port), "node_id": source_node_uuid, "port_number": 0},
                {"adapter_number": int(target_port), "node_id": target_node_uuid, "port_number": 0},
            ]
        }
        if hidden:
            data["link_style"] = {"color": "#000000", "type": 0, "width": 2}
        else:
            data["link_style"] = {"color": "#000000", "type": 1, "width": 1}
        return self._post(f"v2/projects/{project_id}/links", data=data)

    def _get(self, api_path: str) -> dict:
        r = requests.get(f"http://{self.host}:{self.port}/{api_path}")
        return r.json()

    def _post(self, api_path: str, data: dict) -> dict:
        r = requests.post(f"http://{self.host}:{self.port}/{api_path}", data=json.dumps(data))
        return r.json()

    def _put(self, api_path: str, data: dict) -> dict:
        r = requests.put(f"http://{self.host}:{self.port}/{api_path}", data=json.dumps(data))
        return r.json()

    def _delete(self, api_path: str) -> bool:
        """Deletes a project, returns True if project was deleted."""
        r = requests.delete(f"http://{self.host}:{self.port}/{api_path}")
        return r.status_code == 204


def load_avd_topo(filename: str) -> Tuple[List[Node], List[Link]]:
    # Read in the MPLS YAML... this is janky but pulling data out of Ansible vars is hard
    with open(filename) as stream:
        y = yaml.YAML(typ="safe", pure=True)
        avd_data = y.load(stream)

    node_types = []
    for key in avd_data.get("node_type_keys"):
        node_types.append(key.get("key"))
    node_id_map = {}
    for node_type in node_types:
        node_data = avd_data.get(node_type, None)
        if node_data is not None:
            for node in node_data.get("nodes"):
                node_id_map[node.get("name")] = node.get("id")
                # TODO: Future support for node groups
    nodes = []
    for hostname, avd_id in node_id_map.items():
        nodes.append(Node(hostname=hostname, avd_id=avd_id))

    # Build Links
    links = []
    for link in avd_data.get("core_interfaces").get("p2p_links"):
        # TODO: Links without port-channels
        entries = []
        for host, interfaces in link.get("port_channel").get("nodes_child_interfaces").items():
            entries.append({"host": host, "interfaces": interfaces})
        src = entries[0]
        dst = entries[1]
        for idx, interface in enumerate(src["interfaces"]):
            links.append(
                Link(
                    src_hostname=src["host"],
                    src_id=node_id_map[src["host"]],
                    src_port=interface,
                    dst_hostname=dst["host"],
                    dst_id=node_id_map[dst["host"]],
                    dst_port=dst["interfaces"][idx],
                )
            )
    return (nodes, links)


(nodes, links) = load_avd_topo("../group_vars/MPLS.yml")

gns3 = GNS3(host="192.168.254.254", port=3080)
project_id = None
for project in gns3.get_projects():
    if project.get("name") == "open_access_middle_mile":
        gns3.delete_project(project_id=project.get("project_id"))

project = gns3.add_project(name="open_access_middle_mile")
project_id = project.get("project_id")

for template in gns3.get_templates():
    if template.get("name") == VEOS_IMAGE_NAME:
        template_id = template.get("template_id")
    if template.get("name") == "Cloud":
        cloud_template_id = template.get("template_id")

if template_id is None or cloud_template_id is None:
    raise GNS3Exeception("Could not find vEOS or Cloud Templates")

# Build GNS3 Management Node and wire into the cloud
mgmt_node = gns3.add_node(project_id=project_id, name="MGMT", id=0, template_id=template_id)
cloud_node = gns3.add_node(project_id=project_id, name="Mgmt_Gateway", template_id=cloud_template_id)

for port in cloud_node.get("ports"):
    if port.get("name") == "br100":
        cloud_target_port = port.get("port_number")
if cloud_target_port is None:
    raise GNS3Exeception(f"Could not find cloud gateway port: {CLOUD_GATEWAY_PORT}")
gns3.add_link(
    project_id=project_id,
    source_node_uuid=mgmt_node.get("node_id"),
    source_port=56,
    target_node_uuid=cloud_node.get("node_id"),
    target_port=cloud_target_port,
    hidden=False,
)

for node in nodes:
    result = gns3.add_node(project_id=project_id, name=node.hostname, id=node.avd_id, template_id=template_id)
    node.gns3_uuid = result.get("node_id")

# Build GNS3 Management Links from every AVD node to the Management Switch
mgmt_switch_idx = 1
for node in nodes:
    l = gns3.add_link(
        project_id=project_id,
        source_node_uuid=node.gns3_uuid,
        source_port=0,
        target_node_uuid=mgmt_node.get("node_id"),
        target_port=mgmt_switch_idx,
        hidden=True,
    )
    mgmt_switch_idx += 1


def clean_int_name(interface_name: str) -> str:
    return interface_name.replace("/1", "").replace("Ethernet", "").replace("e", "").replace("E", "")

# Build GNS3 Links from AVD Data
node_data = gns3.get_nodes(project_id=project_id)
for link in links:
    # Clean up AVD interface names to match GNS3 adapter numbers, adapter 0 is management
    link.src_port = clean_int_name(link.src_port)
    link.dst_port = clean_int_name(link.dst_port)
    # Hydrate node UUID data into the links
    for node in node_data:
        if link.src_hostname == node.get("name"):
            link.src_gns3_uuid = node.get("node_id")
        if link.dst_hostname == node.get("name"):
            link.dst_gns3_uuid = node.get("node_id")

    # Push the link into the topology
    l = gns3.add_link(
        project_id=project_id,
        source_node_uuid=link.src_gns3_uuid,
        source_port=link.src_port,
        target_node_uuid=link.dst_gns3_uuid,
        target_port=link.dst_port,
        hidden=False,
    )

print(f"GNS3 Provisioning Complete! Project ID: {project_id}")
