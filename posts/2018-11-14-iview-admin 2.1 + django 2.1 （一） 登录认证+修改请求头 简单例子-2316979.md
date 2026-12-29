---
title: "iView Admin 2.1 与 Django 2.1：登录认证和请求头配置"
date: "2018-11-14 17:47:56"
category: "frontend"
source: "https://blog.51cto.com/hequan/2316979"
---
> **内容介绍**
>
> 本文是 iview-admin 2.1（前端）与 Django 2.1 + DRF（后端）前后端分离对接系列的第一篇，实现登录认证与请求头改造：前端在 libs/axios.js 中为除 login 外的请求统一附加 `Authorization: Token xxx` 头；后端用 djangorestframework 的 obtain_auth_token 签发 Token，配置 TokenAuthentication、分页、django-filter 与 django-cors-headers 解决跨域，并给出返回用户信息的 GetInfo 示例接口。

> **技术备注**
>
> 示例保留 Django 2.1 时代的配置名，跨域策略只开放本地开发来源。合并中间件时请保留已有的 CSRF 防护。`GetInfo` 的返回数据是静态样本。

---

## 架构与流程

```mermaid
flowchart LR
    A["登录参数"]
    B["DRF 令牌接口"]
    C["Axios 拦截器"]
    D["认证检查"]
    E["用户信息"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

分别用匿名请求和已登录的测试账号访问 `get_info`。匿名请求应被拒绝，登录后返回的身份应来自当前用户。文中的固定管理员资料仅供前端联调，不能作为实际授权依据。

## 登录认证+修改请求头

### 前端

登录相关文件说明：

- `config/index.js`：dev 环境配置后端地址
- `api/user.js`：登录请求参数

```js
const data = {
  username: userName.valueOf(),
  password
}
```

请求头设置（`libs/axios.js`）：

```js
function getInsideConfig (url) {
  const config = {
    baseURL: this.baseUrl,
    headers: {
      //
    }
  }
  if (url !== 'login' && store.state.user.token) {
    config.headers['Authorization'] = 'Token ' + store.state.user.token
  }
  return config
}

options = Object.assign(getInsideConfig.call(this, options.url), options)   // 添加 options.url
```

### 后端

#### 安装drf

```shell
pip install djangorestframework django-cors-headers
```

#### settings.py

```python
INSTALLED_APPS = [
    'rest_framework.authtoken',
    'corsheaders',
    'django_filters',
]

# REST_FRAMEWORK
# http://drf.jiuyou.info/#/drf/requests

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.BasicAuthentication',
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',

    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer'  # 注释掉 可以关闭 api web界面
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        # 'rest_framework.permissions.AllowAny',
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.LimitOffsetPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_FILTER_BACKENDS': ('django_filters.rest_framework.DjangoFilterBackend',)
}

CORS_ORIGIN_ALLOW_ALL = False
CORS_ORIGIN_WHITELIST = ('localhost:8080',)
```

#### urls.py

```python
from rest_framework.authtoken import views

path('api-token-auth', views.obtain_auth_token),

path('get_info',GetInfo.as_view()),
```

#### views.py

```python
from rest_framework import permissions
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response

class GetInfo(APIView):

    def get(self, request):
        admin = {
            'name': 'super_admin',
            'user_id': '1',
            'access': ['super_admin', 'admin'],
            'token': 'super_admin',
            'avator': 'https://file.iviewui.com/dist/a0e88e83800f138b94d2414621bd9704.png'
        }
        return Response(admin)
```

## 参考资料

- [Django REST framework 令牌认证](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [51CTO 原文](https://blog.51cto.com/hequan/2316979)
