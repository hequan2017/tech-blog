---
title: "Vue 与 xterm.js 4 接入 Go WebSSH 的终端显示与会话管理"
date: "2021-08-31 17:27:27"
category: "go"
source: "https://blog.51cto.com/hequan/3712190"
---
> **内容介绍**
>
> 这份 Vue 2 与 xterm.js 4 的 WebSSH 笔记展示终端挂载与输出显示。原项目由 Go/Gin 提供 WebSocket 路由，以下用本地模拟输出隔离前端验证。

> **技术备注**
>
> 原片段的容器 ID 不一致，且存在未完成的赋值。示例改用组件引用挂载，销毁时释放终端。接入真实服务前需验证会话权限、连接来源和加密传输。

---

## 架构与流程

```mermaid
flowchart LR
    A["已授权会话"]
    B["WebSocket 输出流"]
    C["终端显示"]
    D["容器尺寸"]
    E["终端自适应"]
    F["组件销毁"]
    G["资源释放"]
    A --> B
    B --> C
    D --> E
    E --> C
    C --> F
    F --> G
```

## 实践要点

用模拟输出流向两个测试窗口分别发送不同文本。调整窗口大小后检查换行与滚动位置，再关闭其中一个组件，确认它的监听器和终端已释放，另一窗口仍能显示自己的数据。

## 效果图

![浏览器中的 WebSSH 终端界面](assets/3712190/01_1630401994207568.png)

## 前端

```vue
<template>
  <div ref="terminal" style="height: 320px"></div>
</template>

<script>
import 'xterm/css/xterm.css'
import { Terminal } from 'xterm'
import { FitAddon } from 'xterm-addon-fit'

export default {
  mounted() {
    const terminal = new Terminal({ disableStdin: true, convertEol: true })
    const fit = new FitAddon()
    terminal.loadAddon(fit)
    terminal.open(this.$refs.terminal)
    fit.fit()
    terminal.writeln('Local display test')
    this.terminal = terminal
  },
  beforeDestroy() {
    this.terminal.dispose()
  }
}
</script>
```

## 连接与显示的边界

在原项目里，Gin 路由负责连接，终端组件负责渲染。集成时先用模拟消息验证输出格式，再检查断开连接后能否释放关联资源。

[go-webssh](https://github.com/hequan2017/go-webssh)

## 参考资料

- [xterm.js 集成安全指南](https://xtermjs.org/docs/guides/security/)
- [51CTO 原文](https://blog.51cto.com/hequan/3712190)
