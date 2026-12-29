---
title: "StatefulSet 独立存储与 Ingress 访问示例"
date: "2019-09-12 11:52:40"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2437663"
---
> **内容介绍**
>
> 本文用 Nginx 示例演示 Kubernetes StatefulSet 的典型写法：先定义 Headless Service（clusterIP: None），再创建两个副本的 web 应用；通过 volumeClaimTemplates 为每个 Pod 分配独立的 NFS 存储（1Gi）；最后附一个 Ingress，把外部请求转发到该服务。

> **技术备注**
>
> 原文使用的 Ingress 测试版 API 已于 Kubernetes 1.22 移除。下方示例已更新路径和后端字段。需预先提供 `nfs` 存储类和能处理无头 Service 的默认入口控制器。

---

## 架构与流程

```mermaid
flowchart LR
    A["Ingress"]
    B["无头服务"]
    C["web-0"]
    D["web-1"]
    E["独立卷一"]
    F["独立卷二"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
```

## 实践要点

分别在 `web-0` 和 `web-1` 的网站目录放入不同标记，记录每个 Pod 绑定的 PVC。重建一个测试副本后，原序号应重新挂载对应的卷。经入口访问时若内容交替出现，先确认两份独立存储中的文件是否一致。

## 1. k8s StatefulSet 例子

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx
  labels:
    app: nginx
spec:
  ports:
  - port: 80
    name: web
  clusterIP: None            # Headless Service：不分配 ClusterIP，供 StatefulSet 稳定寻址
  selector:
    app: nginx
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: web
spec:
  selector:
    matchLabels:
      app: nginx           # has to match .spec.template.metadata.labels
  serviceName: "nginx"     # 关联上面同名的 Headless Service
  replicas: 2              # by default is 1
  template:
    metadata:
      labels:
        app: nginx        # has to match .spec.selector.matchLabels
    spec:
      terminationGracePeriodSeconds: 10
      containers:
      - name: nginx
        image: nginx
        ports:
        - containerPort: 80
          name: web
        volumeMounts:
        - name: www
          mountPath: /usr/share/nginx/html
  volumeClaimTemplates:    # 为每个 Pod 自动创建一份独立 PVC
  - metadata:
      name: www
    spec:
      accessModes: [ "ReadWriteOnce" ]
      storageClassName: "nfs"
      resources:
        requests:
          storage: 1Gi
```

## 2. Ingress 例子

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ingress-web
  namespace: default
spec:
  rules:
  - http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: nginx
            port:
              number: 80
```

## 参考资料

- [StatefulSet 网络标识与存储](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [51CTO 原文](https://blog.51cto.com/hequan/2437663)
