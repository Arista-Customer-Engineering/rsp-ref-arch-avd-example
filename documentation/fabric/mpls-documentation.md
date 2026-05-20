# mpls

## Table of Contents

- [Fabric Switches and Management IP](#fabric-switches-and-management-ip)
  - [Fabric Switches with inband Management IP](#fabric-switches-with-inband-management-ip)
- [Fabric Topology](#fabric-topology)
- [Fabric IP Allocation](#fabric-ip-allocation)
  - [Fabric Point-To-Point Links](#fabric-point-to-point-links)
  - [Point-To-Point Links Node Allocation](#point-to-point-links-node-allocation)
  - [Loopback Interfaces (BGP EVPN Peering)](#loopback-interfaces-bgp-evpn-peering)
  - [Loopback0 Interfaces Node Allocation](#loopback0-interfaces-node-allocation)
  - [ISIS CLNS interfaces](#isis-clns-interfaces)
  - [VTEP Loopback VXLAN Tunnel Source Interfaces (VTEPs Only)](#vtep-loopback-vxlan-tunnel-source-interfaces-vteps-only)
  - [VTEP Loopback Node allocation](#vtep-loopback-node-allocation)

## Fabric Switches and Management IP

| POD | Type | Node | Management IP | Platform | Provisioned in CloudVision | Serial Number |
| --- | ---- | ---- | ------------- | -------- | -------------------------- | ------------- |
| mpls | pe_full | eos1 | 192.168.0.10/24 | vEOS | Provisioned | - |
| mpls | pe_full | eos3 | 192.168.0.12/24 | vEOS | Provisioned | - |
| mpls | pe_full | eos4 | 192.168.0.13/24 | vEOS | Provisioned | - |
| mpls | pe_full | eos6 | 192.168.0.15/24 | vEOS | Provisioned | - |
| mpls | pe_full | eos7 | 192.168.0.16/24 | vEOS | Provisioned | - |
| mpls | pe_rr | eos8 | 192.168.0.17/24 | vEOS | Provisioned | - |

> Provision status is based on Ansible inventory declaration and do not represent real status from CloudVision.

### Fabric Switches with inband Management IP

| POD | Type | Node | Management IP | Inband Interface |
| --- | ---- | ---- | ------------- | ---------------- |

## Fabric Topology

| Type | Node | Node Interface | Peer Type | Peer Node | Peer Interface |
| ---- | ---- | -------------- | --------- | --------- | -------------- |
| pe_full | eos1 | Ethernet2 | pe_full | eos7 | Ethernet3 |
| pe_full | eos1 | Ethernet4 | pe_full | eos6 | Ethernet4 |
| pe_full | eos3 | Ethernet2 | pe_full | eos7 | Ethernet1 |
| pe_full | eos3 | Ethernet5 | pe_full | eos4 | Ethernet5 |
| pe_full | eos4 | Ethernet2 | pe_rr | eos8 | Ethernet1 |
| pe_full | eos6 | Ethernet2 | pe_rr | eos8 | Ethernet3 |

## Fabric IP Allocation

### Fabric Point-To-Point Links

| Uplink IPv4 Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ---------------- | ------------------- | ------------------ | ------------------ |

### Point-To-Point Links Node Allocation

| Node | Node Interface | Node IP Address | Peer Node | Peer Interface | Peer IP Address |
| ---- | -------------- | --------------- | --------- | -------------- | --------------- |

### Loopback Interfaces (BGP EVPN Peering)

| Loopback Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ------------- | ------------------- | ------------------ | ------------------ |
| 172.16.0.0/24 | 256 | 6 | 2.35 % |

### Loopback0 Interfaces Node Allocation

| POD | Node | Loopback0 |
| --- | ---- | --------- |
| mpls | eos1 | 172.16.0.1/32 |
| mpls | eos3 | 172.16.0.3/32 |
| mpls | eos4 | 172.16.0.4/32 |
| mpls | eos6 | 172.16.0.6/32 |
| mpls | eos7 | 172.16.0.7/32 |
| mpls | eos8 | 172.16.0.8/32 |

### ISIS CLNS interfaces

| POD | Node | CLNS Address |
| --- | ---- | ------------ |
| mpls | eos1 | 49.0001.1720.1600.0001.00 |
| mpls | eos3 | 49.0001.1720.1600.0003.00 |
| mpls | eos4 | 49.0001.1720.1600.0004.00 |
| mpls | eos6 | 49.0001.1720.1600.0006.00 |
| mpls | eos7 | 49.0001.1720.1600.0007.00 |
| mpls | eos8 | 49.0001.1720.1600.0008.00 |

### VTEP Loopback VXLAN Tunnel Source Interfaces (VTEPs Only)

| VTEP Loopback Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ------------------ | ------------------- | ------------------ | ------------------ |

### VTEP Loopback Node allocation

| POD | Node | Loopback1 |
| --- | ---- | --------- |
