---
title: "Routing Hosts and Paths to an NGINX Service with Ingress"
date: "2022-09-06 18:57:08"
category: "cluster"
source: "https://blog.51cto.com/hequan/5656475"
lang: "en"
---
> **About this post**
>
> This post provides a complete example of using ingress-nginx in Kubernetes: it creates an nginx Deployment (3 replicas) and a Service (port 8000), then routes the `www.xxxx.com/web` path to that Service through an Ingress. It is intended to be used with an ingress-controller deployed in DaemonSet + HostNetwork mode.

> **Technical notes**
>
> The manifest now uses `networking.k8s.io/v1` and `ingressClassName`. Community ingress-nginx retired in March 2026. The rewrite annotations are controller-specific, so retest path handling when migrating to a maintained controller.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Host and path"]
    B["Ingress rule"]
    C["web Service 8000"]
    D["Three NGINX backends"]
    A --> B
    B --> C
    C --> D
```

## Practical notes

Reach `web:8000` from the same namespace first to confirm that traffic reaches port 80 on the Pods. Then request `/web` through the ingress with the configured Host header. For a 404, compare controller and backend logs to distinguish an unmatched rule from an unexpected upstream path.

## Example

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

## References

- [Kubernetes Ingress routing rules](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5656475)
