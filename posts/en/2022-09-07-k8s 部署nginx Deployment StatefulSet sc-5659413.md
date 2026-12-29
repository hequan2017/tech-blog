---
title: "Sharing an NFS Volume Across NGINX Replicas in Kubernetes"
date: "2022-09-07 16:59:43"
category: "cluster"
source: "https://blog.51cto.com/hequan/5659413"
lang: "en"
---
> **About this post**
>
> This deployment mounts the same website directory in three NGINX replicas using a shared 1000 MiB claim.

> **Technical notes**
>
> Check that the `nfs-client` provisioner is running and the share supports multiple writers. For stable network identities, configure a StatefulSet with `serviceName` and the matching headless Service. Changing `kind` alone is insufficient.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Deployment"]
    B["Three NGINX replicas"]
    C["Shared PVC"]
    D["Dynamic PV"]
    E["NFS directory"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

All three replicas use `nginx-web-claim`, which masks the image’s built-in home page. Put a versioned test page in the share and request it from each Pod individually. If responses differ, check the mounts and PVC bindings without routing requests through the Service.

## Example

```yaml
kind: PersistentVolumeClaim
apiVersion: v1
metadata:
  name: nginx-web-claim
spec:
  storageClassName: nfs-client
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 1000Mi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-1
spec:
  selector:
    matchLabels:
      app: web-1
  replicas: 3
  template:
    metadata:
      labels:
        app: web-1
    spec:
      containers:
      - name: web-1
        image: nginx:1.23
        ports:
          - containerPort: 80
        volumeMounts:
        - name: test-storage
          mountPath: /usr/share/nginx/html
      volumes:
      - name: test-storage
        persistentVolumeClaim:
          claimName: nginx-web-claim
```

## References

- [Kubernetes StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5659413)
