---
title: "Troubleshooting Logtail Endpoint Errors in Alibaba Cloud SLS"
date: "2021-01-27 11:39:01"
category: "cluster"
source: "https://blog.51cto.com/hequan/2607839"
lang: "en"
---
> **About this post**
>
> This SLS ingestion failure reported `address is null`. In this environment, the default private endpoint was unreachable and the collector needed an endpoint matching both region and network.

> **Technical notes**
>
> These file paths and service names come from an older collector. Consult the endpoint list for the project’s region and check the installed collector version. Prefer a reachable private endpoint when available.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Log collector"]
    B["Region and network"]
    C["Private endpoint"]
    D["Public endpoint"]
    E["Target Logstore"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
```

## Practical notes

Match the collector’s effective endpoint to the project region and network. If the log shows only a URL scheme, verify configuration loading before investigating DNS or egress policy. Send a uniquely marked test line and locate it in the expected project and Logstore.

## Example

```text
send data to SLS fail, error_code:RequestError	error_message:address is null.	endpoint:http://
```

Check `defaultEndpoint` in `/usr/local/ilogtail/user_log_config.json` first. This host could not reach the private endpoint. Use the public endpoint in the same region only if outbound access is authorized. These restart commands use the original service name.

```shell
sudo /etc/init.d/ilogtaild stop
sudo /etc/init.d/ilogtaild start
```

![Alibaba Cloud Log Service overview page, with the public access domain name marked in a red box](../assets/2607839/01_e1b84e5836dd9fa186002f3292e85c39.jpg)

## References

- [Alibaba Cloud Simple Log Service endpoints](https://www.alibabacloud.com/help/en/sls/regions-and-endpoints)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2607839)
