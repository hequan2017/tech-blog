---
title: "Open vSwitch 2.5 Lab — Bridges, Physical Ports and VXLAN"
date: "2016-07-25 21:59:47"
category: "openstack"
source: "https://blog.51cto.com/hequan/1829871"
lang: "en"
---
> **About this post**
>
> Build Open vSwitch 2.5 on CentOS 7.2, attach eth1 to br0 and compare the network before and after moving the host address. The closing VXLAN example was left untested.

> **Technical notes**
>
> The RPM build and ifcfg files belong to an older lab. Changing network management or moving a management address can sever access. Avoid reproducing the exercise on a remote-only host.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Host IP"]
    B["br0 internal port"]
    C["OVS bridge"]
    D["Physical port eth1"]
    E["VXLAN port"]
    F["Remote tunnel endpoint"]
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
```

## Practical notes

Before adding `eth1` to `br0`, record the host IP, default route and management path. Verify the change from an out-of-band console. The bridge's internal interface should own the host IP, with no duplicate address left on the physical port.

## 1. Build and Install Open vSwitch 2.5.0 from Source

Lab environment:

```shell
[root@hequan ~]# uname -r
3.10.0-327.22.2.el7.x86_64
[root@hequan ~]# cat /etc/redhat-release
CentOS Linux release 7.2.1511 (Core)
```

Install the build dependencies, then build the RPM as a regular user (dropping the kmod kernel module dependency so the datapath built into the system kernel is used directly):

```shell
yum -y install wget openssl-devel kernel-devel
yum groupinstall "Development Tools"
[root@hequan ~]# adduser ovswitch
[root@hequan ~]# su - ovswitch
[ovswitch@hequan ~]$ wget http://openvswitch.org/releases/openvswitch-2.5.0.tar.gz
[ovswitch@hequan ~]$ tar zxvf openvswitch-2.5.0.tar.gz
[ovswitch@hequan ~]$ mkdir -p ~/rpmbuild/SOURCES
[ovswitch@hequan ~]$ sed 's/openvswitch-kmod, //g' openvswitch-2.5.0/rhel/openvswitch.spec > openvswitch-2.5.0/rhel/openvswitch_no_kmod.spec
[ovswitch@hequan ~]$ cp openvswitch-2.5.0.tar.gz rpmbuild/SOURCES/
[ovswitch@hequan ~]$ rpmbuild -bb --without check ~/openvswitch-2.5.0/rhel/openvswitch_no_kmod.spec
[ovswitch@hequan ~]$ exit
[root@hequan ~]# yum localinstall /home/ovswitch/rpmbuild/RPMS/x86_64/openvswitch-2.5.0-1.x86_64.rpm
[root@hequan ~]# systemctl start openvswitch.service
[root@hequan ~]# systemctl status openvswitch.service -l
[root@hequan ~]# systemctl enable openvswitch.service
```

## 2. Hands-On Bridging: Attaching eth1 to br0

First stop NetworkManager (it conflicts with OVS bridges), create the bridge, and add the physical port:

```shell
systemctl stop NetworkManager.service
systemctl disable NetworkManager.service
ovs-vsctl add-br br0
ovs-vsctl add-port br0 eth1
ovs-vsctl show
d8fb371e-5b17-40af-a358-9a207b4e44e0
    Bridge "br0"
        Port "br0"
            Interface "br0"
                type: internal
        Port "eth1"
            Interface "eth1"
    ovs_version: "2.5.0"
```

### Before the change

```shell
[root@hequan ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1
DEVICE=eth1
ONBOOT=yes
BOOTPROTO=static
IPADDR=115.29.107.17
NETMASK=255.255.252.0
```

### After the change

eth1 becomes an OVS port and the IP moves onto br0:

```shell
[root@hequan ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1
DEVICE=eth1
DEVICETYPE=ovs
TYPE=OVSPort
OVS_BRIDGE=br0
ONBOOT=yes
BOOTPROTO=none
[root@hequan ~]# cat /etc/sysconfig/network-scripts/ifcfg-br0
DEVICE=br0
DEVICETYPE=ovs
TYPE=OVSBridge
ONBOOT=yes
BOOTPROTO=none
IPADDR=115.29.107.17
NETMASK=255.255.252.0
```

Restart the network and OVS:

```shell
[root@hequan ~]# systemctl restart network.service
[root@hequan ~]# systemctl restart openvswitch.service    # after the restart, the host is reachable over the external network again
```

The configuration still takes effect after the restart.

## 3. VXLAN Tunnel (to be tested)

VXLAN (Virtual Extensible LAN), as the name suggests, is an extended version of VLAN, mainly used to boost network scalability in cloud computing environments (VLAN offers only 4096 IDs, while VXLAN offers 16 million VNIs).

Add a VXLAN tunnel port to br0 with remote_ip pointing at the peer host:

```shell
[root@lamp ~]# ovs-vsctl add-port br0 vx1 -- set interface vx1 type=vxlan options:remote_ip=192.168.10.12
[root@lamp ~]# ovs-vsctl show
1bb23a58-98a5-479e-bc4a-7638aeb8408d
    Bridge "br0"
        Port "br0"
            Interface "br0"
                type: internal
        Port "eth0"
            Interface "eth0"
        Port "vx1"
            Interface "vx1"
                type: vxlan
                options: {remote_ip="192.168.10.12"}
    ovs_version: "2.5.0"
```

## References

- [Common Open vSwitch configuration problems](https://docs.openvswitch.org/en/latest/faq/issues/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/1829871)
