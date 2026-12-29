---
title: "Token Authentication and Request Headers with iView Admin 2.1 and Django 2.1"
date: "2018-11-14 17:47:56"
category: "frontend"
source: "https://blog.51cto.com/hequan/2316979"
lang: "en"
---
> **About this post**
>
> This is the first post in a series on integrating iview-admin 2.1 (frontend) with Django 2.1 + DRF (backend) in a decoupled front-end/back-end setup, implementing login authentication and request header modification: the frontend attaches an `Authorization: Token xxx` header to every request except login in libs/axios.js; the backend uses djangorestframework's obtain_auth_token to issue tokens, configures TokenAuthentication, pagination, django-filter, and django-cors-headers to handle cross-origin requests, and provides a sample GetInfo endpoint that returns user information.

> **Technical notes**
>
> These settings use the names from the Django 2.1 era and allow only the local development origin. Merge the middleware into the existing configuration and retain CSRF protection. The `GetInfo` response is a static fixture.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Credentials"]
    B["DRF token endpoint"]
    C["Axios interceptor"]
    D["Auth check"]
    E["User profile"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Request `get_info` anonymously and with a signed-in test account. The first request should be denied and the second should identify the current user. The static administrator profile in the demo is a frontend fixture and must never drive authorization.

## Login Authentication + Modifying Request Headers

### Frontend

Description of the login-related files:

- `config/index.js`: configures the backend address for the dev environment
- `api/user.js`: login request parameters

```js
const data = {
  username: userName.valueOf(),
  password
}
```

Request header settings (`libs/axios.js`):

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

options = Object.assign(getInsideConfig.call(this, options.url), options)   // add options.url
```

### Backend

#### Installing DRF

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
        'rest_framework.renderers.BrowsableAPIRenderer'  # comment this out to disable the API web UI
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

## References

- [Django REST framework token authentication](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2316979)
