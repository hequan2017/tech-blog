---
title: "Deploying Kubernetes Dashboard 2.6.1 and Reviewing Access"
date: "2022-09-02 16:21:41"
category: "cluster"
source: "https://blog.51cto.com/hequan/5645421"
lang: "en"
---
> **About this post**
>
> This post records the deployment and access configuration of Kubernetes Dashboard v2.6.1: a one-click install via the official recommended.yaml, changing the Service to NodePort to expose port 443, creating a ServiceAccount and a Secret and binding them to the cluster-admin ClusterRole, and finally obtaining the login token with describe secret.

> **Technical notes**
>
> The Kubernetes Dashboard project has been archived. The v2.6.1 lab below combines a long-lived token, `cluster-admin` privileges and NodePort exposure. Avoid this combination. For new environments, select a maintained management tool and restrict access and account permissions.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Admin network"]
    B["Dashboard"]
    C["Service account"]
    D["RBAC authorization"]
    E["Namespaced resources"]
    A --> B
    B --> D
    C --> D
    D --> E
```

## Practical notes

Test network exposure and account privileges separately. Limit dashboard access to the authorized management network and verify that a test account can view workloads in its namespace but cannot read Secrets or modify resources. In `443:30780`, 443 is the Service port and 30780 is the node port.

## Example

```text
kubectl apply -f https://raw.githubusercontent.com/kubernetes/dashboard/v2.6.1/aio/deploy/recommended.yaml

kubectl edit svc -n kubernetes-dashboard kubernetes-dashboard

  type: ClusterIP  -->  type: NodePort

kubectl get svc,node  -n kubernetes-dashboard
kubernetes-dashboard        NodePort    10.200.215.169   <none>        443:30780/TCP   15m
```

The historical `1.yaml` illustrates the scope of this privileged binding. Do not apply it to an existing cluster or share the Secret output.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: hequan
  namespace: kubernetes-dashboard
---
apiVersion: v1
kind: Secret
metadata:
  name: hequan
  namespace: kubernetes-dashboard
  annotations:
    kubernetes.io/service-account.name: hequan
type: kubernetes.io/service-account-token
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: hequan
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: cluster-admin
subjects:
- kind: ServiceAccount
  name: hequan
  namespace: kubernetes-dashboard
```

```text
kubectl apply -f 1.yaml

kubectl -n kubernetes-dashboard describe secret hequan
```

## References

- [Kubernetes Dashboard project status](https://kubernetes.io/docs/tasks/access-application-cluster/web-ui-dashboard/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5645421)
