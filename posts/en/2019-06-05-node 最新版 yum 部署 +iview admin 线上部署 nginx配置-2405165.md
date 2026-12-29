---
title: "Deploying iView Admin with Node.js and Nginx Route Fallback"
date: "2019-06-05 11:08:11"
category: "vue"
source: "https://blog.51cto.com/hequan/2405165"
lang: "en"
---
> **About this post**
>
> The original build used Node.js 10 on CentOS. This guide covers choosing a build environment and configuring NGINX to serve an iView Admin app with history-mode routes.

> **Technical notes**
>
> Node.js 10 has reached end of life. Check the project's declared runtime range against the Node.js release schedule. Use an isolated environment to reproduce the old build.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Node.js build"]
    B["Static output"]
    C["Nginx"]
    D["Static file match"]
    E["HTML entry"]
    F["Vue router"]
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
```

## Practical notes

Open a nested route directly, then request an existing script and a missing one. Expect the application entry page, JavaScript and a 404 response respectively. Returning the entry page for a missing script makes the browser parse HTML as JavaScript.

## 1. Check the build environment

```shell
node --version
npm --version
```

## 2. Configure the NGINX fallback

This example assumes that assets live under `/static/`. Adjust the prefix to match the build output and configure a separate route for backend requests.

```nginx
location /static/ {
    try_files $uri =404;
}

location / {
    index index.html;
    try_files $uri $uri/ /index.html;
}
```

## References

- [Node.js release lifecycle](https://nodejs.org/en/about/previous-releases)
- [Nginx file matching and fallback rules](https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2405165)
