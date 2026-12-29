---
title: "排查 pause 镜像拉取失败导致的 Pod 沙箱创建错误"
date: "2022-09-06 11:36:38"
category: "cluster"
source: "https://blog.51cto.com/hequan/5654959"
---
> **内容介绍**
>
> 本文记录一次因 `k8s.gcr.io/pause:3.6` 拉取失败而无法创建 Pod 沙箱的故障，保留当时通过镜像仓库和本地标签恢复的思路。

> **技术备注**
>
> `k8s.gcr.io` 为旧仓库名，当前 Kubernetes 镜像仓库为 `registry.k8s.io`。沙箱镜像由 CRI 运行时配置决定，不能只改 kubeadm 的 `--image-repository`。文中的 `3.6` 仅对应当时的环境。

---

## 架构与流程

```mermaid
flowchart LR
    A["kubelet"]
    B["容器运行时"]
    C["本地镜像缓存"]
    D["镜像仓库"]
    E["Pod 沙箱"]
    A --> B
    B --> C
    C --> D
    C --> E
    D --> E
```

## 实践要点

先读事件里拉取失败的完整镜像名。若失败的是 `pause`，即使业务镜像已缓存，运行时也无法创建 Pod 沙箱。对照该节点 CRI 端点的实际配置和镜像清单，避免把另一个 containerd 命名空间中的同名镜像当作命中。

## 示例

```text
Failed to create pod sandbox: rpc error: code = Unknown desc = failed to get sandbox image "/pause:3.6": failed to pull image "/pause:3.6": failed to pull and unpack image "/pause:3.6": failed to resolve reference "/pause:3.6": failed to do request: Head "https:///v2/pause/manifests/3.6": dial tcp 74.125.23.82:443: connect: connection refused
```

```shell
crictl pull registry.aliyuncs.com/google_containers/pause:3.6
ctr -n k8s.io i tag registry.aliyuncs.com/google_containers/pause:3.6 k8s.gcr.io/pause:3.6
```

## 参考资料

- [运行时与沙箱镜像配置](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)
- [51CTO 原文](https://blog.51cto.com/hequan/5654959)
