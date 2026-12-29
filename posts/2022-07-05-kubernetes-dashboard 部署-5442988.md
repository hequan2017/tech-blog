---
title: "Kubernetes Dashboard 旧版部署与本地访问"
date: "2022-07-05 10:15:57"
category: "python"
source: "https://blog.51cto.com/hequan/5442988"
---
> **内容介绍**
>
> 原文记录了 Kubernetes Dashboard v2.6.0 的部署过程。以下保留旧版服务的本地访问示例，供排查现有测试集群使用。

> **技术备注**
>
> Kubernetes 官方已将 Dashboard 标为弃用且停止维护。请勿新部署此旧版清单或公开管理界面。访问现有实例时仅使用具备必要权限的短期凭据。

---

## 架构与流程

```mermaid
flowchart LR
    A["本机浏览器"]
    B["回环端口 8080"]
    C["服务端口 443"]
    D["Dashboard Pod"]
    A --> B
    B --> C
    C --> D
```

## 实践要点

先核对命名空间中的服务名和端口。转发建立后，在同一台机器上访问 `https://127.0.0.1:8080/`，确认监听地址仅为回环地址，检查结束后停止转发。

## 检查旧版服务并转发至本机

```shell
kubectl get svc,pods -n kubernetes-dashboard
kubectl port-forward -n kubernetes-dashboard --address 127.0.0.1 service/kubernetes-dashboard 8080:443
```

## 参考资料

- [Kubernetes Dashboard 维护状态](https://kubernetes.io/docs/tasks/access-application-cluster/web-ui-dashboard/)
- [51CTO 原文](https://blog.51cto.com/hequan/5442988)
