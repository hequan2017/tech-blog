---
title: "Connecting iView Admin 2.5 to a Token-Based Login API"
date: "2019-04-23 11:04:47"
category: "vue"
source: "https://blog.51cto.com/hequan/2383103"
lang: "en"
---
> **About this post**
>
> A record of the changes needed to hook iview-admin 2.5.0 up to a backend login API: in api/user.js, the login request is changed to POST /api/token, submitting the username and password; baseUrl is configured in config/index.js; libs/axios.js automatically attaches `Authorization: token xxx` to request headers; and the login response is handled in store/module/user.js.

> **Technical notes**
>
> These paths follow iView Admin 2.5. The backend defines the authorization scheme. Check that the request targets the application’s own API before attaching a token.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Login form"]
    B["Token endpoint"]
    C["User state"]
    D["Header injection"]
    E["Application API"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Simulate a token request failure. The page should remain on the login screen and subsequent requests should omit the previous user’s token. On success, compare the response structure with the `res.data` lookup so the entire response is never stored as a token.

api/user.js:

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

Configure `baseUrl` in config/index.js.

libs/axios.js:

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

In store/module/user.js, handle the login response: `const data = res.data`.

## References

- [Axios request and response interceptors](https://axios-http.com/docs/interceptors)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2383103)
