---
title: "排查 Calico 初始化失败导致的节点 NotReady"
date: "2022-09-06 10:58:01"
category: "cluster"
source: "https://blog.51cto.com/hequan/5654734"
---
> **内容介绍**
>
> 本文记录新增节点后 kubelet 报告 `Container runtime network not ready` 的案例，排查重点是 Calico 在新节点上的 CNI 初始化过程。

> **技术备注**
>
> 该报错描述运行时网络尚未就绪，单凭这一行无法确定根因。原记录尝试从控制平面复制 CNI 文件，这可能带入其他节点的凭据与过期配置。请通过受管的 Calico 安装流程恢复。

---

## 架构与流程

```mermaid
flowchart LR
    A["Calico 守护进程集"]
    B["安装 CNI"]
    C["节点网络配置"]
    D["运行时就绪"]
    E["跨节点测试"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

先核对故障节点上是否调度了 `calico-node`，再看 `install-cni` 初始化容器的退出原因和宿主机目录挂载。修复镜像、权限或挂载问题后，由插件重新生成本机配置。节点恢复 `Ready` 后，用跨节点测试 Pod 验证连通性。

## 示例

```text
Container runtime network not ready" networkReady="NetworkRe
```

原记录中的手工复制步骤已改为排查说明，以免把节点身份信息复制到另一台机器。

## 参考资料

- [Calico 网络故障排查](https://docs.tigera.io/calico/latest/operations/troubleshoot/troubleshooting)
- [51CTO 原文](https://blog.51cto.com/hequan/5654734)
