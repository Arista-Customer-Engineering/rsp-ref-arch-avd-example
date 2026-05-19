from __future__ import annotations
import csv
import argparse
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from ruamel.yaml import YAML
from ruamel.yaml.scalarstring import DoubleQuotedScalarString
from pathlib import Path
from operator import attrgetter
import logging
import sys

logging.basicConfig(format="%(message)s", level=logging.DEBUG)

# Platform Definitions
# ---------------------
# Add more platforms as required. Notice that we must define _ALL_ possible
# port speeds for the appopriate set of ports. Overlaps in this dictionary
# are allowed since the auto-wiring checks for the consumption based on the
# interface name alone (Ethernet1/1 at 10G won't allow Ethernet1/1 at 100G).
#
# Breakouts
# ---------------------
# Right now we don't have logic for breakouts and such, define them manually
# in the digram if you need things like Ethernet1/3 or whatever. Auto-wiring
# doesn't and can't really understand the need for breakouts without metadata.
#
PLATFORM_INTERFACES = {
    # 7200 AWE Appliances
    "7230R-4TX-4S": {
        10: [f"Ethernet{i}" for i in range(1, 8)],
    },
    # 7280 Jericho2 Platforms
    "7280CR3-36S": {
        10: [f"Ethernet{i}/1" for i in range(1, 25)],
        25: [f"Ethernet{i}/1" for i in range(1, 25)],
        100: [f"Ethernet{i}/1" for i in range(1, 25)],
        200: [f"Ethernet{i}/1" for i in range(25, 33, 2)],
        400: [f"Ethernet{i}/1" for i in range(33, 36, 2)],
    },
    "7280CR3K-36S": {
        10: [f"Ethernet{i}/1" for i in range(1, 25)],
        25: [f"Ethernet{i}/1" for i in range(1, 25)],
        100: [f"Ethernet{i}/1" for i in range(1, 25)],
        200: [f"Ethernet{i}/1" for i in range(25, 33, 2)],
        400: [f"Ethernet{i}/1" for i in range(33, 36, 2)],
    },
    "7280CR3-36A": {
        10: [f"Ethernet{i}/1" for i in range(1, 25)],
        25: [f"Ethernet{i}/1" for i in range(1, 25)],
        100: [f"Ethernet{i}/1" for i in range(1, 25)],
        200: [f"Ethernet{i}/1" for i in range(25, 33, 2)],
        400: [f"Ethernet{i}/1" for i in range(33, 36, 2)],
    },
    "7280CR3K-36A": {
        10: [f"Ethernet{i}/1" for i in range(1, 25)],
        25: [f"Ethernet{i}/1" for i in range(1, 25)],
        100: [f"Ethernet{i}/1" for i in range(1, 25)],
        200: [f"Ethernet{i}/1" for i in range(25, 33, 2)],
        400: [f"Ethernet{i}/1" for i in range(33, 36, 2)],
    },
    "7280SR3K-48YC8": {
        10: [f"Ethernet{i}" for i in range(1, 49)],
        25: [f"Ethernet{i}" for i in range(1, 49)],
        100: [f"Ethernet{i}/1" for i in range(49, 57)],
    },
    "7280SR3-48YC8": {
        10: [f"Ethernet{i}" for i in range(1, 49)],
        25: [f"Ethernet{i}" for i in range(1, 49)],
        100: [f"Ethernet{i}/1" for i in range(49, 57)],
    },
    "7280SR3-40YC6": {
        10: [f"Ethernet{i}" for i in range(1, 41)],
        25: [f"Ethernet{i}" for i in range(1, 41)],
        100: [f"Ethernet{i}/1" for i in range(41, 47)],
    },
    # 7050 Datacenter Switches
    "7050SX3-24YC4C-S": {
        10: [f"Ethernet{i}" for i in range(1, 41)],
        25: [f"Ethernet{i}" for i in range(1, 41)],
        100: [f"Ethernet{i}/1" for i in range(41, 47)],
    },
    "7050SX3-48C8C": {
        10: [f"Ethernet{i}" for i in range(1, 49)],
        100: [f"Ethernet{i}/1" for i in range(49, 57)],
    },
    "7050SX3-48YC8C": {
        10: [f"Ethernet{i}" for i in range(1, 49)],
        25: [f"Ethernet{i}" for i in range(1, 49)],
        100: [f"Ethernet{i}/1" for i in range(49, 57)],
    },
    # 720 Campus Switches
    # TODO
    # 710 Campus Switches
    # TODO
}


# Dictionary of supported node types and what the EVPN role is.
NODE_TYPE_KEYS = {
    "pe_full": "client",
    "pe_partial": "client",
    "pe_rr": "server",
    "awe_rr": "server",
}

class LucidImportException(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.__suppress_context__ = True
        sys.tracebacklimit = 0


@dataclass
class LucidRow:
    id: str
    name: str
    shape_library: str
    page_id: str
    contained_by: str
    group: str
    line_source: str
    line_destination: str
    source_arrow: str
    destination_arrow: str
    status: str
    text_area_1: str
    text_area_2: str
    text_area_3: str
    comments: str

    @staticmethod
    def from_csv_row(input: dict) -> LucidRow:
        return LucidRow(
            id=input.get("Id", "").replace("\u2028", "\n"),
            name=input.get("Name", "").replace("\u2028", "\n"),
            shape_library=input.get("Shape Library", "").replace("\u2028", "\n"),
            page_id=input.get("Page ID", "").replace("\u2028", "\n"),
            contained_by=input.get("Contained By", "").replace("\u2028", "\n"),
            group=input.get("Group", "").replace("\u2028", "\n"),
            line_source=input.get("Line Source", "").replace("\u2028", "\n"),
            line_destination=input.get("Line Destination", "").replace("\u2028", "\n"),
            source_arrow=input.get("Source Arrow", "").replace("\u2028", "\n"),
            destination_arrow=input.get("Destination Arrow", "").replace("\u2028", "\n"),
            status=input.get("Status", "").replace("\u2028", "\n"),
            text_area_1=input.get("Text Area 1", "").replace("\u2028", "\n"),
            text_area_2=input.get("Text Area 2", "").replace("\u2028", "\n"),
            text_area_3=input.get("Text Area 3", "").replace("\u2028", "\n"),
            comments=input.get("Comments", "").replace("\u2028", "\n"),
        )


class LucidCSV:
    entries: Dict[str, LucidRow]

    def __init__(self, filename: str):
        with open(filename, newline="") as csvfile:
            csv_rows = list(csv.DictReader(csvfile, delimiter=",", quotechar='"'))
            entries = {}
            for row in csv_rows:
                r = LucidRow.from_csv_row(row)
                entries[r.id] = r
        self.entries = entries


@dataclass
class Node:
    lucid_id: int
    avd_id: Optional[int]
    hostname: str
    type: str
    used_links: List[str]
    platform: Optional[str]

    @staticmethod
    def from_lucid_row(row: LucidRow) -> Node:
        lucid_id = int(row.id)
        try:
            values = row.text_area_1.replace('"', "").split("\n")
            # Filter out annotations and such that don't have any models in them.
            return Node(
                lucid_id=lucid_id,
                avd_id=None,
                hostname=values[0],
                platform=Node._get_platform(values),
                type=Node._get_type(values),
                used_links=[],
            )
        except IndexError:
            raise LucidImportException(f"Node ID ${id} doesn't contain all the required attributes. Raw Dump: {row}")

    @staticmethod
    def _get_platform(values: List[str]):
        try:
            return values[1]
        except IndexError:
            return None

    @staticmethod
    def _get_type(values: List[str]):
        try:
            return values[2].lower()
        except IndexError:
            return "pe"

    def wire_next_link(self, target_node: Node) -> Tuple[List[str], List[str]]:
        if self.platform is None:
            raise LucidImportException("Auto-link failed for source device {self.hostname}. No platform was set.")
        source_port_data = None
        target_port_data = None
        for platform, ports in PLATFORM_INTERFACES.items():
            if self.platform in platform:
                source_port_data = ports
            if target_node.platform is None:
                raise LucidImportException(
                    "Auto-link failed for source device {target_node.hostname}. No platform was set."
                )
            if target_node.platform in platform:
                target_port_data = ports

        if source_port_data is None:
            raise LucidImportException(f"Platform {self.platform} not found in PLATFORM_INTERFACES defintions.")
        if target_port_data is None:
            raise LucidImportException(f"Platform {target_node.platform} not found in PLATFORM_INTERFACES defintions.")

        source_ports: List[Tuple[int, str]] = []
        for speed, port_list in source_port_data.items():
            for port in port_list:
                source_ports.append((speed, port))
        source_ports = list(reversed(source_ports))

        target_ports: List[Tuple[int, str]] = []
        for speed, port_list in target_port_data.items():
            for port in port_list:
                target_ports.append((speed, port))
        target_ports = list(reversed(target_ports))

        for sp_speed, sp_interface in source_ports:
            for tp_speed, tp_interface in target_ports:
                if (
                    sp_speed == tp_speed
                    and sp_interface not in self.used_links
                    and tp_interface not in target_node.used_links
                ):
                    self.used_links.append(sp_interface)
                    target_node.used_links.append(tp_interface)
                    return ([sp_interface], [tp_interface])
        raise LucidImportException(
            f"No available ports between {self.hostname} and {target_node.hostname} for auto-wiring."
        )

    def get_free_ports(self):
        if self.platform is None:
            raise LucidImportException("Auto-link failed for source device {self.hostname}. No platform was set.")

        for platform, ports in PLATFORM_INTERFACES.items():
            if self.platform in platform:
                source_port_data = ports

        free_ports: Set[str] = set()
        for _, port_list in source_port_data.items():
            for port in port_list:
                if port not in self.used_links:
                    free_ports.add(port)
        return free_ports

@dataclass
class Link:
    """
    A link between two network devices.

    There are three modes for link assigment based on which text areas are
    filled out.

    MODE 1 - At least two `text_areas` are available:
       - `text_area_1` - Source Ports (newline per LAG member)
       - `text_area_2` - Target Ports (newline per LAG member)
       - `text_area_3` - Profile (Optional)

    MODE 2 - Only a single `text_area` is available:
       - `text_area_1` - Profile with auto-link assignment (see MODE 3)

    MODE 3 - No `text_area` values are set.
       - All links are auto-assigned based on port capabilities between nodes
         counting down from the top-port on each node.

         For example: A node that only supports 100G would be wired to the
         top-most 100G available port of a node that supported 400G and 100G
         interfaces.
    """

    lucid_id: int
    source_id: int
    target_id: int
    source_interfaces: List[str]
    target_interfaces: List[str]
    profile: str
    kind: str

    @staticmethod
    def from_lucid_row(row: LucidRow, nodes: Dict[int, Node]) -> Link:
        profile = ""
        line_src = int(row.line_source)
        line_dst = int(row.line_destination)

        if "" == row.text_area_1 and "" == row.text_area_2 and "" == row.text_area_3:
            # Mode 3
            (source_interfaces, target_interfaces) = nodes[line_src].wire_next_link(nodes[line_dst])
            kind = "Auto"
        elif "" == row.text_area_2 and "" == row.text_area_3:
            # Mode 2
            (source_interfaces, target_interfaces) = nodes[line_src].wire_next_link(nodes[line_dst])
            profile = row.text_area_1
            kind = "Auto"
        else:
            # Mode 1
            source_interfaces = Link._get_interfaces(row.text_area_1)
            target_interfaces = Link._get_interfaces(row.text_area_2)
            # We must mark these interfaces used so that we don't auto-assign overlapping ones later.
            for i in source_interfaces:
                nodes[line_src].used_links.append(i)
            for i in target_interfaces:
                nodes[line_dst].used_links.append(i)
            profile = row.text_area_3
            kind = "Manual"

        if "" == profile:
            profile = "UNDERLAY"

        try:
            return Link(
                lucid_id=int(row.id),
                source_id=int(row.line_source),
                target_id=int(row.line_destination),
                source_interfaces=source_interfaces,
                target_interfaces=target_interfaces,
                profile=profile,
                kind=kind,
            )
        except KeyError:
            raise LucidImportException(f"Link ID ${id} doesn't contain all the required attributes. Raw Dump: {input}")

    @staticmethod
    def _get_interfaces(field: str) -> List[str]:
        rows = field.replace("\u2028", "\n").split("\n")
        rows = [f"Ethernet{r}" for r in rows if "e" not in r.lower()]
        return rows


def rebuild_inventory_yaml(nodes: Dict[int, Node], oob_prefix: str):
    yaml = YAML()
    yaml.representer.ignore_aliases = lambda *data: True
    yaml.default_flow_style = False
    yaml.preserve_quotes = True

    inv_data = yaml.load(Path("./inventory.yml"))
    del inv_data["all"]["children"]

    inv_data["all"]["children"] = {"mpls": {"children": {"service_routers": {"children": {}}}}}
    for k in NODE_TYPE_KEYS:
        if "awe" not in  k:
            inv_data["all"]["children"]["mpls"]["children"]["service_routers"]["children"][k] = {"vars": {"type": k}, "hosts": {}}
        else:
            inv_data["all"]["children"]["mpls"]["children"][k] = {"vars": {"type": k}, "hosts": {}}

    for node in nodes.values():
        if "awe" not in node.type:
            inv_data["all"]["children"]["mpls"]["children"]["service_routers"]["children"][node.type]["hosts"][node.hostname] = {
                "ansible_host": f"{oob_prefix}{node.avd_id}"
            }
        else:
            inv_data["all"]["children"]["mpls"]["children"][node.type]["hosts"][node.hostname] = {
                "ansible_host": f"{oob_prefix}{node.avd_id}"
            }

    # Overwrite the existing Inventory File
    with open("./inventory.yml", "wb") as f:
        yaml.dump(inv_data, f)


def main(filename: str, rebuild: bool = False, full_mesh_awes: bool = False, underlay_prefix: str = "172.16.0.", oob_prefix: str = "192.168.128.", clab: bool =False, full_mesh: bool = False):
    if underlay_prefix is None:
        underlay_prefix = "172.16.0."
    if oob_prefix is None:
        oob_prefix = "192.168.128."

    logging.info("Starting Lucid Import...")
    csv = LucidCSV(filename=filename)
    pages: List[LucidRow] = list(filter(lambda x: x.name == "Page", csv.entries.values()))

    avd_page_id = None
    logging.debug(f"{len(pages)} Page(s) Found: " + str.join(", ", [p.text_area_1 for p in pages]))
    for p in pages:
        if p.text_area_1 == "AVD Export":
            avd_page_id = p.id
    if avd_page_id is None:
        raise LucidImportException("Missing page named `AVD Export` in Lucid CSV! Quitting...")

    # Extract nodes and links from the `AVD Export` page
    nodes: Dict[int, Node] = {}
    links: Dict[int, Link] = {}
    avd_export_rows: List[LucidRow] = list(filter(lambda x: x.page_id == avd_page_id, csv.entries.values()))

    # We run four passes so we ensure we have all nodes are available with links for
    # auto-assignment of interfaces if required. We then try to build nodes within pops
    # first for auto-assignment (for port usage consistency) then all remote pop links.
    # Pass 1 - Collect all nodes
    for row in avd_export_rows:
        if "Shape" in row.name:
            node = Node.from_lucid_row(row=row)
            nodes[node.lucid_id] = node
    # Pass 1 Enchancement - Quality of life - Sort nodes by hostname and assign an AVD ID to them
    node_map = [(node.lucid_id, node.hostname) for node in nodes.values()]
    node_map.sort(key=lambda x: x[1])
    avd_id = 1
    for (lucid_id, _) in node_map:
        nodes[lucid_id].avd_id = avd_id
        avd_id += 1

    # Pass 2 - All Manually defined links, otherwise we risk re-defining a link after auto-wiring
    seen_links = []
    for row in avd_export_rows:
        if "Line" in row.name:
            if "" != row.text_area_1 and "" != row.text_area_2 and "" != row.text_area_3:
                links[int(row.id)] = Link.from_lucid_row(row, nodes)
                seen_links.append(row.id)

    # Pass 3 - Links with all node data available, within the same POP if possible
    for row in avd_export_rows:
        if "Line" in row.name:
            if row.id in seen_links:
                continue
            source_partial_hostname = nodes[int(row.line_source)].hostname[:-3]
            target_partial_hostname = nodes[int(row.line_destination)].hostname[:-3]
            if source_partial_hostname == target_partial_hostname:
                links[int(row.id)] = Link.from_lucid_row(row, nodes)
                seen_links.append(row.id)

    # Pass 4 - All other links
    for row in avd_export_rows:
        if "Line" in row.name:
            if row.id in seen_links:
                continue
            links[int(row.id)] = Link.from_lucid_row(row, nodes)

    # Check for duplicated hostnames
    hostnames = []
    for host in nodes.values():
        if host.hostname in hostnames:
            raise LucidImportException(f"Duplicate hostname {host.hostname} detected in diagram.")
        hostnames.append(host.hostname)

    if rebuild:
        rebuild_inventory_yaml(nodes, oob_prefix)
        rebuild_core_interfaces_yaml(nodes, links)
        rebuild_fabric_yaml(nodes, full_mesh_awes, underlay_prefix, oob_prefix=oob_prefix)
        logging.info("Rebuilt inventory, fabric and core_interfaces files.")
        
    if clab:
        rebuild_clab_yaml(nodes, links, oob_prefix=oob_prefix)
        logging.info("Rebuilt containerlab files.")

    logging.info("-" * 80)
    logging.info(f"Found {len(nodes)} nodes:")
    for _, n in nodes.items():
        logging.info(f"  {n}")
    logging.info(f"\nFound {len(links)} links:")
    for _, l in links.items():
        logging.info(
            f" {l.kind:>7}: {l.profile:12} : {nodes[l.source_id].hostname:>18} {l.source_interfaces} <--> {l.target_interfaces} {nodes[l.target_id].hostname}"
        )
    if not rebuild:
        logging.info("\n")
        logging.info("-" * 80)
        logging.info("If the above data looks correct you can issue `--rebuild` to update the YAML files.")
        logging.info("-" * 80)
    else:
        logging.info("\n")
        logging.info("-" * 80)
        logging.info(" " * 30 + " REBUILD COMPLETE ")
        logging.info("-" * 80)


def clean_fabric_data(mpls_data: dict, full_mesh: bool = True):
    """
    Cleans out existing node defitions and core_interfaces in the fabric.yaml file.
    Adds all the keys back with default structures.
    """
    # Cleanse and rebuild node keys
    for kind, evpn_role in NODE_TYPE_KEYS.items():
        mpls_data[kind] = {
            "defaults": {
                "platform": "Undefined",
                "virtual_router_mac_address": "00:c1:00:00:00:11",
                "node_sid_base": 0,
                "is_type": "level-2",
                "isis_system_id_prefix": "0000.0000",
                # Force double-quotes here through the YAML parser because we are inlining Jinja into Ansible
                "loopback_ipv4_pool": DoubleQuotedScalarString("{{quick_lo0_vrf_default_underlay}}"),
                "overlay_address_families": ["evpn"],
                "mpls_overlay_role": evpn_role,
                "evpn_role": evpn_role,
                "mpls_route_reflectors": [],
                "filter": {"always_include_vrfs_in_tenants": ["Inband Management", "DHCP Relay", "INTERNET"], "only_vlans_in_use": True},
                "raw_eos_cli": """
                router bgp 65000
                 route-distinguisher
                   assignment auto address-family l2-evpn
                   assignment auto address-family l3-vrf
                   address-family evpn
                      route type ethernet-segment route-target auto""",
                "structured_config": {
                    "ip_community_lists": [
                        {"name": "PROVIDER", "entries": [{"action": "permit", "communities": ["65000:64496"]}]},
                        {"name": "BLACKHOLE", "entries": [{"action": "permit", "communities": ["65000:666"]}]},
                        {"name": "TRANSIT", "entries": [{"action": "permit", "communities": ["65000:1000"]}]},
                        {"name": "CACHES", "entries": [{"action": "permit", "communities": ["65000:2000"]}]},
                        {"name": "PEERINGS", "entries": [{"action": "permit", "communities": ["65000:3000"]}]},
                        {"name": "CUSTOMERS", "entries": [{"action": "permit", "communities": ["65000:4000"]}]},
                    ],
                    "router_isis": {"address_family_ipv4": {"bfd_all_interfaces": True}},
                },
            },
            "nodes": [],
        }
        
        # Only nodes that are possible route-reflectors need the MPLS RCF Policies and some new peer groups
        if "rr" in kind:
            mpls_data[kind]["defaults"]["structured_config"]["router_general"] = {
                "control_functions": {
                    "code_units": [
                        {"name": "MPLS_EVPN", "content": "{{ lookup('file', 'mpls_evpn.rcf') }}"},
                    ]
                }
            }
            mpls_data[kind]["defaults"]["structured_config"]["router_bgp"] = {
                "peer_groups": [
                    {
                        "name": "MPLS-OVERLAY-PEERS-PARTIAL",
                        "type": "mpls",
                        "update_source": "Loopback0",
                        "bfd": False,
                        "send_community": "all",
                        "maximum_routes": 0,
                        "remote_as": "65000",
                        "route_reflector_client": True,
                    }
                ],
                "address_family_evpn": {
                    "peer_groups": [
                        {
                            "name": "MPLS-OVERLAY-PEERS",
                            "activate": True,
                            "rcf_in": "IMPORT_ALL()",
                            "rcf_out": "EXPORT_MPLS_OVERLAY_PEERS_FULL()",
                        },
                        {
                            "name": "MPLS-OVERLAY-PEERS-PARTIAL",
                            "activate": True,
                            "rcf_in": "IMPORT_ALL()",
                            "rcf_out": "EXPORT_MPLS_OVERLAY_PEERS_PARTIAL()",
                        },
                    ]
                },
                "address_family_rtc": {
                    "peer_groups": [
                        {"name": "MPLS-OVERLAY-PEERS-PARTIAL", "activate": True, "default_route_target": {"only": True}}
                    ]
                },
                "neighbors": [],  # We will populate this later as part of the overall fabric build
            }
        # AWEs get more special treatment for controlling CPU usage etc
        if "awe_rr" == kind:
            mpls_data[kind]["defaults"]["structured_config"]["platform"] = {
                "sfe": {
                    "data_plane_cpu_allocation_max": 2,
                }
            }
            mpls_data[kind]["defaults"]["structured_config"]["router_bgp"]["address_family_evpn"]["next_hop"] = {
                "resolution_disabled": True
            }
            mpls_data[kind]["defaults"]["structured_config"]["mpls"] = {"ip": False}
            mpls_data[kind]["defaults"]["structured_config"]["router_isis"]["set_overload_bit"] = {
                "enabled": True
            }
            mpls_data[kind]["defaults"]["structured_config"]["router_isis"]["address_family_ipv4"] = {
                "fast_reroute_ti_lfa": None,
            }
            mpls_data[kind]["defaults"]["structured_config"]["router_isis"]["segment_routing_mpls"] = None

        # Full mesh requires all PEs get route policies.
        if full_mesh:
            mpls_data[kind]["defaults"]["structured_config"]["router_general"] = {
                "control_functions": {
                    "code_units": [
                        {"name": "MPLS_EVPN", "content": "{{ lookup('file', 'mpls_evpn.rcf') }}"},
                    ]
                }
            }
            mpls_data[kind]["defaults"]["structured_config"]["router_bgp"] = {
                "peer_groups": [
                    {
                        "name": "MPLS-OVERLAY-PEERS-PARTIAL",
                        "type": "mpls",
                        "update_source": "Loopback0",
                        "bfd": False,
                        "send_community": "all",
                        "maximum_routes": 0,
                        "remote_as": "65000",
                        "route_reflector_client": False, # Do NOT route_reflector_client
                    }
                ],
                "address_family_evpn": {
                    "peer_groups": [
                        {
                            "name": "MPLS-OVERLAY-PEERS",
                            "activate": True,
                            "rcf_in": "IMPORT_ALL()",
                            "rcf_out": "EXPORT_MPLS_OVERLAY_PEERS_FULL()",
                        },
                        {
                            "name": "MPLS-OVERLAY-PEERS-PARTIAL",
                            "activate": True,
                            "rcf_in": "IMPORT_ALL()",
                            "rcf_out": "EXPORT_MPLS_OVERLAY_PEERS_PARTIAL()",
                        },
                    ]
                },
                "address_family_rtc": {
                    "peer_groups": [
                        {"name": "MPLS-OVERLAY-PEERS-PARTIAL", "activate": True, "default_route_target": {"only": True}}
                    ]
                },
                "neighbors": [],  # We will populate this later as part of the overall fabric build
            }

def rebuild_core_interfaces_yaml(nodes: Dict[int, Node], links: Dict[int, Link]):
    yaml = YAML()
    yaml.representer.ignore_aliases = lambda *data: True
    yaml.default_flow_style = False
    yaml.preserve_quotes = True
    mpls_data = yaml.load(Path("./group_vars/mpls/core_interfaces.yml"))

    # Cleanse Point to Point links
    mpls_data["core_interfaces"]["p2p_links"] = []
    # Build Point to Points
    for avd_id, link in enumerate(links.values()):
        mpls_data["core_interfaces"]["p2p_links"].append(
            {
                "id": avd_id + 1,
                "profile": link.profile,
                "nodes": [nodes[link.source_id].hostname, nodes[link.target_id].hostname],
                "port_channel": {
                    "mode": "active",
                    "nodes_child_interfaces": [
                        {
                            "node": f"{nodes[link.source_id].hostname}",
                            "interfaces": link.source_interfaces,
                        },
                        {
                            "node": f"{nodes[link.target_id].hostname}",
                            "interfaces": link.target_interfaces,
                        },
                    ],
                },
            }
        )
    # Overwrite the existing MPLS File
    with open("./group_vars/mpls/core_interfaces.yml", "wb") as f:
        yaml.dump(mpls_data, f)

def rebuild_fabric_yaml(nodes: Dict[int, Node], full_mesh_awe: bool, underlay_prefix: str = "172.16.0.", oob_prefix: str = "192.168.128.", full_mesh: bool = False):
    yaml = YAML()
    yaml.representer.ignore_aliases = lambda *data: True
    yaml.default_flow_style = False
    yaml.preserve_quotes = True
    mpls_data = yaml.load(Path("./group_vars/mpls/fabric.yml"))
    clean_fabric_data(mpls_data=mpls_data)
    mpls_data["mgmt_gateway"] = f"{oob_prefix}254"

    # Build nodes
    for node in nodes.values():
        avd_node_entry = {"name": node.hostname, "id": node.avd_id}
        if node.platform is not None:
            avd_node_entry["platform"] = node.platform
            avd_node_entry["mgmt_ip"] = f"{oob_prefix}{node.avd_id}/24"
        mpls_data[node.type]["nodes"].append(avd_node_entry)

    if full_mesh:
        for node in nodes.values():
            if "rr" in node.type:
                raise LucidImportException("You should only use `pe_full` or `pe_partial` routers for fully meshed topologies.")

    if not full_mesh:
        # Update Route Reflectors
        route_reflectors = list(map(attrgetter("hostname"), filter(lambda n: "rr" in n.type, nodes.values())))
        # PE routers must peer with route-reflectors
        mpls_data["pe_full"]["defaults"]["mpls_route_reflectors"] = route_reflectors
        mpls_data["pe_partial"]["defaults"]["mpls_route_reflectors"] = route_reflectors
        # pe_rr dual role route-reflectors MUST peer with each other as well as other route reflectors
        mpls_data["pe_rr"]["defaults"]["mpls_route_reflectors"] = route_reflectors

        if full_mesh_awe:
            mpls_data["awe_rr"]["defaults"]["mpls_route_reflectors"] = route_reflectors

        # Route reflectors must use additional strucuted_config for all `pe_edge` nodes to force RCF Policy
        for node in nodes.values():
            if "pe_partial" == node.type:
                neighbor = {
                    "peer": node.hostname,
                    "description": f"{node.hostname}_Loopback0",
                    "ip_address": f"{underlay_prefix}{node.avd_id}",
                    "peer_group": "MPLS-OVERLAY-PEERS-PARTIAL",
                }
                mpls_data["pe_rr"]["defaults"]["structured_config"]["router_bgp"]["neighbors"].append(neighbor)
                mpls_data["awe_rr"]["defaults"]["structured_config"]["router_bgp"]["neighbors"].append(neighbor)
    else:
        for node in nodes.values():
            if "pe_partial" == node.type:
                neighbor = {
                    "peer": node.hostname,
                    "description": f"{node.hostname}_Loopback0",
                    "ip_address": f"{underlay_prefix}{node.avd_id}",
                    "peer_group": "MPLS-OVERLAY-PEERS-PARTIAL",
                }
                mpls_data["pe_full"]["defaults"]["structured_config"]["router_bgp"]["neighbors"].append(neighbor)
                mpls_data["pe_partial"]["defaults"]["structured_config"]["router_bgp"]["neighbors"].append(neighbor)

    # Overwrite the existing MPLS File
    with open("./group_vars/mpls/fabric.yml", "wb") as f:
        yaml.dump(mpls_data, f)



def rebuild_clab_yaml(nodes: Dict[int, Node], links: Dict[int, Link], oob_prefix: str = "192.168.128."):
    yaml = YAML()
    yaml.representer.ignore_aliases = lambda *data: True
    yaml.default_flow_style = False
    yaml.preserve_quotes = True
    mpls_data = yaml.load(Path("./clab/sp.clab.yaml"))
    base_dict = {
        "name": "sp_lab",
        "prefix": "",
        "mgmt": {
            "network": "sp_lab",
            "bridge": "br1",
            "ipv4-subnet": f"{oob_prefix}0/24",
            "ipv4-gw":  f"{oob_prefix}254",
        },
        "topology": {
            "kinds": {
                "ceos": {
                    "image": "ceos64-lab-4.34.2f",
                    "env": {
                        "CLAB_MGMT_VRF": "OOB",
                    }
                }
            },
            "nodes": {},
            "links": [],
        },
    }

    # Build nodes
    for node in nodes.values():
        base_dict["topology"]["nodes"][node.hostname] = {
                "kind": "ceos",
                "mgmt-ipv4": f"{oob_prefix}{node.avd_id}"
            }

    # Build core interface P2P links
    for link in links.values():
        for (idx, interface) in enumerate(link.source_interfaces):
            endpoints = { "endpoints": []}
            endpoints["endpoints"].append(f"{nodes[link.source_id].hostname}:{interface.replace('/', '_').replace("Ethernet", "eth")}")
            endpoints["endpoints"].append(f"{nodes[link.target_id].hostname}:{link.target_interfaces[idx].replace('/', '_').replace("Ethernet", "eth")}")
            base_dict["topology"]["links"].append(endpoints)
    
    # Create dummy links
    for node in nodes.values():
        for port in node.get_free_ports():
            base_dict["topology"]["links"].append({
                "type": "dummy",
                "endpoint": {
                    "node": node.hostname,
                    "interface": port.replace('/', '_').replace("Ethernet", "eth")
                }
            })
    # Overwrite the existing CLAB File
    with open("./clab/sp.clab.yaml", "wb") as f:
        yaml.dump(base_dict, f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import LucidApp Drawing")
    parser.add_argument("--rebuild", required=False, help="Issues the DESTRUCTIVE rebuild.", action="store_true")
    parser.add_argument("-f", "--filename", required=True, help="The LucidChart CSV file to load")
    parser.add_argument("--mesh", required=False, action="store_true", help="Set to fully mesh AWE Route reflectors")
    parser.add_argument("--underlay_prefix", required=False, help="Override the default underlay subnet. Default: `172.16.0.`")
    parser.add_argument("--oob_prefix", required=False, help="Override the default oob subnet. Default `192.168.128.`")
    parser.add_argument("--clab", required=False, help="Build a containerlab topology file", action="store_true")
    parser.add_argument("--full_mesh", required=False, help="Fully mesh iBGP instead of RRs", action="store_true")
    args = parser.parse_args()
    main(filename=args.filename, rebuild=args.rebuild, full_mesh_awes=args.mesh, underlay_prefix=args.underlay_prefix, oob_prefix=args.oob_prefix, clab=args.clab, full_mesh=args.full_mesh)
    exit(0)
