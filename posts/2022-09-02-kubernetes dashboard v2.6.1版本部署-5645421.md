---
title: "Kubernetes Dashboard 2.6.1 部署与访问权限评估"
date: "2022-09-02 16:21:41"
category: "cluster"
source: "https://blog.51cto.com/hequan/5645421"
---
> **内容介绍**
>
> 本文记录 Kubernetes Dashboard v2.6.1 的部署与访问配置：通过官方 recommended.yaml 一键安装，将 Service 改为 NodePort 暴露 443 端口，创建 ServiceAccount 与 Secret 并绑定 cluster-admin ClusterRole，最后通过 describe secret 获取登录 Token。

> **技术备注**
>
> Kubernetes Dashboard 项目已归档。以下保留 v2.6.1 实验记录，其中长期令牌、`cluster-admin` 和对外暴露的 NodePort 组合权限过大。新环境选择仍在维护的管理工具，并限制访问范围与账号权限。

---

## 架构与流程

```mermaid
flowchart LR
    A["管理网络"]
    B["Dashboard"]
    C["服务账号"]
    D["RBAC 授权"]
    E["命名空间资源"]
    A --> B
    B --> D
    C --> D
    D --> E
```

## 实践要点

把访问范围和账号权限分开验收。仪表板只应从授权的管理网络到达，测试账号应能查看指定命名空间的工作负载，同时无权读取 Secret 或修改资源。示例中的 `443:30780` 分别是 Service 端口和节点端口。

## 示例

```text
kubectl apply -f https://raw.githubusercontent.com/kubernetes/dashboard/v2.6.1/aio/deploy/recommended.yaml

kubectl edit svc -n kubernetes-dashboard kubernetes-dashboard

  type: ClusterIP  -->  type: NodePort

kubectl get svc,node  -n kubernetes-dashboard
kubernetes-dashboard        NodePort    10.200.215.169   <none>        443:30780/TCP   15m
```

以下 `1.yaml` 保留旧实验中的高权限绑定，供审查权限范围。不要将其应用到现有集群，也不要共享 Secret 输出。

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: hequan
  namespace: kubernetes-dashboard
---
apiVersion: v1
kind: Secret
metadata:
  name: hequan
  namespace: kubernetes-dashboard
  annotations:
    kubernetes.io/service-account.name: hequan
type: kubernetes.io/service-account-token
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: hequan
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: cluster-admin
subjects:
- kind: ServiceAccount
  name: hequan
  namespace: kubernetes-dashboard
```

```text
kubectl apply -f 1.yaml

kubectl -n kubernetes-dashboard describe secret hequan
```

## 参考资料

- [Kubernetes Dashboard 项目状态](https://kubernetes.io/docs/tasks/access-application-cluster/web-ui-dashboard/)
- [51CTO 原文](https://blog.51cto.com/hequan/5645421)
