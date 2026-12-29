---
title: "Per-Pod Storage and Ingress for a StatefulSet"
date: "2019-09-12 11:52:40"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2437663"
lang: "en"
---
> **About this post**
>
> This article uses an Nginx example to demonstrate the typical pattern of a Kubernetes StatefulSet: first define a Headless Service (clusterIP: None), then create a web application with two replicas; use volumeClaimTemplates to give each Pod its own NFS storage (1Gi); finally, add an Ingress that forwards external requests to the service.

> **Technical notes**
>
> Kubernetes 1.22 removed the beta Ingress API used in the original post. The example now uses the stable path and backend fields. It assumes an `nfs` StorageClass and a default ingress controller that supports headless Services.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Ingress"]
    B["Headless Service"]
    C["web-0"]
    D["web-1"]
    E["Volume 1"]
    F["Volume 2"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
```

## Practical notes

Place distinct markers in the document roots of `web-0` and `web-1` and record their PVCs. Recreate one test Pod and verify that its ordinal reattaches to the original volume. Alternating responses through Ingress can simply reflect different files on the two independent volumes.

## 1. k8s StatefulSet Example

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
  clusterIP: None            # Headless Service: no ClusterIP allocated, for stable addressing by the StatefulSet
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
  serviceName: "nginx"     # ties to the Headless Service of the same name above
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
  volumeClaimTemplates:    # automatically creates a separate PVC for each Pod
  - metadata:
      name: www
    spec:
      accessModes: [ "ReadWriteOnce" ]
      storageClassName: "nfs"
      resources:
        requests:
          storage: 1Gi
```

## 2. Ingress Example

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

## References

- [StatefulSet network identity and storage](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2437663)
