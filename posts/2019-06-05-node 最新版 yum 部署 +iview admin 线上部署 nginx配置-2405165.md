---
title: "iView Admin 部署：Node.js 构建环境与 Nginx 路由回退"
date: "2019-06-05 11:08:11"
category: "vue"
source: "https://blog.51cto.com/hequan/2405165"
---
> **内容介绍**
>
> 原环境在 CentOS 上安装 Node.js 10，用 Nginx 托管 iView Admin 构建产物。以下说明构建环境选择和 history 路由刷新时的回退处理。

> **技术备注**
>
> Node.js 10 已停止维护。请同时核对项目声明的运行时范围和 Node.js 官方支持周期，旧版工具链仅在隔离环境中复现。

---

## 架构与流程

```mermaid
flowchart LR
    A["Node.js 构建"]
    B["静态产物"]
    C["Nginx"]
    D["匹配静态文件"]
    E["页面入口"]
    F["前端路由"]
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
```

## 实践要点

直接访问已发布的子路由，再测试一个真实脚本和一个不存在的脚本。子路由应返回页面入口，真实脚本应返回 JavaScript，缺失的脚本应返回 404，避免浏览器把首页 HTML 当作脚本解析。

## 1. 检查构建环境

```shell
node --version
npm --version
```

## 2. 配置 Nginx 页面回退

假设静态文件均位于 `/static/`。按实际构建路径调整该前缀，后端接口请求应配置独立路由。

```nginx
location /static/ {
    try_files $uri =404;
}

location / {
    index index.html;
    try_files $uri $uri/ /index.html;
}
```

## 参考资料

- [Node.js 版本维护周期](https://nodejs.org/en/about/previous-releases)
- [Nginx 文件匹配与回退规则](https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files)
- [51CTO 原文](https://blog.51cto.com/hequan/2405165)
