---
title: "排查阿里云 ECS 创建请求的 ServerUnreachable 超时"
date: "2018-10-09 16:57:59"
category: "python"
source: "https://blog.51cto.com/hequan/2296381"
---
> **内容介绍**
>
> 解决调用阿里云 SDK 创建 ECS 时报 `SDK.ServerUnreachable Unable to connect server: timed out` 的问题：旧版 SDK 对请求设置了固定的默认超时（Python SDK 为 10 秒），CreateInstance 这类慢请求容易超时，需要显式调大 timeout。

> **技术备注**
>
> 文中的 `timeout=30` 属于旧版 SDK 示例。迁移时分别核对连接超时、读取超时和重试配置，创建资源前还要明确如何处理结果未知的请求。

---

## 架构与流程

```mermaid
flowchart LR
    A["创建请求"]
    B["连接超时"]
    C["响应超时"]
    D["订单与实例核对"]
    E["重试决策"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

## 实践要点

创建请求超时后，服务端可能已经受理。保存请求标识和发起时间，先核对目标地域中的实例及订单状态，再决定是否重试，并分别记录建立连接和等待响应的耗时。

阿里云 创建主机
报错:

```text
SDK.ServerUnreachable Unable to connect server: timed out
```

原因:

旧版 SDK 对所有类型的请求均设置了一个固定的超时时间（Java SDK 为 15 秒，Python SDK 为 10 秒，.NET SDK 为 100 秒）。所以，当某次 ECS CreateInstance 请求的执行时间超过上述 SDK 超时时间设置后，timeout 错误就发生了。这个问题是 SDK 的一个已知问题。

解决办法：对 SDK 设置一个合适的超时时间。

```python
# 把超时时间延长
createclt = client.AcsClient(self.AccessKeyId, self.AccessKeySecret, region_id, timeout=30)
```

## 参考资料

- [阿里云 Python SDK 超时配置](https://help.aliyun.com/zh/sdk/developer-reference/configure-a-timeout-period)
- [51CTO 原文](https://blog.51cto.com/hequan/2296381)
