---
title: "Testing NodePort Routing with ingress-nginx 0.25.1"
date: "2019-08-26 14:27:23"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2432608"
lang: "en"
---
> **About this post**
>
> This post documents the process and examples for deploying ingress-nginx 0.25.1 on a Kubernetes cluster: downloading the official mandatory.yaml and using sed to replace image references with a China-based registry, exposing ports 32080/32443 through a NodePort Service, and scaling up controller replicas; it then demonstrates Layer-7 routing with the myapp Deployment + Service + Ingress trio, verifying access via the NodePort after pointing the client hosts file to the node IP.

> **Technical notes**
>
> The installation section records a 2019 controller. Community ingress-nginx retired in March 2026. Do not reuse this installation manifest for a new deployment. The application’s Ingress now shows `networking.k8s.io/v1` for migration and may not work on the original cluster.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Client hostname"]
    B["NodePort"]
    C["Ingress controller"]
    D["Ingress rule"]
    E["myapp Service"]
    F["NGINX Pod"]
    A --> B
    B --> C
    D --> C
    C --> E
    E --> F
```

## Practical notes

After mapping the test hostname to a node, use HTTP port `32080`. A successful connection to the default site suggests comparing the Host header with `myapp.hequan.com`. If the rule matches but has no backend, compare the Service selector with Pod labels.

## 1. Overview

Official deployment documentation: https://github.com/kubernetes/ingress-nginx/blob/master/docs/deploy/
(the domain was missing in the original; completed with github.com)

Ingress adds Layer-7 awareness to the cluster, allowing routing and forwarding
based on HTTP headers, paths, and more.

## 2. Deployment

The original download URL no longer works. This historical image substitution assumes a local archived copy of `mandatory.yaml`.

```shell
sed -i 's#quay.io/kubernetes-ingress-controller/nginx-ingress-controller#registry.aliyuncs.com/google_containers/nginx-ingress-controller#g' mandatory.yaml
```

service-nodeport.yaml (the label prefix `app.kubernetes.io` was missing in the
original and has been completed):

```yaml
apiVersion: v1
kind: Service
metadata:
  name: ingress-nginx
  namespace: ingress-nginx
  labels:
    app.kubernetes.io/name: ingress-nginx
    app.kubernetes.io/part-of: ingress-nginx
spec:
  type: NodePort
  ports:
    - name: http
      port: 80
      targetPort: 80
      protocol: TCP
      nodePort: 32080  # http
    - name: https
      port: 443
      targetPort: 443
      protocol: TCP
      nodePort: 32443  # https
  selector:
    app.kubernetes.io/name: ingress-nginx
    app.kubernetes.io/part-of: ingress-nginx
```

Create the resources:

```shell
kubectl create -f mandatory.yaml
kubectl create -f service-nodeport.yaml
```

## 3. Verification

```shell
kubectl get pod -n ingress-nginx -o wide

# scale to 2 replicas
kubectl scale --replicas=2 deploy/nginx-ingress-controller -n ingress-nginx
```

## 4. Example: the myapp trio

deploy-demo.yaml (the original had broken indentation mixed with full-width
spaces, fixed as valid YAML):

```yaml
apiVersion: v1
kind: Service
metadata:
  name: myapp
  namespace: default
spec:
  selector:
    app: myapp
    release: stable
  ports:
  - name: myapp
    port: 80
    targetPort: 80
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp
  namespace: default
spec:
  selector:
    matchLabels:
      app: myapp
      release: stable
  replicas: 3
  template:
    metadata:
      labels:
        app: myapp
        release: stable
    spec:
      containers:
      - name: myapp
        image: nginx
        imagePullPolicy: IfNotPresent
        ports:
        - name: myapp
          containerPort: 80
```

ingress-myapp.yaml (the host and path values were missing in the original,
completed per the example):

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ingress-myapp
  namespace: default
spec:
  ingressClassName: nginx
  rules:
  - host: myapp.hequan.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: myapp
            port:
              number: 80
```

Create and verify:

```shell
kubectl create -f deploy-demo.yaml
kubectl create -f ingress-myapp.yaml
```

Modify the client hosts file (node IP):

```shell
192.168.100.112    myapp.hequan.com
```

Browse to `http://myapp.hequan.com:32080`

## References

- [Ingress NGINX retirement and migration](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2432608)
