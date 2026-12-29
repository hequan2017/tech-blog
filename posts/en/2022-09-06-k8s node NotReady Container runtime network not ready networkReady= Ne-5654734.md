---
title: "Diagnosing a NotReady Node During Calico Initialization"
date: "2022-09-06 10:58:01"
category: "cluster"
source: "https://blog.51cto.com/hequan/5654734"
lang: "en"
---
> **About this post**
>
> This case examines a kubelet report of `Container runtime network not ready` after adding a node, focusing on Calico’s CNI initialization on that node.

> **Technical notes**
>
> The message reports a runtime network that is not ready. It does not identify a unique cause. The original workaround copied CNI files from the control plane, risking stale configuration and disclosure of another node’s credentials. Restore configuration through the managed Calico installation instead.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Calico DaemonSet"]
    B["CNI installer"]
    C["Node network config"]
    D["Runtime readiness"]
    E["Cross-node test"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Check that `calico-node` was scheduled on the affected node, then inspect the `install-cni` init container’s exit reason and host mounts. Correct image, permission or mount errors and let the plugin regenerate local configuration. After the node becomes `Ready`, test connectivity between Pods on different nodes.

## Example

```text
Container runtime network not ready" networkReady="NetworkRe
```

The manual copy step has been omitted to avoid transferring node identity material between hosts.

## References

- [Troubleshooting Calico networking](https://docs.tigera.io/calico/latest/operations/troubleshoot/troubleshooting)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5654734)
