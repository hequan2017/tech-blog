---
title: "Refreshing ECharts Data with Django and Ajax"
date: "2017-08-08 11:15:24"
category: "python"
source: "https://blog.51cto.com/hequan/1954409"
lang: "en"
---
> **About this post**
>
> Django includes rack data in the initial page so ECharts can draw a bar chart immediately. Each Ajax request schedules the next refresh two seconds after completion, preventing overlapping requests.

> **Technical notes**
>
> The template requires a Django version that supports the `json_script` filter for initial data. Load jQuery before this example and keep the `name` and `jq` arrays in the same order.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Initial render"]
    B["Polling request"]
    C["Data API"]
    D["Labels and values"]
    E["ECharts chart"]
    A --> E
    B --> C
    C --> D
    D --> E
```

## Practical notes

Render hosts A and B first, then reverse their order in the next response. Verify that axis labels and values move together. Delay a request beyond two seconds to confirm stale data cannot overwrite a newer chart.

## 1. Front-end template (ECharts + AJAX polling)

Define where the chart is displayed and load the JS:

```html
<div id="echarts-line" style="height: 360px"></div>
{{ initial_data|json_script:"initial-chart" }}
<script src="/static/js/echarts.min.js"></script>
<script>
$(function () {
    const chart = echarts.init(document.getElementById('echarts-line'));

    function draw(data) {
        chart.setOption({
            title: { text: 'Rack count' },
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

## 2. Back-end views (show for the first render / showapi endpoint)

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

## References

- [Dynamic data in Apache ECharts](https://echarts.apache.org/handbook/en/how-to/data/dynamic-data/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/1954409)
