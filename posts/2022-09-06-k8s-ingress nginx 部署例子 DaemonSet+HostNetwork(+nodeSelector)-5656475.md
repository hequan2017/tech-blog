---
title: "用 Ingress 将域名和路径路由到 NGINX 服务"
date: "2022-09-06 18:57:08"
category: "cluster"
source: "https://blog.51cto.com/hequan/5656475"
---
> **内容介绍**
>
> 本文给出 ingress-nginx 在 Kubernetes 中的完整应用示例：创建 nginx Deployment（3 副本）与 Service（8000 端口），再通过 Ingress 将 `www.xxxx.com/web` 路径路由到该 Service。适用于配合 DaemonSet + HostNetwork 模式的 ingress-controller 使用。

> **技术备注**
>
> 清单已改用 `networking.k8s.io/v1` 和 `ingressClassName`。社区 ingress-nginx 已于 2026 年 3 月停止维护，文中的路径重写注解是该控制器的历史用法。迁移时需按目标控制器重新验证改写规则。

---

## 架构与流程

```mermaid
flowchart LR
    A["域名与路径"]
    B["Ingress 规则"]
    C["web 服务 8000"]
    D["三个 NGINX 后端"]
    A --> B
    B --> C
    C --> D
```

## 实践要点

先在集群内访问 `web:8000`，确认请求能到达 Pod 的 80 端口。再通过入口访问 `/web`，保留规则中的 Host 头。若直连成功而入口返回 404，对照控制器和后端日志，区分规则未命中与后端路径未改写。

## 示例

```shell
kubectl create ns test
```

`nginx-deployment.yaml`
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  namespace: test
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx-web
  template:
    metadata:
      name: nginx-test
      labels:
        app: nginx-web
    spec:
      containers:
      - image: nginx
        name: nginx1
        imagePullPolicy: IfNotPresent
```

`nginx-server.yaml`
```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: test
spec:
  selector:
    app: nginx-web
  ports:
  - port: 8000
    protocol: TCP
    targetPort: 80
```

`nginx-ingress.yaml`
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: example-ingress
  namespace: test
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: 'false'
spec:
  ingressClassName: nginx
  rules:
    - host: www.xxxx.com
      http:
        paths:
          - path: /web
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 8000
```

## 参考资料

- [Kubernetes Ingress 路由规则](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [51CTO 原文](https://blog.51cto.com/hequan/5656475)
