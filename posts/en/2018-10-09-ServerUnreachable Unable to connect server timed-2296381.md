---
title: "Troubleshooting ServerUnreachable Timeouts During ECS Creation"
date: "2018-10-09 16:57:59"
category: "python"
source: "https://blog.51cto.com/hequan/2296381"
lang: "en"
---
> **About this post**
>
> How to fix the `SDK.ServerUnreachable Unable to connect server: timed out` error thrown when calling the Alibaba Cloud SDK to create an ECS instance: the legacy SDK sets a fixed default timeout on requests (10 seconds for the Python SDK), so slow requests such as CreateInstance tend to time out, and you need to explicitly raise the timeout.

> **Technical notes**
>
> The `timeout=30` example targets the original SDK. Check the connect timeout, read timeout and retry policy separately, and plan how to handle uncertain outcomes before creating resources.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Create request"]
    B["Connect timeout"]
    C["Read timeout"]
    D["Reconciliation"]
    E["Retry decision"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

## Practical notes

An instance request may have been accepted before the client timed out. Preserve the request identifier and timestamp, then reconcile instances and orders in the target region before retrying. Record connection time separately from response wait time.

Creating an instance on Alibaba Cloud
The error:

```text
SDK.ServerUnreachable Unable to connect server: timed out
```

Cause:

The legacy SDK sets a fixed timeout for all types of requests (15 seconds for the Java SDK, 10 seconds for the Python SDK, and 100 seconds for the .NET SDK). Therefore, once the execution time of an ECS CreateInstance request exceeds the timeout configured in the SDK, the timeout error occurs. This is a known issue of the SDK.

Solution: set an appropriate timeout for the SDK.

```python
# Increase the timeout
createclt = client.AcsClient(self.AccessKeyId, self.AccessKeySecret, region_id, timeout=30)
```

## References

- [Alibaba Cloud Python SDK timeout configuration](https://help.aliyun.com/zh/sdk/developer-reference/configure-a-timeout-period)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2296381)
