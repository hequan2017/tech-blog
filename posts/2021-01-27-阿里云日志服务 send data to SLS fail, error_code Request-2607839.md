---
title: "阿里云 SLS 上报失败与 Logtail 接入点排查"
date: "2021-01-27 11:39:01"
category: "cluster"
source: "https://blog.51cto.com/hequan/2607839"
---
> **内容介绍**
>
> 本文记录一次 SLS 上报失败，采集器提示 `address is null`。该环境中的默认私网端点不可达，需要选择与项目地域和网络匹配的接入点。

> **技术备注**
>
> 文中的文件路径和服务名来自旧版采集器。以实际安装版本和项目地域对应的官方接入点为准。可通过私网接入时，避免无必要地切换到公网。

---

## 架构与流程

```mermaid
flowchart LR
    A["日志采集器"]
    B["地域与网络"]
    C["私网端点"]
    D["公网端点"]
    E["目标日志库"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
```

## 实践要点

先将采集器实际读取的 Endpoint 与项目所在地域、接入网络逐项核对。若日志中的地址只剩协议头，先查配置加载，再查域名解析和出口策略。用带唯一标记的测试日志确认数据进入了目标 Project 和 Logstore。

## 示例

```text
send data to SLS fail, error_code:RequestError	error_message:address is null.	endpoint:http://
```

先核实 `/usr/local/ilogtail/user_log_config.json` 中的 `defaultEndpoint`。本例的私网端点不可达，经确认允许公网出口后，才改用同一地域的公网接入点。以下重启命令适用于原记录的服务名。

```shell
sudo /etc/init.d/ilogtaild stop
sudo /etc/init.d/ilogtaild start
```

![阿里云日志服务概览页,红框标注公网访问域名](assets/2607839/01_e1b84e5836dd9fa186002f3292e85c39.jpg)

## 参考资料

- [阿里云日志服务地域与接入点](https://www.alibabacloud.com/help/en/sls/regions-and-endpoints)
- [51CTO 原文](https://blog.51cto.com/hequan/2607839)
