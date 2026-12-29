---
title: "Alibaba Cloud Kubernetes YUM Repository and Signature Checks on CentOS 7"
date: "2018-12-08 00:02:36"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2327792"
lang: "en"
---
> **About this post**
>
> This post shows how to configure the Alibaba Cloud Kubernetes yum repository on CentOS 7: write the repo definition to /etc/yum.repos.d/kubernetes.repo, pointing to the kubernetes-el7-x86_64 repository on the Alibaba Cloud mirror site mirrors.aliyun.com, enable the repository, and turn on GPG signature verification at both the RPM package and repository metadata levels. Afterwards, you can use yum to install cluster components such as kubelet / kubeadm.

> **Technical notes**
>
> CentOS 7 and the legacy Kubernetes repositories are out of support. Select the appropriate `pkgs.k8s.io` repository or trusted mirror for the target minor release. Changing the OS name in the old URL is insufficient.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Minor release"]
    B["RPM repository"]
    C["Signature check"]
    D["kubeadm"]
    E["kubelet"]
    F["kubectl"]
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

## Practical notes

Choose the Kubernetes minor release first, then check advertised package versions and the source of the signing key. If the repository works but the package is missing, verify its path and CPU architecture. Resolve signature errors against trusted release keys with verification enabled.

## 1. Configure the repo file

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

## References

- [Kubernetes package repository migration](https://kubernetes.io/blog/2023/08/15/pkgs-k8s-io-introduction/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2327792)
