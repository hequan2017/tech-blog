---
title: "Troubleshooting a MariaDB Library Version Conflict in Packstack"
date: "2016-07-04 14:44:50"
category: "openstack"
source: "https://blog.51cto.com/hequan/1795594"
lang: "en"
---
> **About this post**
>
> Puppet stopped while installing MariaDB because the DVD package and an installed library from the updates repository required different versions. The logs show how to identify the mismatch.

> **Technical notes**
>
> CentOS 7 and MariaDB 5.5 are out of support. Let the package manager resolve dependencies. Forcibly removing a shared library can prevent unrelated programs from starting.

---

## Architecture and flow

```mermaid
flowchart LR
    A["DVD repository"]
    B["Update repository"]
    C["MariaDB 5.5.44"]
    D["mariadb-libs 5.5.47"]
    E["Version conflict"]
    F["Align packages and sources"]
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
```

## Practical notes

Compare the package names, versions, release numbers, architectures and repositories in the error. The DVD's 5.5.44 package conflicts with the installed 5.5.47 library. Preview the package manager's proposed transaction before changing dependencies and keep dependency checks enabled.

## 1. The Error

When installing OpenStack in RDO (packstack) mode, the installation fails with an error when it reaches the database node:

```shell
ERROR : Error appeared during Puppet run: 192.168.1.201_mariadb.pp
Error: Execution of '/usr/bin/yum -d 0 -e 0 -y install mariadb' returned 1: Error: Package: 1:mariadb-5.5.44-2.el7.centos.x86_64 (dvd)
You will find full trace in log /var/tmp/packstack/20160704-142958-_jXSqZ/manifests/192.168.1.201_mariadb.pp.log
```

## 2. Troubleshooting: Version Mismatch Causes a Dependency Conflict

Suspecting a package problem, I ran yum manually to install the specific version and verify:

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

The problem is clear: the mariadb in the DVD repo is **5.5.44**, while the mariadb-libs already installed on the system is **5.5.47** from the updates repo. The versions do not match, so the mariadb main package cannot be installed.

## 3. Fix: Align the mariadb-libs Version

Downgrading resolved the conflict in this lab, but the old procedure bypassed dependency checks. The historical verification output follows. Review every dependent package before making changes.

```text
[root@h1 Packages]# rpm -qa mariadb-libs     # confirm it is fully removed
[root@h1 Packages]# rpm -ivh mariadb-libs-5.5.44-2.el7.centos.x86_64.rpm
准备中...                          ################################# [100%]
正在升级/安装...
   1:mariadb-libs-1:5.5.44-2.el7.cento################################# [100%]
[root@h1 Packages]# rpm -qa mariadb-libs     # confirm the version is now 5.5.44
mariadb-libs-5.5.44-2.el7.centos.x86_64
```

Rerunning the packstack installation, the mariadb step passed without problems.

## 4. Lessons Learned

Base and update repositories can work together. Select a compatible distribution and release set that offers matching candidates for the package and its required libraries.

## References

- [DNF package and repository queries](https://dnf.readthedocs.io/en/latest/command_ref.html)
- [Original post on 51CTO](https://blog.51cto.com/hequan/1795594)
