---
title: "在 Vue 3 中同时使用 Element Plus 和 Ant Design Vue"
date: "2021-12-28 17:54:12"
category: "vue"
source: "https://blog.51cto.com/hequan/4853299"
---
> **内容介绍**
>
> 在 Vue 3 + Element Plus 项目里同时引入 Ant Design Vue 的入口配置：在 `main.js` 中引入 `ant-design-vue` 及其样式文件，然后链式 `app.use(Antd)`，与 ElementPlus（含 zh-cn 语言包）一起挂载到同一个应用实例上，实现两套组件库共存。

> **技术备注**
>
> 下方示例使用早期 Ant Design Vue 的全量样式入口。迁移时请核对已安装包提供的入口，并检查样式重置是否影响另一套组件。

---

## 架构与流程

```mermaid
flowchart LR
    A["Vue 应用"]
    B["Element Plus"]
    C["Ant Design Vue"]
    D["根组件"]
    E["页面挂载"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

## 实践要点

在同一页各放一个按钮和一个弹窗，依次检查样式加载顺序、键盘焦点与浮层遮挡。再比较引入第二个组件库前后的构建体积，决定是否只保留实际用到的组件。

#### main.js

```js
import { createApp } from 'vue'
import 'element-plus/dist/index.css'
import './style/element_visiable.scss'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
// 引入search前端初始化相关内容
import './core/search'
// 引入封装的router
import router from '@/router/index'
import run from '@/core/search.js'
import auth from '@/directive/auth'

import '@/permission'
import { store } from '@/store/index'

import App from './App.vue'
import Antd from 'ant-design-vue';
import 'ant-design-vue/dist/antd.css';

const app = createApp(App)
app.config.productionTip = false
app.use(run)
  .use(auth)
  .use(store)
  .use(router)
   .use(Antd)
  .use(ElementPlus, { locale: zhCn }).mount('#app')

export default app
```

#### 主要

```js
import App from './App.vue'
import Antd from 'ant-design-vue';
import 'ant-design-vue/dist/antd.css';

   .use(Antd)
```

## 参考资料

- [Vue 插件注册](https://vuejs.org/guide/reusability/plugins.html)
- [51CTO 原文](https://blog.51cto.com/hequan/4853299)
