---
title: "iView Admin 1.3 与 Django 2.0（二）：登录与资产接口认证"
date: "2018-06-11 14:51:33"
category: "vue"
source: "https://blog.51cto.com/hequan/2128052"
---
> **内容介绍**
>
> iView Admin 1.3 前端通过 Django REST framework 登录接口取得令牌，由 Axios 拦截器附加到资产请求。后端校验身份并返回分页数据。

> **技术备注**
>
> 示例保留早期项目的存储方式和配置名，省略了遗失的登录表单模板。生产系统应避免多处持久化相同令牌，保留会话请求的 CSRF 防护，分页参数区分页码与每页条数。

---

## 架构与流程

```mermaid
flowchart LR
    A["登录表单"]
    B["DRF 令牌"]
    C["请求拦截器"]
    D["认证检查"]
    E["资产列表"]
    F["拒绝访问"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

## 实践要点

登录后先请求一次资产列表，退出后在同一浏览器再次请求。检查 Cookie、本地存储和请求头中的身份信息是否同步清理，资产接口也应拒绝没有有效凭据的访问。

## 1. 前端 iview-admin

### main.js：axios 请求拦截器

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

### logo.vue：登录提交

```html
<template>
    <Alert v-show="isshow" type="error" show-icon closable>
        提交错误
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
                    { required: true, message: '账号不能为空', trigger: 'blur' }
                ],
                password: [
                    { required: true, message: '密码不能为空', trigger: 'blur' }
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

## 2. 后端 Django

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

注意：api.py 里的 `AssetLoginUser` 来自上一篇的 asset 应用，别忘了
`from .models import AssetLoginUser`。

## 参考资料

- [Django REST framework 令牌认证](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [51CTO 原文](https://blog.51cto.com/hequan/2128052)
