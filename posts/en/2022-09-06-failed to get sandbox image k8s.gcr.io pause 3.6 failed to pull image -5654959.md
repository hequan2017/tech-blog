---
title: "Troubleshooting Pod Sandbox Failures Caused by Missing Pause Images"
date: "2022-09-06 11:36:38"
category: "cluster"
source: "https://blog.51cto.com/hequan/5654959"
lang: "en"
---
> **About this post**
>
> A failed pull of `k8s.gcr.io/pause:3.6` prevented Pod sandbox creation. This case records the historical workaround using a mirror and a local tag.

> **Technical notes**
>
> The former registry was `k8s.gcr.io`. Kubernetes images are now published at `registry.k8s.io`. The CRI runtime selects the sandbox image independently of kubeadm’s `--image-repository`. Version `3.6` belongs to the original setup.

---

## Architecture and flow

```mermaid
flowchart LR
    A["kubelet"]
    B["Container runtime"]
    C["Local image cache"]
    D["Image registry"]
    E["Pod sandbox"]
    A --> B
    B --> C
    C --> D
    C --> E
    D --> E
```

## Practical notes

Read the full failing image reference in the event. A missing `pause` image prevents sandbox creation even if the application image is cached. Compare the runtime’s effective sandbox setting with the image inventory at that node’s CRI endpoint, since an identically named image in another containerd namespace may be invisible.

## Example

```text
Failed to create pod sandbox: rpc error: code = Unknown desc = failed to get sandbox image "/pause:3.6": failed to pull image "/pause:3.6": failed to pull and unpack image "/pause:3.6": failed to resolve reference "/pause:3.6": failed to do request: Head "https:///v2/pause/manifests/3.6": dial tcp 74.125.23.82:443: connect: connection refused
```

```shell
crictl pull registry.aliyuncs.com/google_containers/pause:3.6
ctr -n k8s.io i tag registry.aliyuncs.com/google_containers/pause:3.6 k8s.gcr.io/pause:3.6
```

## References

- [Container runtimes and sandbox images](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5654959)
