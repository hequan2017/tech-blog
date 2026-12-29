---
title: "用 Gin、WebSocket 和 SSH 构建浏览器终端"
date: "2019-07-31 22:00:42"
category: "go"
source: "https://blog.51cto.com/hequan/2425428"
---
> **内容介绍**
>
> 介绍从 felix 项目提取的 go-webssh 模块，使用 Gin 和 WebSocket 将浏览器会话连接到受控的 SSH 目标。

> **技术备注**
>
> 示例将连接函数改为显式接收受管账号、受信主机文件和认证方式。接入旧项目时同步调整调用方，并由后端映射目标主机。连接由调用方关闭。

---

## 架构与流程

```mermaid
flowchart LR
    A["浏览器"]
    B["Gin 认证"]
    C["目标授权"]
    D["WebSocket 会话"]
    E["SSH 客户端"]
    F["Linux 主机"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## 实践要点

分别验证未登录、无目标权限和浏览器主动断开三种情况。前两种应在建立 SSH 连接前被拒绝，最后一种应释放后端会话。浏览器只能选择已获授权的目标标识，无需接收服务器凭据。

## 1. 项目地址

go-webssh:https://github.com/hequan2017/go-webssh (go 语言版 webssh)。

## 2. 来源与安装

本项目代码来自 https://github.com/dejavuzhou/felix ,只是把里面的 webssh 拿出来,修改了一下,做成 webssh,特此说明。有需要可以查看此项目。

替换 `core/ssh.go` 中的示例连接逻辑时，沿用项目包名，服务器的公钥应通过可信渠道预先核对。

```go
package webssh

import (
	"golang.org/x/crypto/ssh"
	"golang.org/x/crypto/ssh/knownhosts"
	"time"
)

func NewSshClient(user, hostsFile string, auth ssh.AuthMethod) (*ssh.Client, error) {
	check, err := knownhosts.New(hostsFile)
	if err != nil {
		return nil, err
	}
	config := &ssh.ClientConfig{
		Timeout:         5 * time.Second,
		User:            user,
		HostKeyCallback: check,
		Auth:            []ssh.AuthMethod{auth},
	}
	return ssh.Dial("tcp", "test.example.com:22", config)
}
```

然后运行:

```shell
go install
go run main.go
```

## 3. 前端

我测试的时候用的是 vue,你可以放进你们项目里面。在 web/vue/index.vue 里面,记得修改 32 行的后端地址。

也可以自己弄个普通 index.html,放一个 websocket 连接即可。

web/html 是普通版本 index.html,未测试,仅供参考!

## 参考资料

- [Go SSH 客户端配置](https://pkg.go.dev/golang.org/x/crypto/ssh#ClientConfig)
- [51CTO 原文](https://blog.51cto.com/hequan/2425428)
