---
title: "Packstack 排障：MariaDB 软件包与依赖库版本冲突"
date: "2016-07-04 14:44:50"
category: "openstack"
source: "https://blog.51cto.com/hequan/1795594"
---
> **内容介绍**
>
> Puppet 在安装 MariaDB 时退出，根因是 DVD 软件源的主包与更新仓库已安装的依赖库版本不匹配。本文按日志逐项还原冲突。

> **技术备注**
>
> 示例中的 CentOS 7 和 MariaDB 5.5 均已停止维护。依赖问题应交由包管理器解析，强制卸载共享库可能导致其他程序无法启动。

---

## 架构与流程

```mermaid
flowchart LR
    A["DVD 软件源"]
    B["更新仓库"]
    C["MariaDB 5.5.44"]
    D["mariadb-libs 5.5.47"]
    E["依赖冲突"]
    F["匹配软件源与版本"]
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
```

## 实践要点

把错误中的包名、版本、发行号、架构和来源仓库逐项并排比较。这里 DVD 提供的 5.5.44 与已安装的 5.5.47 不配套，应先预览包管理器计划变更的依赖清单，避免跳过依赖检查。

## 1. 报错现象

RDO（packstack）模式安装 OpenStack，执行到数据库节点时报错：

```shell
ERROR : Error appeared during Puppet run: 192.168.1.201_mariadb.pp
Error: Execution of '/usr/bin/yum -d 0 -e 0 -y install mariadb' returned 1: Error: Package: 1:mariadb-5.5.44-2.el7.centos.x86_64 (dvd)
You will find full trace in log /var/tmp/packstack/20160704-142958-_jXSqZ/manifests/192.168.1.201_mariadb.pp.log
```

## 2. 排查：版本不一致导致依赖冲突

怀疑是安装包问题，手动执行 yum 安装指定版本验证：

```shell
[root@h1 ~]# yum -d 0 -e 0 -y install mariadb-5.5.44-2.el7.centos.x86_64
错误：软件包：1:mariadb-5.5.44-2.el7.centos.x86_64 (dvd)
          需要：mariadb-libs(x86-64) = 1:5.5.44-2.el7.centos
          已安装: 1:mariadb-libs-5.5.47-1.el7_2.x86_64 (@updates)
              mariadb-libs(x86-64) = 1:5.5.47-1.el7_2
          可用: 1:mariadb-libs-5.5.44-2.el7.centos.x86_64 (dvd)
              mariadb-libs(x86-64) = 1:5.5.44-2.el7.centos
 您可以尝试添加 --skip-broken 选项来解决该问题
 您可以尝试执行：rpm -Va --nofiles --nodigest
```

问题很清楚：DVD 源里的 mariadb 是 **5.5.44**，而系统里已装的 mariadb-libs 是 updates 源里的 **5.5.47**，版本对不上，mariadb 主包装不上。

## 3. 解决：统一 mariadb-libs 版本

原实验通过降级解决冲突，但曾绕过依赖检查。此处只保留历史验证输出，实际操作要先确认库的所有依赖方。

```text
[root@h1 Packages]# rpm -qa mariadb-libs     # 确认已卸载干净
[root@h1 Packages]# rpm -ivh mariadb-libs-5.5.44-2.el7.centos.x86_64.rpm
准备中...                          ################################# [100%]
正在升级/安装...
   1:mariadb-libs-1:5.5.44-2.el7.cento################################# [100%]
[root@h1 Packages]# rpm -qa mariadb-libs     # 确认版本已换成 5.5.44
mariadb-libs-5.5.44-2.el7.centos.x86_64
```

重新执行 packstack 安装，mariadb 这一步正常通过。

## 4. 经验总结

基础仓库和更新仓库可以配合使用，关键是两者应属于兼容的发行版与版本集合，并能为主包和依赖库提供匹配的候选版本。

## 参考资料

- [DNF 软件包与仓库查询](https://dnf.readthedocs.io/en/latest/command_ref.html)
- [51CTO 原文](https://blog.51cto.com/hequan/1795594)
