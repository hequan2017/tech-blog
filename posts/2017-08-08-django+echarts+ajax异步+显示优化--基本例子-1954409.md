---
title: "用 Django、Ajax 和 ECharts 实现图表定时刷新"
date: "2017-08-08 11:15:24"
category: "python"
source: "https://blog.51cto.com/hequan/1954409"
---
> **内容介绍**
>
> Django 首次渲染时一并提供机柜数据，ECharts 据此绘制柱状图。后续每次 Ajax 请求结束两秒后再安排下一次刷新，避免慢请求覆盖新结果。

> **技术备注**
>
> 模板使用 Django 的 `json_script` 传递初始数据，需要支持这一过滤器的版本。示例假设页面已加载 jQuery，接口返回的 `name` 和 `jq` 数组按相同顺序排列。

---

## 架构与流程

```mermaid
flowchart LR
    A["首次渲染"]
    B["定时请求"]
    C["数据接口"]
    D["标签与数值"]
    E["ECharts 图表"]
    A --> E
    B --> C
    C --> D
    D --> E
```

## 实践要点

让首次渲染返回主机甲、乙，下一轮轮询改为乙、甲。检查横轴标签与数值是否同步换序，再模拟一个超过两秒的请求，确认较旧的响应不会覆盖新数据。

## 1. 前端模板(ECharts + AJAX 轮询)

定义要显示的地方并加载 js:

```html
<div id="echarts-line" style="height: 360px"></div>
{{ initial_data|json_script:"initial-chart" }}
<script src="/static/js/echarts.min.js"></script>
<script>
$(function () {
    const chart = echarts.init(document.getElementById('echarts-line'));

    function draw(data) {
        chart.setOption({
            title: { text: '机柜总数' },
            tooltip: {},
            xAxis: { type: 'category', data: data.name },
            yAxis: { type: 'value' },
            series: [{ type: 'bar', data: data.jq }]
        });
    }

    function refresh() {
        $.ajax({
            url: '/jigui/showapi',
            dataType: 'json',
            timeout: 10000,
            success: draw,
            complete: function () { setTimeout(refresh, 2000); }
        });
    }

    draw(JSON.parse(document.getElementById('initial-chart').textContent));
    setTimeout(refresh, 2000);
    window.addEventListener('resize', function () { chart.resize(); });
});
</script>
```

## 2. 后端视图(show 首次渲染 / showapi 接口)

```python
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from . import models


def rack_data():
    rows = list(models.JiguiInfo.objects.filter(id__gt=0).order_by('id'))
    return {'name': [row.name for row in rows], 'jq': [row.jq for row in rows]}


@login_required(login_url="/login.html")
def show(request):
    return render(request, 'jigui/show.html', {'initial_data': rack_data()})


@login_required(login_url="/login.html")
def showapi(request):
    return JsonResponse(rack_data())
```

## 参考资料

- [Apache ECharts 动态数据更新](https://echarts.apache.org/handbook/en/how-to/data/dynamic-data/)
- [51CTO 原文](https://blog.51cto.com/hequan/1954409)
