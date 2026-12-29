---
title: "Troubleshooting the Missing @vue/compiler-sfc Error in vue-loader"
date: "2020-09-20 12:59:35"
category: "frontend"
source: "https://blog.51cto.com/hequan/2536201"
lang: "en"
---
> **About this post**
>
> Diagnose a webpack build where `vue-loader` cannot resolve the single-file component compiler. Identify the Vue major version and the compiler the loader resolves.

> **Technical notes**
>
> The Vue 2.7 upgrade guide lists `vue-loader@^15.10.0`. A loader version above 14 does not by itself indicate a Vue 3 toolchain mismatch.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Dependency tree"]
    B["Vue version"]
    C["Loader version"]
    D["Compiler version"]
    E["Compatibility check"]
    F["Rebuild"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
```

## Practical notes

Compare the lockfile with the installed tree to identify which dependency introduced the failing loader. Record the Vue, loader and single-file component compiler versions. Fix the mismatch and rebuild the same minimal component.

## 1. Build error

```text
vue-loader requires @vue/compiler-sfc to be present in the dependency tree.
```

## 2. Inspect project dependencies

```shell
npm ls vue vue-loader vue-template-compiler @vue/compiler-sfc
```

- For **Vue 2.6 and earlier**, match `vue-template-compiler` to `vue` and check loader compatibility with webpack.
- For **Vue 2.7**, check the loader against the migration guide and review whether test tools still depend on `vue-template-compiler`.
- For **Vue 3**, verify that the build can resolve `@vue/compiler-sfc` matching the installed Vue release.

## References

- [Vue 2.7 build dependency upgrade guide](https://blog.vuejs.org/posts/vue-2-7-naruto)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2536201)
