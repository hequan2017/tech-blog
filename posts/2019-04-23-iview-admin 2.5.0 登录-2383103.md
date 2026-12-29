---
title: "iView Admin 2.5 对接登录接口与令牌认证"
date: "2019-04-23 11:04:47"
category: "vue"
source: "https://blog.51cto.com/hequan/2383103"
---
> **内容介绍**
>
> 记录 iview-admin 2.5.0 对接后端登录接口的改造点：api/user.js 中 login 请求改为 POST /api/token 提交用户名密码，config/index.js 配置 baseUrl，libs/axios.js 在请求头中自动附带 `Authorization: token xxx`，store/module/user.js 中处理登录返回数据。

> **技术备注**
>
> 这里使用 iView Admin 2.5 的目录结构。认证方案由后端约定，附加令牌前应确认请求目标属于本应用的接口。

---

## 架构与流程

```mermaid
flowchart LR
    A["登录表单"]
    B["令牌接口"]
    C["用户状态"]
    D["请求头注入"]
    E["业务接口"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

模拟一次令牌接口失败，确认页面停留在登录页，后续请求不会带上之前账号的令牌。成功时比较服务端实际响应结构与 `res.data` 的读取位置，避免把整个响应对象存成令牌。

api/user.js：

```javascript
export const login = ({ userName, password }) => {
  const data = {
    username: userName,
    password
  }
  return axios.request({
    url: '/api/token',
    data,
    method: 'post'
  })
}
```

config/index.js 中配置 `baseUrl`。

libs/axios.js：

```javascript
import { getToken } from '@/libs/util'

export function getInsideConfig () {
    const config = {
      baseURL: this.baseUrl,
      headers: {
        //
      }
    }
    if (getToken()) {
      config.headers['Authorization'] = `token ${getToken()}`
    }
    return config
  }
```

store/module/user.js 中处理登录返回：`const data = res.data`。

## 参考资料

- [Axios 请求和响应拦截器](https://axios-http.com/docs/interceptors)
- [51CTO 原文](https://blog.51cto.com/hequan/2383103)
