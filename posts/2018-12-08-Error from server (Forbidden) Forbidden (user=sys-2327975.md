---
title: "排查 Kubernetes 匿名访问节点代理时的 403 错误"
date: "2018-12-08 21:44:36"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2327975"
---
> **内容介绍**
>
> 分析节点代理返回 403 时出现的 `system:anonymous` 身份，定位客户端认证与资源授权之间的差异。

> **技术备注**
>
> 原文建议临时把匿名身份绑定到集群管理员角色，这会让未认证请求获得集群管理能力。已移除该命令。`nodes/proxy` 权限可访问节点上的敏感接口，即使是读取权限也应严格限制。

---

## 架构与流程

```mermaid
flowchart LR
    A["客户端请求"]
    B["认证身份"]
    C["匿名请求"]
    D["已认证身份"]
    E["RBAC 判断"]
    F["拒绝访问"]
    A --> B
    B --> C
    B --> D
    C --> F
    D --> E
```

## 实践要点

从报错中分开读取身份 `system:anonymous`、动作 `get` 与资源 `nodes/proxy`。先查请求是否携带预期身份，再确认业务是否确实需要节点代理权限。若只是查看 Pod 状态，可改用受限的命名空间读取权限，保留对匿名请求的拒绝。

## 1. 报错

```text
Error from server (Forbidden): Forbidden (user=system:anonymous, verb=get, resource=nodes, subresource=proxy)
```

## 2. 恢复预期的请求身份

先核对客户端当前选中的集群、用户和证书有效期，再通过审计记录确认请求的实际身份。若请求经过反向代理，检查认证信息是否在受信任的链路上正确交付。身份正确后仍被拒绝时，按具体资源和用途审查授权，避免扩大匿名访问范围。

## 参考资料

- [Kubernetes RBAC 最小权限实践](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [51CTO 原文](https://blog.51cto.com/hequan/2327975)
