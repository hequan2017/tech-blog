---
title: "Diagnosing Kubernetes 403 Errors on Anonymous Node Proxy Requests"
date: "2018-12-08 21:44:36"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2327975"
lang: "en"
---
> **About this post**
>
> This case examines a node proxy request denied with 403 under `system:anonymous` and separates client authentication from resource authorization.

> **Technical notes**
>
> The original workaround granted administrator access to the anonymous identity, exposing the cluster to unauthenticated requests. That command has been removed. Even read access to `nodes/proxy` can expose sensitive kubelet interfaces and should be restricted.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Client request"]
    B["Authentication"]
    C["Anonymous request"]
    D["Identified user"]
    E["RBAC decision"]
    F["Access denied"]
    A --> B
    B --> C
    B --> D
    C --> F
    D --> E
```

## Practical notes

Read the identity `system:anonymous`, verb `get` and resource `nodes/proxy` separately. Verify client authentication before deciding whether node proxy access is necessary. For Pod status alone, use a scoped namespace read permission and keep anonymous requests denied.

## 1. The Error

```text
Error from server (Forbidden): Forbidden (user=system:anonymous, verb=get, resource=nodes, subresource=proxy)
```

## 2. Restore the expected identity

Check the selected cluster, user and certificate validity, then confirm the observed identity in audit records. For a reverse proxy, verify that authentication information reaches the intended service over a trusted connection. If the authenticated request is still denied, review permissions for that resource and purpose without expanding anonymous access.

## References

- [Kubernetes RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2327975)
