---
title: "Ubuntu 16.04 上的 OpenStack Mitaka 部署资料索引"
date: "2016-08-25 15:59:45"
category: "openstack"
source: "https://blog.51cto.com/hequan/1842494"
---
> **内容介绍**
>
> 这篇资料索引保留了 Ubuntu 16.04 LTS 上部署 OpenStack Mitaka 的旧指南出处，并补充可查阅的官方版本记录。

> **技术备注**
>
> Mitaka 已停止维护，原第三方链接可能无法打开。文末的版本档案用于核对历史组件，安装指南用于了解后续版本的流程，软件包与配置不能跨版本混用。

---

## 架构与流程

```mermaid
flowchart LR
    A["Mitaka 版本记录"]
    B["Ubuntu 软件包"]
    C["基础服务"]
    D["身份与镜像"]
    E["计算与网络"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

对照旧版部署资料时，先列出安装顺序，再给每一步标明软件包名、配置路径和验证结果。比较 Ubuntu 与 CentOS 两套笔记时，可从 Keystone 服务目录中是否出现 Glance 端点这一共同结果入手。

## 版本与安装资料

作业部落旧文《OpenStack Mitaka for Ubuntu 16.04 LTS 部署指南》的存档标识为 `ncepuwanghui/note/389373`。仓库未保存指南全文，文末提供官方资料供对照。

## 参考资料

- [OpenStack Mitaka 版本档案](https://releases.openstack.org/mitaka/)
- [OpenStack 官方安装指南](https://docs.openstack.org/install-guide/)
- [51CTO 原文](https://blog.51cto.com/hequan/1842494)
