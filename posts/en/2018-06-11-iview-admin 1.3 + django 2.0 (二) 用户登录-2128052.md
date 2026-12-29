---
title: "iView Admin 1.3 and Django 2.0, Part 2 – Login and Asset API Authentication"
date: "2018-06-11 14:51:33"
category: "vue"
source: "https://blog.51cto.com/hequan/2128052"
lang: "en"
---
> **About this post**
>
> The iView Admin 1.3 frontend obtains a token from Django REST framework and uses an Axios interceptor to authenticate asset requests. The backend checks identity and paginates results.

> **Technical notes**
>
> The original storage pattern and configuration names are preserved. The login form template was missing from the source. Avoid storing duplicate tokens, retain CSRF checks for session requests and use separate parameters for page number and page size.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Sign-in form"]
    B["DRF token"]
    C["Request interceptor"]
    D["Auth check"]
    E["Asset list"]
    F["Access denied"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

## Practical notes

Fetch the asset list after sign-in, then sign out and repeat the request in the same browser. Check the cookie, local storage and authorization header for stale credentials. The asset endpoint must reject unauthenticated requests.

## 1. Frontend: iview-admin

### main.js: axios request interceptor

```javascript
import axios from 'axios';

axios.interceptors.request.use(
    config => {
        let ttoken = JSON.parse(localStorage.getItem('token'));
        if (ttoken !== null) {
            config.headers['Authorization'] = 'Token ' + ttoken;
        }
        return config;
    }, function (error) {
        return Promise.reject(error);
    }
);

axios.defaults.withCredentials = true;
Vue.prototype.$ajax = axios;
```

### logo.vue: login submission

```html
<template>
    <Alert v-show="isshow" type="error" show-icon closable>
        Submission error
        <span slot="desc">{{ e }} </span>
    </Alert>
</template>

<script>
import Cookies from 'js-cookie';
export default {
    data () {
        return {
            form: {
                username: 'admin',
                password: '1qaz.2wsx'
            },
            isshow: '',
            e: '',
            rules: {
                username: [
                    { required: true, message: 'Username cannot be empty', trigger: 'blur' }
                ],
                password: [
                    { required: true, message: 'Password cannot be empty', trigger: 'blur' }
                ]
            }
        };
    },
    methods: {
        handleSubmit: function () {
            this.$refs.loginForm.validate((valid) => {
                if (valid) {
                    this.$ajax.post('http://127.0.0.1:8000/api-token-auth', this.form)
                        .then((res) => {
                            console.log(res);
                            if (res.statusText !== 'OK') {
                                this.isshow = true;
                                this.e = JSON.stringify(res.data.data);
                            } else {
                                Cookies.set('user', this.form.username);
                                localStorage.setItem('token', JSON.stringify(res.data.token));
                                this.$store.commit('setAvator', 'https://ss1.bdstatic.com/70cFvXSh_Q1YnxGkpoWK1HF6hhy/it/u=3448484253,3685836170&fm=27&gp=0.jpg');
                                if (this.form.username === 'iview_admin') {
                                    Cookies.set('access', 0);
                                } else {
                                    Cookies.set('access', 1);
                                }
                                this.$router.push({
                                    name: 'home_index'
                                });
                            }
                        });
                }
            });
        }
    }
};
</script>
```

## 2. Backend: Django

### settings.py

```python
INSTALLED_APPS = [
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
]

# http://www.django-rest-framework.org/api-guide/permissions/#api-reference
# rest-framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.BasicAuthentication',
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',

    ),
    'DEFAULT_PERMISSION_CLASSES': (
        # 'rest_framework.permissions.AllowAny',
        'rest_framework.permissions.IsAuthenticated',
    )
}

CORS_ALLOW_CREDENTIALS = True
CORS_ORIGIN_ALLOW_ALL = False
CORS_ORIGIN_WHITELIST = (
    'localhost:8080',
)

APPEND_SLASH=False
```

### urls.py

```python
from rest_framework.authtoken import views

path('api-token-auth', views.obtain_auth_token),
```

### api.py

```python
from .serializers import AssetSerializer

from rest_framework import permissions
from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from .models import AssetLoginUser

class StandardResultsSetPagination(PageNumberPagination):
        page_size = 2
        page_size_query_param = 'page_size'
        max_page_size = 1000

class AssetList(generics.ListCreateAPIView):

    queryset = AssetLoginUser.objects.all()
    serializer_class = AssetSerializer
    permission_classes = (permissions.IsAuthenticated,)
    pagination_class = StandardResultsSetPagination

class AssetDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = AssetLoginUser.objects.all()
    serializer_class = AssetSerializer
    permission_classes = (permissions.IsAuthenticated,)
    pagination_class = StandardResultsSetPagination
```

Note: the `AssetLoginUser` in api.py comes from the asset app in the previous post; don't forget
`from .models import AssetLoginUser`.

## References

- [Django REST framework token authentication](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2128052)
