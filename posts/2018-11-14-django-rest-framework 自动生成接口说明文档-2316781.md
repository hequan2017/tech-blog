---
title: "用 Django REST Framework 生成接口文档"
date: "2018-11-14 14:45:01"
category: "backend"
source: "https://blog.51cto.com/hequan/2316781"
---
> **内容介绍**
>
> 本文演示了如何用 Django REST framework 自带的 include_docs_urls 自动生成 API 接口说明文档：在 urls.py 挂载 docs/ 路由后，结合 serializers 字段的 help_text 与视图 docstring，DRF 会渲染出包含参数说明和可在线调试的文档页面。文中以一个简单的 Asset 资产模型为例给出了 models、serializers、views 的配套写法。

> **技术备注**
>
> `include_docs_urls` 依赖早期的 CoreAPI 文档机制，保留在这里供旧项目维护时对照。新项目可以通过 drf-spectacular 生成 OpenAPI 3 描述，再用 Swagger UI 或 ReDoc 展示。

---

## 架构与流程

```mermaid
flowchart LR
    A["资产模型"]
    B["序列化字段"]
    C["视图说明"]
    D["文档路由"]
    E["接口说明页"]
    A --> B
    B --> D
    C --> D
    D --> E
```

## 实践要点

从生成的文档里找到 `Asset` 的创建操作，逐项对照必填字段、`hostname` 的帮助文字与管理员权限要求。在测试环境提交一个缺少主机名的请求，核对实际错误字段和文档描述。

## 自动生成接口说明文档

### 安装

```shell
pip install djangorestframework
```

### urls.py

```python
from django.urls import path
from rest_framework.documentation import include_docs_urls

urlpatterns = [
    path('docs/', include_docs_urls(title='文档')),
]
```

### models.py

```python
from django.db import models

# Create your models here.

class Asset(models.Model):

    hostname = models.CharField(max_length=64, verbose_name='主机名', unique=True)
    ip = models.CharField(max_length=30, verbose_name='ip', blank=True, null=True, )

    class Meta:
        db_table = "asset"
        verbose_name = "asset"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.hostname
```

### serializers.py

```python
from rest_framework import serializers
from .models import Asset

class AssetSerializer(serializers.ModelSerializer):
    hostname = serializers.CharField(help_text='主机')

    class Meta:
        model = Asset
        fields = '__all__'
```

### views.py

```python
import json
from django.shortcuts import HttpResponse
from rest_framework import permissions
from rest_framework import generics
from rest_framework.views import APIView
from .serializers import AssetSerializer
from .models import Asset

class AssetInfo(generics.ListCreateAPIView):
    """
    资产
    """
    queryset = Asset.objects.get_queryset().order_by('id')
    serializer_class = AssetSerializer
    permission_classes = (permissions.IsAdminUser,)
```

### docs

![drf 自动生成的 API 接口文档页面,含参数说明](assets/2316781/01_3391fe36a610f5961dab6ac9359e1121.jpg)

## 参考资料

- [DRF 接口文档方案](https://www.django-rest-framework.org/topics/documenting-your-api/)
- [51CTO 原文](https://blog.51cto.com/hequan/2316781)
