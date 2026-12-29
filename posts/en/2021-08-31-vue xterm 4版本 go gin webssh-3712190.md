---
title: "Terminal Display and Session Management for Vue, xterm.js 4 and Go WebSSH"
date: "2021-08-31 17:27:27"
category: "go"
source: "https://blog.51cto.com/hequan/3712190"
lang: "en"
---
> **About this post**
>
> This Vue 2 and xterm.js 4 WebSSH note focuses on mounting the terminal and displaying output. The original project uses a Go/Gin WebSocket route. The example isolates the frontend with simulated output.

> **Technical notes**
>
> The original excerpt had mismatched element IDs and an incomplete assignment. The example uses a component ref and disposes of the terminal at teardown. Verify session permissions, origin checks and encrypted transport before any live integration.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Authorized session"]
    B["WebSocket output"]
    C["Terminal display"]
    D["Container size"]
    E["Terminal fit"]
    F["Component teardown"]
    G["Resource cleanup"]
    A --> B
    B --> C
    D --> E
    E --> C
    C --> F
    F --> G
```

## Practical notes

Feed different simulated output to two test windows. Check wrapping and scroll position after resizing. Close one component and verify that its listeners and terminal are released while the other window still displays its own stream.

## Screenshot

![WebSSH terminal in the browser](../assets/3712190/01_1630401994207568.png)

## Frontend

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

## Transport and display

The Gin route owns the connection in the original project, while the terminal renders the output. Verify formatting with simulated messages and confirm that disconnects release the associated resources.

[go-webssh](https://github.com/hequan2017/go-webssh)

## References

- [xterm.js integration security guide](https://xtermjs.org/docs/guides/security/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/3712190)
