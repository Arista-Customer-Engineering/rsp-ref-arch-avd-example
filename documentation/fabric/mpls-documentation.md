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
| mpls | pe_full | CENTRAL-01 | 192.168.128.1/24 | 7280CR3K-36A | Provisioned | - |
| mpls | pe_full | CENTRAL-02 | 192.168.128.2/24 | 7280CR3K-36A | Provisioned | - |
| mpls | awe_rr | CENTRAL-AWE-01 | 192.168.128.3/24 | 7230R-4TX-4S | Provisioned | - |
| mpls | pe_partial | FIZZBUZZ-01 | 192.168.128.4/24 | 7280SR3-40YC6 | Provisioned | - |
| mpls | pe_partial | FIZZBUZZ-02 | 192.168.128.5/24 | 7280SR3-40YC6 | Provisioned | - |
| mpls | pe_rr | TRANSIT-EDGE-01 | 192.168.128.6/24 | 7280CR3K-36A | Provisioned | - |
| mpls | pe_rr | TRANSIT-EDGE-02 | 192.168.128.7/24 | 7280CR3K-36A | Provisioned | - |

> Provision status is based on Ansible inventory declaration and do not represent real status from CloudVision.

### Fabric Switches with inband Management IP

| POD | Type | Node | Management IP | Inband Interface |
| --- | ---- | ---- | ------------- | ---------------- |

## Fabric Topology

| Type | Node | Node Interface | Peer Type | Peer Node | Peer Interface |
| ---- | ---- | -------------- | --------- | ----------| -------------- |
| pe_full | CENTRAL-01 | Ethernet23/1 | pe_partial | FIZZBUZZ-02 | Ethernet45/1 |
| pe_full | CENTRAL-01 | Ethernet24/1 | awe_rr | CENTRAL-AWE-01 | Ethernet7 |
| pe_full | CENTRAL-01 | Ethernet31/1 | pe_rr | TRANSIT-EDGE-01 | Ethernet31/1 |
| pe_full | CENTRAL-01 | Ethernet35/1 | pe_full | CENTRAL-02 | Ethernet35/1 |
| pe_full | CENTRAL-02 | Ethernet24/1 | awe_rr | CENTRAL-AWE-01 | Ethernet6 |
| pe_full | CENTRAL-02 | Ethernet31/1 | pe_rr | TRANSIT-EDGE-02 | Ethernet31/1 |
| pe_partial | FIZZBUZZ-01 | Ethernet45/1 | pe_rr | TRANSIT-EDGE-01 | Ethernet24/1 |
| pe_partial | FIZZBUZZ-01 | Ethernet46/1 | pe_partial | FIZZBUZZ-02 | Ethernet46/1 |
| pe_rr | TRANSIT-EDGE-01 | Ethernet33/1 | pe_rr | TRANSIT-EDGE-02 | Ethernet33/1 |
| pe_rr | TRANSIT-EDGE-01 | Ethernet35/1 | pe_rr | TRANSIT-EDGE-02 | Ethernet35/1 |

## Fabric IP Allocation

### Fabric Point-To-Point Links

| Uplink IPv4 Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ---------------- | ------------------- | ------------------ | ------------------ |

### Point-To-Point Links Node Allocation

| Node | Node Interface | Node IP Address | Peer Node | Peer Interface | Peer IP Address |
| ---- | -------------- | --------------- | --------- | -------------- | --------------- |
| CENTRAL-01 | Ethernet23/1 | 172.31.255.0/31 | FIZZBUZZ-02 | Ethernet45/1 | None |

### Loopback Interfaces (BGP EVPN Peering)

| Loopback Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ------------- | ------------------- | ------------------ | ------------------ |
| 172.16.0.0/24 | 256 | 7 | 2.74 % |

### Loopback0 Interfaces Node Allocation

| POD | Node | Loopback0 |
| --- | ---- | --------- |
| mpls | CENTRAL-01 | 172.16.0.1/32 |
| mpls | CENTRAL-02 | 172.16.0.2/32 |
| mpls | CENTRAL-AWE-01 | 172.16.0.3/32 |
| mpls | FIZZBUZZ-01 | 172.16.0.4/32 |
| mpls | FIZZBUZZ-02 | 172.16.0.5/32 |
| mpls | TRANSIT-EDGE-01 | 172.16.0.6/32 |
| mpls | TRANSIT-EDGE-02 | 172.16.0.7/32 |

### ISIS CLNS interfaces

| POD | Node | CLNS Address |
| --- | ---- | ------------ |
| mpls | CENTRAL-01 | 49.0001.1720.1600.0001.00 |
| mpls | CENTRAL-02 | 49.0001.1720.1600.0002.00 |
| mpls | CENTRAL-AWE-01 | 49.0001.1720.1600.0003.00 |
| mpls | FIZZBUZZ-01 | 49.0001.1720.1600.0004.00 |
| mpls | FIZZBUZZ-02 | 49.0001.1720.1600.0005.00 |
| mpls | TRANSIT-EDGE-01 | 49.0001.1720.1600.0006.00 |
| mpls | TRANSIT-EDGE-02 | 49.0001.1720.1600.0007.00 |

### VTEP Loopback VXLAN Tunnel Source Interfaces (VTEPs Only)

| VTEP Loopback Pool | Available Addresses | Assigned addresses | Assigned Address % |
| ------------------ | ------------------- | ------------------ | ------------------ |

### VTEP Loopback Node allocation

| POD | Node | Loopback1 |
| --- | ---- | --------- |
