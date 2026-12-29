---
title: "A Three-Node Kubernetes 1.14.2 Cluster with kubeadm"
date: "2019-06-05 15:43:40"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2405408"
lang: "en"
---
> **About this post**
>
> This post documents the complete process of deploying a Kubernetes 1.14.2 cluster with kubeadm on three CentOS 7 hosts: disabling firewalld/SELinux/swap, configuring the hosts file and kernel parameters, installing Docker and kubelet/kubeadm/kubectl (from the Aliyun mirror), pulling and retagging gcr.io images in advance to work around image-pull difficulties in mainland China, and finally initializing the master with kubeadm init, having the nodes join, and deploying the flannel network plugin.

> **Technical notes**
>
> Kubernetes 1.14 and CentOS 7 are out of support. These image, networking and package steps describe a historical setup. Kubernetes 1.24 removed built-in dockershim. Select a compatible CRI runtime and versioned package repository while retaining firewall and signature checks.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Image preload"]
    B["kubeadm init"]
    C["Worker 1"]
    D["Worker 2"]
    E["Flannel network"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
```

## Practical notes

Verify hostnames and connectivity to `192.168.100.111` from all three hosts. If a worker has registered but remains `NotReady`, check Flannel on that specific node. Once ready, test traffic between Pods on the two different workers.

### Kubernetes 1.14.2 Deployment with kubeadm

#### Hosts

> 192.168.100.111 k8s-master
> 192.168.100.112 k8s-node1
> 192.168.100.113 k8s-node2

#### Basic environment

```shell
systemctl stop firewalld
systemctl disable firewalld
sed -i 's/enforcing/disabled/' /etc/selinux/config
setenforce 0

swapoff -a
vim /etc/fstab

cat /etc/hosts
192.168.100.111 k8s-master
192.168.100.112 k8s-node1
192.168.100.113 k8s-node2

yum install ntpdate -y
ntpdate

yum install -y yum-utils device-mapper-persistent-data lvm2
yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo

yum install docker

systemctl enable docker && systemctl start docker

vim  /etc/sysctl.conf
net.bridge.bridge-nf-call-ip6tables = 1
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-arptables = 1

sysctl -p
```

#### Deployment

```shell
cat << EOF > /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://mirrors.aliyun.com/kubernetes/yum/repos/kubernetes-el7-x86_64
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://mirrors.aliyun.com/kubernetes/yum/doc/yum-key.gpg https://mirrors.aliyun.com/kubernetes/yum/doc/rpm-package-key.gpg
EOF

yum install -y kubelet kubeadm kubectl --disableexcludes=kubernetes
systemctl enable kubelet && systemctl start kubelet

kubeadm config images list  ## look up the required image versions

/kube-apiserver:v1.14.2
/kube-controller-manager:v1.14.2
/kube-scheduler:v1.14.2
/kube-proxy:v1.14.2
/pause:3.1
/etcd:3.3.10
/coredns:1.3.1

## Update the version numbers accordingly

K8S_VERSION=v1.14.2
ETCD_VERSION=3.3.10
DNS_VERSION=1.3.1
PAUSE_VERSION=3.1
FLANNEL_VERSION=v0.11.0-amd64

# Core components
docker pull /google_containers/kube-apiserver-amd64:$K8S_VERSION
docker pull /google_containers/kube-controller-manager-amd64:$K8S_VERSION
docker pull /google_containers/kube-scheduler-amd64:$K8S_VERSION
docker pull /google_containers/kube-proxy-amd64:$K8S_VERSION
docker pull /google_containers/etcd-amd64:$ETCD_VERSION
docker pull /google_containers/pause:$PAUSE_VERSION
docker pull /google_containers/coredns:$DNS_VERSION

# Network component

docker pull quay.io/coreos/flannel:$FLANNEL_VERSION

# Retag the images

docker tag /google_containers/kube-apiserver-amd64:$K8S_VERSION /kube-apiserver:$K8S_VERSION
docker tag /google_containers/kube-controller-manager-amd64:$K8S_VERSION /kube-controller-manager:$K8S_VERSION
docker tag /google_containers/kube-scheduler-amd64:$K8S_VERSION /kube-scheduler:$K8S_VERSION
docker tag /google_containers/kube-proxy-amd64:$K8S_VERSION /kube-proxy:$K8S_VERSION
docker tag /google_containers/etcd-amd64:$ETCD_VERSION /etcd:$ETCD_VERSION
docker tag /google_containers/pause:$PAUSE_VERSION /pause:$PAUSE_VERSION
docker tag /google_containers/coredns:$DNS_VERSION /coredns:$DNS_VERSION
```

#### Installation

```shell
kubeadm init --kubernetes-version=1.14.2 --pod-network-cidr=10.244.0.0/16 --apiserver-advertise-address=192.168.100.111

To start using your cluster, you need to run the following as a regular user:

###  Run on the master
  mkdir -p $HOME/.kube
  sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
  sudo chown $(id -u):$(id -g) $HOME/.kube/config

You should now deploy a pod network to the cluster.
Run "kubectl apply -f [podnetwork].yaml" with one of the options listed at:
  https://kubernetes.io/docs/concepts/cluster-administration/addons/

Then you can join any number of worker nodes by running the following on each as root:

## Run on the nodes
kubeadm join 192.168.100.111:6443 --token "${JOIN_TOKEN}" \
    --discovery-token-ca-cert-hash sha256:abf8f2694f738fcd199aa5bbf99491b0f9248b3750b1df7ba47450bbe9a75f81
```

```shell
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config

## Run on all three nodes
mkdir -p /etc/cni/net.d/
cat <<EOF> /etc/cni/net.d/10-flannel.conf
{"name":"cbr0","type":"flannel","delegate": {"isDefaultGateway": true}}
EOF
mkdir /usr/share/oci-umount/oci-umount.d -p
mkdir /run/flannel/
cat <<EOF> /run/flannel/subnet.env
FLANNEL_NETWORK=10.244.0.0/16
FLANNEL_SUBNET=10.244.0.1/24
FLANNEL_MTU=1450
FLANNEL_IPMASQ=true
EOF

## master
kubectl apply -f https://raw.githubusercontent.com/coreos/flannel/v0.10.0/Documentation/kube-flannel.yml
```

```shell
kubectl get nodes
```

```text
NAME         STATUS   ROLES    AGE   VERSION
k8s-master   Ready    master   50m   v1.14.2
k8s-node1    Ready    <none>   46m   v1.14.2
k8s-node2    Ready    <none>   46m   v1.14.2
```

---

## References

- [Creating a kubeadm cluster](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2405408)
