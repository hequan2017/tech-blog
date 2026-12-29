---
title: "Limits of a Go Header Check in Front of kubectl proxy"
date: "2019-09-05 10:35:07"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2435698"
lang: "en"
---
> **About this post**
>
> `kubectl proxy` itself does not support token-based authentication of requests. The author's approach: first start the proxy locally on port 8089, then use Go's goproxy library to wrap another proxy layer on port 8000. In the BeforeRequest hook, it checks whether the request header `token` equals `1234`; if not, the request is aborted; once it passes, the request is forwarded to kubectl proxy. The post covers, in order: starting the proxy, the complete Go sample code, the two places that need to be adapted per environment, and how to make requests (with the header `token: 1234`).

> **Technical notes**
>
> The proxy uses the cluster identity configured by its operator. A string comparison cannot authenticate individual Kubernetes users. Both example listeners now bind locally for isolated experiments only. Use separate identities and least privilege for multiple users.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Local request"]
    B["Go header check"]
    C["Request denied"]
    D["Local proxy 8089"]
    E["API server"]
    A --> B
    B --> C
    B --> D
    D --> E
```

## Practical notes

Keep both the Go wrapper and `kubectl proxy` on loopback to avoid sharing control-plane access. With a credential-free local mock upstream, verify that requests with missing or incorrect headers never reach the upstream log. A fixed string cannot identify individual callers for auditing.

## 1. Start the proxy

```shell
kubectl proxy --port=8089 --address=127.0.0.1
```

## 2. Go code for the wrapper proxy

First initialize the Go module and create main.go:

```shell
mkdir go-proxy
cd go-proxy
go mod init go-proxy

vim main.go
```

The full content of main.go is as follows; the core validation logic lives in BeforeRequest:

```go
package main

import (
   "bytes"
   "fmt"
   "github.com/ouqiang/goproxy"
   "io/ioutil"
   "log"
   "net"
   "net/http"
   "net/url"
   "strings"
   "time"
)

type EventHandler struct{}

func (e *EventHandler) Connect(ctx *goproxy.Context, rw http.ResponseWriter) {

}

func (e *EventHandler) Auth(ctx *goproxy.Context, rw http.ResponseWriter) {

}

func (e *EventHandler) BeforeRequest(ctx *goproxy.Context) {

   if clientIP, _, err := net.SplitHostPort(ctx.Req.RemoteAddr); err == nil {
      if prior, ok := ctx.Req.Header["X-Forwarded-For"]; ok {
         clientIP = strings.Join(prior, ", ") + ", " + clientIP
      }
      ctx.Req.Header.Set("X-Forwarded-For", clientIP)
   }
   // Read the body
   body, err := ioutil.ReadAll(ctx.Req.Body)
   if err != nil {
      // error handling
      return
   }
   if ctx.Req.Header.Get("token") != "1234" {
      fmt.Println("没有权限，禁止登录")
      ctx.Abort()
      return
   }
   // Request.Body can only be read once; it must be put back after reading
   // Same for Response.Body
   ctx.Req.Body = ioutil.NopCloser(bytes.NewReader(body))
}

func (e *EventHandler) BeforeResponse(ctx *goproxy.Context, resp *http.Response, err error) {
   if err != nil {
      return
   }
   // modify the response
}

// Set the parent proxy
func (e *EventHandler) ParentProxy(req *http.Request) (*url.URL, error) {
   return url.Parse("http://127.0.0.1:8089")
}

func (e *EventHandler) Finish(ctx *goproxy.Context) {
   log.Printf("请求结束 URL:%s\n", ctx.Req.URL)
}

// Log errors
func (e *EventHandler) ErrorLog(err error) {
   log.Println(err)
}

func main() {
   proxy := goproxy.New(goproxy.WithDelegate(&EventHandler{}))
   server := &http.Server{
      Addr:         "127.0.0.1:8000",
      Handler:      proxy,
      ReadTimeout:  1 * time.Minute,
      WriteTimeout: 1 * time.Minute,
   }
   err := server.ListenAndServe()
   if err != nil {
      panic(err)
   }
}
```

Start the wrapper proxy (listens on 127.0.0.1:8000 by default):

```shell
go run main.go  # start the wrapper proxy, listens on 127.0.0.1:8000 by default
```

## 3. The two places to modify

There are two main places to modify:

In the complete example, locate the `ctx.Req.Header.Get("token")` check and the local upstream address passed to `url.Parse`. They belong to separate code paths. Do not use the fixed example token for real authentication.

## 4. Making requests

When making a request, add `token: 1234` to the request headers.

## References

- [kubectl proxy addresses and filters](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_proxy/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2435698)
