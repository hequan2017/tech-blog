---
title: "A Browser Terminal with Gin, WebSocket and SSH"
date: "2019-07-31 22:00:42"
category: "go"
source: "https://blog.51cto.com/hequan/2425428"
lang: "en"
---
> **About this post**
>
> The go-webssh module extracted from felix connects a browser session to an approved SSH target using Gin and WebSocket.

> **Technical notes**
>
> The connection helper now accepts a managed user, a trusted hosts file and an authentication method. Update the caller accordingly, map authorized targets on the backend and close the returned client when the session ends.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Browser"]
    B["Gin authentication"]
    C["Host authorization"]
    D["WebSocket session"]
    E["SSH client"]
    F["Linux host"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Practical notes

Test an unauthenticated visitor, a user without target access and a browser disconnect. Reject the first two before dialing SSH and release the backend session on disconnect. Expose approved target identifiers to the browser without disclosing server credentials.

## 1. Project address

go-webssh: https://github.com/hequan2017/go-webssh (the Go version of webssh).

## 2. Origin and installation

The code of this project comes from https://github.com/dejavuzhou/felix; I only took the webssh part out of it, modified it a bit, and turned it into a webssh — noted here for attribution. Feel free to check out that project if needed.

When adapting the connection helper to `core/ssh.go`, retain the project package name and verify the server key through a trusted channel in advance.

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

Then run:

```shell
go install
go run main.go
```

## 3. Frontend

I used vue for my tests; you can put it into your own project. It is in web/vue/index.vue — remember to change the backend address on line 32.

You can also make a plain index.html yourself and just put in a websocket connection.

web/html is the plain index.html version; it is untested and for reference only!

## References

- [Go SSH client configuration](https://pkg.go.dev/golang.org/x/crypto/ssh#ClientConfig)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2425428)
