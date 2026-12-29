---
title: "Confluence 通过 LDAP 接入 FreeIPA 用户目录"
date: "2021-10-25 15:06:03"
category: "cluster"
source: "https://blog.51cto.com/hequan/4312251"
---
> **内容介绍**
>
> 用 Docker 快速部署 FreeIPA 作为统一认证中心，然后在 Confluence 管理后台配置 LDAP 用户目录：填写 FreeIPA 服务器地址、Base DN、管理员 DN 与密码，测试连接并同步用户，实现 Wiki 与 FreeIPA 的账号打通。

> **技术备注**
>
> 示例基于 FreeIPA 4.8.7（CentOS 8 镜像）与 Confluence Server 版编写；FreeIPA 官方镜像已迁移至 CentOS Stream / Fedora，Confluence Server 版已于 2024 年停止支持，建议评估迁移到 Confluence Data Center 或 Cloud。生产环境建议使用 HTTPS/LDAPS 并限制匿名绑定。

---

## 架构与流程

```mermaid
flowchart LR
    A["Confluence 目录"]
    B["LDAP 绑定"]
    C["FreeIPA"]
    D["用户和组同步"]
    E["空间授权"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

用专用只读账号测试目录绑定，再以普通用户验证组同步和页面访问。若连接测试通过但用户列表为空，核对 Base DN 和用户过滤条件。若用户可登录却看不到目标空间，继续检查同步后的组名与空间权限。

## 搭建freeipa

```shell
docker run --name dev-freeipa -ti -h ipa.example.com --read-only \
  -v /sys/fs/cgroup:/sys/fs/cgroup:ro \
  -v /var/lib/ipa-data:/data:Z \
  -e PASSWORD=xxxxxxxxxxxxxxxx \
  -p 80:80 -p 389:389 -p 443:443 \
  --sysctl net.ipv6.conf.all.disable_ipv6=0 \
  freeipa/freeipa-server:centos-8-4.8.7 \
  ipa-server-install -U -r XXXX.COM --no-ntp

# 进入容器
kinit admin
ipa user-find --all
```

![1.png](assets/4312251/01_1635145418782228.png)
![2.png](assets/4312251/02_1635145423624278.png)![3.png](assets/4312251/03_1635145427149881.png)
![4.png](assets/4312251/04_1635145432284316.png)
![5.png](assets/4312251/05_1635145437863325.png)

> 3个ok 就可以。
> ![6.png](assets/4312251/06_1635145507860136.png)

## 参考资料

- [Confluence 连接 LDAP 目录](https://confluence.atlassian.com/doc/connecting-to-an-ldap-directory-229838241.html)
- [51CTO 原文](https://blog.51cto.com/hequan/4312251)
