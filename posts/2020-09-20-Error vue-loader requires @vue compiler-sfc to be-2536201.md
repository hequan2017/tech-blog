---
title: "排查 vue-loader 找不到 @vue/compiler-sfc 的构建错误"
date: "2020-09-20 12:59:35"
category: "frontend"
source: "https://blog.51cto.com/hequan/2536201"
---
> **内容介绍**
>
> 排查 webpack 项目中 `vue-loader` 无法解析单文件组件编译器的错误。先确认 Vue 主版本，再检查实际加载的编译器。

> **技术备注**
>
> Vue 2.7 的官方升级说明列出了 `vue-loader@^15.10.0`。仅凭加载器版本号大于 14，无法判定项目误装了 Vue 3 工具链。

---

## 架构与流程

```mermaid
flowchart LR
    A["项目依赖树"]
    B["Vue 版本"]
    C["加载器版本"]
    D["编译器版本"]
    E["兼容性核对"]
    F["重新构建"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
```

## 实践要点

先对照锁文件和实际安装树，找出哪个依赖引入了报错的加载器。记录 Vue、加载器和单文件组件编译器的版本，调整不匹配的依赖后，用同一个最小组件重新构建。

## 1. 错误信息

```text
vue-loader requires @vue/compiler-sfc to be present in the dependency tree.
```

## 2. 检查项目依赖

```shell
npm ls vue vue-loader vue-template-compiler @vue/compiler-sfc
```

- **Vue 2.6 及更早版本**：检查 `vue-template-compiler` 是否与 `vue` 版本一致，加载器应兼容当前 webpack 版本。
- **Vue 2.7**：按迁移说明核对加载器版本，确认其他测试工具是否还依赖 `vue-template-compiler`。
- **Vue 3**：确认构建环境可以解析与 Vue 版本匹配的 `@vue/compiler-sfc`。

## 参考资料

- [Vue 2.7 构建依赖升级指南](https://blog.vuejs.org/posts/vue-2-7-naruto)
- [51CTO 原文](https://blog.51cto.com/hequan/2536201)
