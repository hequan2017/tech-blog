---
title: "ingress-nginx 0.25.1 的 NodePort 部署与路由测试"
date: "2019-08-26 14:27:23"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2432608"
---
> **内容介绍**
>
> 本文记录 Kubernetes 集群部署 ingress-nginx 0.25.1 的过程与示例：下载官方 mandatory.yaml 并用 sed 把镜像替换为国内仓库，通过 NodePort Service 暴露 32080/32443 端口，扩容 controller 副本；随后以 myapp 的 Deployment + Service + Ingress 三件套演示七层路由，修改客户端 hosts 指向 node IP 后经 NodePort 访问验证。

> **技术备注**
>
> 以下安装部分对应 2019 年的旧版控制器。社区 ingress-nginx 已于 2026 年 3 月退役，不能将旧清单直接用于新部署。应用示例中的 Ingress 资源已改写为 `networking.k8s.io/v1`，供迁移时对照，旧集群未必支持。

---

## 架构与流程

```mermaid
flowchart LR
    A["客户端域名"]
    B["节点端口"]
    C["入口控制器"]
    D["Ingress 规则"]
    E["myapp 服务"]
    F["NGINX Pod"]
    A --> B
    B --> C
    D --> C
    C --> E
    E --> F
```

## 实践要点

按示例将测试域名解析到节点后，浏览器应访问 HTTP 端口 `32080`。若 TCP 已连接但返回默认站点，核对实际 Host 头与 `myapp.hequan.com` 是否匹配。若规则已命中却无可用后端，再比较 Service 选择器与 Pod 标签。

## 1. 说明

官方部署文档： https://github.com/kubernetes/ingress-nginx/blob/master/docs/deploy/
（原文链接域名缺失，已补全 github.com）

ingress 为集群增加了七层的识别能力，可以根据 http header、path 等进行路由转发。

## 2. 部署

原文的下载地址已失效。以下保留对本地存档文件 `mandatory.yaml` 的镜像名称替换示例。

```shell
sed -i 's#quay.io/kubernetes-ingress-controller/nginx-ingress-controller#registry.aliyuncs.com/google_containers/nginx-ingress-controller#g' mandatory.yaml
```

service-nodeport.yaml（原文 label 前缀 `app.kubernetes.io` 缺失，已补全）：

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

创建资源：

```shell
kubectl create -f mandatory.yaml
kubectl create -f service-nodeport.yaml
```

## 3. 检查

```shell
kubectl get pod -n ingress-nginx -o wide

# 扩容到 2 个副本
kubectl scale --replicas=2 deploy/nginx-ingress-controller -n ingress-nginx
```

## 4. 例子：myapp 三件套

deploy-demo.yaml（原文缩进错乱、混有全角空格，已按合法 YAML 修复）：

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

ingress-myapp.yaml（原文 host、path 值缺失，按示例补全）：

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

创建并验证：

```shell
kubectl create -f deploy-demo.yaml
kubectl create -f ingress-myapp.yaml
```

修改客户端 hosts（node 节点 IP）：

```shell
192.168.100.112    myapp.hequan.com
```

浏览器访问 `http://myapp.hequan.com:32080`

## 参考资料

- [Ingress NGINX 退役与迁移](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [51CTO 原文](https://blog.51cto.com/hequan/2432608)
