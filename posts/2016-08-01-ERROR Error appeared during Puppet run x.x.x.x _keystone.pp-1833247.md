---
title: "Packstack 排障：Keystone 数据库同步超时"
date: "2016-08-01 22:21:00"
category: "openstack"
source: "https://blog.51cto.com/hequan/1833247"
---
> **内容介绍**
>
> 在一次 Packstack 安装中，Puppet 报告 Keystone 同步数据库超时。本文对照安装日志、主机名解析和 MariaDB 连接记录，还原当时的排查过程。

> **技术备注**
>
> 日志能确认连接超时，尚不足以确定唯一根因。旧实验中扩大 root 授权和重装数据库都不适合作为通用修复方法，实际排障应使用受限的服务账号并保留现场。

---

## 架构与流程

```mermaid
flowchart LR
    A["Puppet 任务"]
    B["Keystone 数据库同步"]
    C["主机名解析"]
    D["连接 MariaDB"]
    E["连接超时"]
    F["认证与授权检查"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

## 实践要点

把 Puppet 的超时与 Keystone 日志里的第一条数据库异常按时间对齐。确认服务进程使用的主机名解析到预期的内网地址，并区分连接超时和认证拒绝。一次本地套接字登录成功，无法验证应用实际使用的 TCP 路径。

## 报错现象

在用 RDO 模式的 packstack 安装 当时的 OpenStack Mitaka 时出现的报错：

```text
ERROR : Error appeared during Puppet run: x.x.x.x_keystone.pp
Error: /Stage[main]/Keystone::Db::Sync/Exec[keystone-manage db_sync]: Failed to call refresh: Command exceeded timeout
You will find full trace in log /var/tmp/packstack/20160801-185048-pwY8Y8/manifests/x.x.x.x_keystone.pp.log
Please check log file /var/tmp/packstack/20160801-185048-pwY8Y8/openstack-setup.log for more information
```

环境是在云上：内网 `inet 192.168.1.7/24 brd 192.168.1.255 scope global dynamic eth0`，另外有一个外网 IP 42.62.X.X。

## 排查过程

查看 keystone 日志：

```text
[root@controller ~]# cd /var/log/keystone/
[root@controller keystone]# ls
keystone.log
2016-08-01 20:34:33.513 14145 ERROR keystone.common.wsgi DBConnectionError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server on 'x.x.x.x' ([Errno 110] Connection timed out)")
2016-08-01 20:34:33.513 14145 ERROR keystone.common.wsgi
2016-08-01 20:35:34.671 14150 WARNING oslo_db.sqlalchemy.engines [req-12a5fe87-1163-4fbb-a049-5225ea65a05a - - - - -] SQL connection failed. 10 attempts left.
```

查看数据库，发现各组件的库都生成了，但 keystone 库里没有表：

```sql
MariaDB [(none)]> show databases;
+--------------------+
| Database           |
+--------------------+
| cinder             |
| glance             |
| gnocchi            |
| information_schema |
| keystone           |
| mysql              |
| neutron            |
| nova               |
| nova_api           |
| performance_schema |
| test               |
+--------------------+
11 rows in set (0.00 sec)
MariaDB [(none)]> use keystone;
Database changed
MariaDB [keystone]> show tables;
Empty set (0.00 sec)
```

再看用户权限：

```sql
MariaDB [mysql]> select host,user from user;
+-----------+----------------+
| host      | user           |
+-----------+----------------+
| %         | cinder         |
| %         | glance         |
| %         | gnocchi        |
| %         | keystone_admin |
| %         | neutron        |
| %         | nova           |
| %         | nova_api       |
| 127.0.0.1 | keystone_admin |
| localhost | root           |
+-----------+----------------+
9 rows in set (0.00 sec)
```

数据库账号中的主机范围、服务监听地址和网络访问策略需要分别核对。仅凭账号表无法判断 TCP 连接是否可达。

## 第一次尝试：核对主机名解析

```text
[root@controller keystone]# cat /etc/hosts
127.0.0.1   controller localhost localhost.localdomain localhost4 localhost4.localdomain4   ## 在127.0.0.1也添加主机名
::1         localhost localhost.localdomain localhost6 localhost6.localdomain6
x.x.x.x     controller
```

本机测试可以登录：

```text
[root@controller keystone]# mysql -ukeystone_admin -p
Enter password:
Welcome to the MariaDB monitor.  Commands end with ; or \g.
```

因为是在云上环境搭建的，只有一个 eth0 是内网，通过云绑了外网 IP。现在不确定服务器访问绑定的外网 IP 的方式是什么样的——是直接 eth0 到外网 IP 就回来了，还是过了路由再回来。如果是后者，就相当于远程访问 MySQL 数据库。

```text
[root@controller ~]# route -n   ## 这是默认路由
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 eth0
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 eth0
```

另一台主机连接成功只能证明该来源的路径可用。

## 第二次尝试：区分网络故障和账号授权

原实验曾放宽 root 的远程访问范围。这会扩大暴露面，无法修复连接超时，请使用限制来源和数据库范围的 Keystone 服务账号。下文是当时的连接记录。

```text
[root@hequan ~]# mysql -h ip -p -ukeystone_admin
Enter password:
Welcome to the MariaDB monitor.  Commands end with ; or \g.
```

```sql
MariaDB [mysql]> use keystone;
Reading table information for completion of table and column names
You can turn off this feature to get a quicker startup with -A
Database changed

MariaDB [keystone]> show tables;
+------------------------+
| Tables_in_keystone     |
+------------------------+
| access_token           |
| assignment             |
| config_register        |
| consumer               |
| credential             |
| domain                 |
| endpoint               |
```

keystone 库里有表了。

## 后续 cinder.pp 报错

再次执行，又有新的报错：

```text
ERROR : Error appeared during Puppet run: x.x.x.x_cinder.pp
Error: Could not prefetch cinder_type provider 'openstack': Execution of '/usr/bin/openstack volume type list --quiet --format csv --long' returned 1: Unable to
```

对应 answer 文件中的配置项是 `CONFIG_CINDER_NETAPP_ESERIES_HOST_TYPE=linux_dm_mp`（这是 cinder_type 相关配置）。

```sql
MariaDB [keystone]> use cinder
Database changed
MariaDB [cinder]> show tables;
Empty set (0.00 sec)
```

查看 cinder 里面没有表，还是有问题：

```sql
MariaDB [cinder]> use glance;
Database changed
MariaDB [glance]> show tables;
Empty set (0.00 sec)
```

glance 也没有生成表，只有 keystone 的好了。

```text
Applying x.x.x.x_keystone.pp
Applying x.x.x.x_glance.pp
Applying x.x.x.x_cinder.pp
x.x.x.x_keystone.pp:                              [ DONE ]
Testing if puppet apply is finished: x.x.x.x_cinder.pp    [ \ ]    ## 卡在这里
```

## 第三次尝试：重装后的观察（历史记录）

卸载数据库，重新测试，竟然可以了：

```text
| %         | cinder         |
| %         | glance         |
| 127.0.0.1 | keystone_admin |
```

**总结：方法有 3 个**——1. 在 127.0.0.1 添加主机名；2. 重新设置一遍 root 在 MySQL 的权限 `%`；3. 卸载掉数据库，重新测试。

打算一会测试用内网 IP，然后在路由器上做 80 映射，这样应该会好一点。不知道行不行。简直是作死，在云上搭建 OpenStack……测试完。

## 安装成功

```text
**** Installation completed successfully ******

Additional information:

* Time synchronization installation was skipped. Please note that unsynchronized time on server instances might be problem for some OpenStack components.

* File /root/keystonerc_admin has been created on OpenStack client host x.x.x.x. To use the command line tools you need to source the file.

* To access the OpenStack Dashboard browse to http://x.x.x.x/dashboard .

Please, find your login credentials stored in the keystonerc_admin in your home directory.

* Because of the kernel update the host x.x.x.x requires reboot.

* Because of the kernel update the host 127.0.0.1 requires reboot.

* The installation log file is available at: /var/tmp/packstack/20160801-224547-mTb9CN/openstack-setup.log

* The generated manifests are available at: /var/tmp/packstack/20160801-224547-mTb9CN/manifests
```

安装完成后的端口监听清单：

```text
[root@controller ~]# netstat -lntup
Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name
tcp        0      0 0.0.0.0:8774            0.0.0.0:*               LISTEN      21105/python2
tcp        0      0 0.0.0.0:8775            0.0.0.0:*               LISTEN      21105/python2
tcp        0      0 0.0.0.0:9191            0.0.0.0:*               LISTEN      19676/python2
tcp        0      0 0.0.0.0:5000            0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 0.0.0.0:8776            0.0.0.0:*               LISTEN      20207/python2
tcp        0      0 0.0.0.0:25672           0.0.0.0:*               LISTEN      10588/beam.smp
tcp        0      0 0.0.0.0:8777            0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 0.0.0.0:8041            0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 127.0.0.1:27017         0.0.0.0:*               LISTEN      31512/mongod
tcp        0      0 0.0.0.0:8042            0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 0.0.0.0:3306            0.0.0.0:*               LISTEN      17028/mysqld
tcp        0      0 0.0.0.0:11211           0.0.0.0:*               LISTEN      25302/memcached
tcp        0      0 0.0.0.0:9292            0.0.0.0:*               LISTEN      19705/python2
tcp        0      0 0.0.0.0:111             0.0.0.0:*               LISTEN      22134/rpcbind
tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 0.0.0.0:4369            0.0.0.0:*               LISTEN      1/systemd
tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN      816/sshd
tcp        0      0 0.0.0.0:35357           0.0.0.0:*               LISTEN      1307/httpd
tcp        0      0 0.0.0.0:16509           0.0.0.0:*               LISTEN      22855/libvirtd
tcp        0      0 0.0.0.0:9696            0.0.0.0:*               LISTEN      24517/python2
tcp        0      0 0.0.0.0:6080            0.0.0.0:*               LISTEN      22974/python2
tcp6       0      0 :::5672                 :::*                    LISTEN      10588/beam.smp
tcp6       0      0 :::111                  :::*                    LISTEN      22134/rpcbind
tcp6       0      0 :::22                   :::*                    LISTEN      816/sshd
tcp6       0      0 :::16509                :::*                    LISTEN      22855/libvirtd
udp        0      0 0.0.0.0:11211           0.0.0.0:*                           25302/memcached
udp        0      0 0.0.0.0:11431           0.0.0.0:*                           585/dhclient
udp        0      0 0.0.0.0:8125            0.0.0.0:*                           29029/python2
udp        0      0 0.0.0.0:68              0.0.0.0:*                           585/dhclient
udp        0      0 0.0.0.0:111             0.0.0.0:*                           22134/rpcbind
udp        0      0 127.0.0.1:323           0.0.0.0:*                           558/chronyd
udp        0      0 0.0.0.0:685             0.0.0.0:*                           22134/rpcbind
udp        0      0 0.0.0.0:4952            0.0.0.0:*                           32304/python2
udp6       0      0 :::111                  :::*                                22134/rpcbind
udp6       0      0 ::1:323                 :::*                                558/chronyd
udp6       0      0 :::685                  :::*                                22134/rpcbind
udp6       0      0 :::38397                :::*                                585/dhclient
```

## 参考资料

- [Keystone 安装与数据库配置](https://docs.openstack.org/keystone/latest/install/keystone-install-rdo.html)
- [Packstack 项目与部署限制](https://github.com/redhat-openstack/packstack)
- [51CTO 原文](https://blog.51cto.com/hequan/1833247)
