---
title: "Legacy Kubernetes Dashboard Deployment and Local Access"
date: "2022-07-05 10:15:57"
category: "python"
source: "https://blog.51cto.com/hequan/5442988"
lang: "en"
---
> **About this post**
>
> The original post covered Kubernetes Dashboard v2.6.0. The example below focuses on local access to an existing legacy test installation.

> **Technical notes**
>
> Kubernetes marks Dashboard as deprecated and unmaintained. Avoid new deployments of the legacy manifest and keep the management interface private. Use short-lived credentials with minimal permissions for existing instances.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Local browser"]
    B["Loopback port 8080"]
    C["Service port 443"]
    D["Dashboard Pod"]
    A --> B
    B --> C
    C --> D
```

## Practical notes

Check the service name and port in the namespace first. Open `https://127.0.0.1:8080/` on the same machine, verify the listener is bound only to loopback, and stop forwarding when finished.

## Inspect the legacy service and forward it to localhost

```shell
kubectl get svc,pods -n kubernetes-dashboard
kubectl port-forward -n kubernetes-dashboard --address 127.0.0.1 service/kubernetes-dashboard 8080:443
```

## References

- [Kubernetes Dashboard maintenance status](https://kubernetes.io/docs/tasks/access-application-cluster/web-ui-dashboard/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5442988)
