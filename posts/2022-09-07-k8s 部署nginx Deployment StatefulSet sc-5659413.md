---
title: "Kubernetes 中的 NGINX 多副本共享 NFS 卷"
date: "2022-09-07 16:59:43"
category: "cluster"
source: "https://blog.51cto.com/hequan/5659413"
---
> **内容介绍**
>
> 在 Kubernetes 中使用一个 1000 MiB 的共享 PVC，为三个 NGINX 副本挂载同一份网站目录。

> **技术备注**
>
> 先确认 `nfs-client` 的供给器可用，且共享存储允许多节点读写。若需要稳定的网络标识，应为 StatefulSet 配置 `serviceName` 和对应的无头 Service，不能仅替换 `kind` 字段。

---

## 架构与流程

```mermaid
flowchart LR
    A["Deployment"]
    B["三个 NGINX 副本"]
    C["共享 PVC"]
    D["动态 PV"]
    E["NFS 目录"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

三个副本都引用 `nginx-web-claim`，挂载后镜像自带的首页会被卷内容遮住。在共享目录放一个带版本号的测试页，分别向三个 Pod 请求它。若只有部分副本内容不同，逐一核对挂载点和绑定的 PVC，避免被 Service 的轮询结果误导。

## 示例

```yaml
kind: PersistentVolumeClaim
apiVersion: v1
metadata:
  name: nginx-web-claim
spec:
  storageClassName: nfs-client
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 1000Mi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-1
spec:
  selector:
    matchLabels:
      app: web-1
  replicas: 3
  template:
    metadata:
      labels:
        app: web-1
    spec:
      containers:
      - name: web-1
        image: nginx:1.23
        ports:
          - containerPort: 80
        volumeMounts:
        - name: test-storage
          mountPath: /usr/share/nginx/html
      volumes:
      - name: test-storage
        persistentVolumeClaim:
          claimName: nginx-web-claim
```

## 参考资料

- [Kubernetes 有状态工作负载](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [51CTO 原文](https://blog.51cto.com/hequan/5659413)
