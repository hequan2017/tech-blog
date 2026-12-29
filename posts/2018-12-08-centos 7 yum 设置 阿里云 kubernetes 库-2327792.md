---
title: "CentOS 7 配置阿里云 Kubernetes YUM 源与签名校验"
date: "2018-12-08 00:02:36"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2327792"
---
> **内容介绍**
>
> 本文给出 CentOS 7 配置阿里云 Kubernetes yum 源的方法：向/etc/yum.repos.d/kubernetes.repo 写入 repo 定义，指向阿里云镜像站 mirrors.aliyun.com 的 kubernetes-el7-x86_64 仓库，启用仓库并开启 rpm 包与仓库元数据两级 GPG 签名校验，之后即可用 yum 安装 kubelet / kubeadm 等集群组件。

> **技术备注**
>
> CentOS 7 与旧的 Kubernetes 软件源均已停止维护。新环境按目标次版本选择 `pkgs.k8s.io` 对应的仓库或可信镜像，仅替换发行版名称不能完成迁移。

---

## 架构与流程

```mermaid
flowchart LR
    A["目标次版本"]
    B["RPM 仓库"]
    C["签名校验"]
    D["kubeadm"]
    E["kubelet"]
    F["kubectl"]
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

## 实践要点

先确认目标 Kubernetes 次版本，再核对仓库元数据中的软件包版本和签名密钥来源。若仓库可用却找不到目标包，检查仓库路径和 CPU 架构。遇到验签错误，应核对受信任的发布密钥并保留校验。

## 1. 配置 repo 文件

```shell
cat <<EOF > /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://mirrors.aliyun.com/kubernetes/yum/repos/kubernetes-el7-x86_64/
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://mirrors.aliyun.com/kubernetes/yum/doc/yum-key.gpg
       https://mirrors.aliyun.com/kubernetes/yum/doc/rpm-package-key.gpg
EOF
```

## 参考资料

- [Kubernetes 软件包仓库迁移](https://kubernetes.io/blog/2023/08/15/pkgs-k8s-io-introduction/)
- [51CTO 原文](https://blog.51cto.com/hequan/2327792)
