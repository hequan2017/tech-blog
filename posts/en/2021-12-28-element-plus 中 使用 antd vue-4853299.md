---
title: "Using Element Plus and Ant Design Vue Together in Vue 3"
date: "2021-12-28 17:54:12"
category: "vue"
source: "https://blog.51cto.com/hequan/4853299"
lang: "en"
---
> **About this post**
>
> Entry configuration for bringing Ant Design Vue into a Vue 3 + Element Plus project: import `ant-design-vue` and its stylesheet in `main.js`, then chain `app.use(Antd)` and mount it on the same application instance together with ElementPlus (including the zh-cn locale), so that the two component libraries coexist.

> **Technical notes**
>
> This example uses an older Ant Design Vue stylesheet entry. Check the installed package for supported entry points and verify that global resets leave the other library’s components intact.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Vue app"]
    B["Element Plus"]
    C["Ant Design Vue"]
    D["Root component"]
    E["Page mount"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

## Practical notes

Place a button and a dialog from each library on one page. Inspect stylesheet order, keyboard focus and overlay stacking. Compare bundle sizes before and after adding the second library to decide whether to register only the components in use.

#### main.js

```js
import { createApp } from 'vue'
import 'element-plus/dist/index.css'
import './style/element_visiable.scss'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
// Import the search frontend initialization
import './core/search'
// Import the encapsulated router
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

#### Key parts

```js
import App from './App.vue'
import Antd from 'ant-design-vue';
import 'ant-design-vue/dist/antd.css';

   .use(Antd)
```

## References

- [Registering Vue plugins](https://vuejs.org/guide/reusability/plugins.html)
- [Original post on 51CTO](https://blog.51cto.com/hequan/4853299)
