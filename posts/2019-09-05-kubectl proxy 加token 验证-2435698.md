---
title: "在 kubectl proxy 前用 Go 校验请求头的局限"
date: "2019-09-05 10:35:07"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2435698"
---
> **内容介绍**
>
> `kubectl proxy` 本身不支持对请求做 token 鉴权，作者的做法是：先在本机 8089 端口开启 proxy，再用 Go 的 goproxy 库在 8000 端口封装一层代理，在 BeforeRequest 钩子中校验请求头 `token` 是否为 `1234`，不通过则中止请求，通过后转发给 kubectl proxy。全文依次为：开启代理、完整的 Go 示例代码、需要按环境修改的两处位置、以及请求方式（请求头带 `token: 1234`）。

> **技术备注**
>
> `kubectl proxy` 会使用其启动者配置的集群身份，不能把示例里的字符串匹配当成 Kubernetes 用户认证。以下历史示例已改为只监听本机，仅限无敏感数据的隔离实验。多用户访问应采用独立身份和最小权限授权。

---

## 架构与流程

```mermaid
flowchart LR
    A["本机请求"]
    B["Go 请求头检查"]
    C["拒绝请求"]
    D["本地代理 8089"]
    E["API 服务"]
    A --> B
    B --> C
    B --> D
    D --> E
```

## 实践要点

把外层 Go 服务与内层 `kubectl proxy` 都限制在本机，避免共享控制面访问权限。用无凭据的本地模拟上游核对缺少请求头和请求头错误时的处理，确保被拒请求不会进入上游日志。固定字符串无法区分不同调用者，也无法提供逐用户审计。

## 1. 开启代理

```shell
kubectl proxy --port=8089 --address=127.0.0.1
```

## 2. 封装代理的 Go 代码

先初始化 Go 模块并创建 main.go：

```shell
mkdir go-proxy
cd go-proxy
go mod init go-proxy

vim main.go
```

main.go 完整内容如下，核心校验逻辑在 BeforeRequest 中：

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
   // 读取Body
   body, err := ioutil.ReadAll(ctx.Req.Body)
   if err != nil {
      // 错误处理
      return
   }
   if ctx.Req.Header.Get("token") != "1234" {
      fmt.Println("没有权限，禁止登录")
      ctx.Abort()
      return
   }
   // Request.Body只能读取一次, 读取后必须再放回去
   // Response.Body同理
   ctx.Req.Body = ioutil.NopCloser(bytes.NewReader(body))
}

func (e *EventHandler) BeforeResponse(ctx *goproxy.Context, resp *http.Response, err error) {
   if err != nil {
      return
   }
   // 修改response
}

// 设置上级代理
func (e *EventHandler) ParentProxy(req *http.Request) (*url.URL, error) {
   return url.Parse("http://127.0.0.1:8089")
}

func (e *EventHandler) Finish(ctx *goproxy.Context) {
   log.Printf("请求结束 URL:%s\n", ctx.Req.URL)
}

// 记录错误日志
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

启动封装代理（默认监听 127.0.0.1:8000）：

```shell
go run main.go  # 启动封装代理，默认监听 127.0.0.1:8000
```

## 3. 需要修改的两处

主要修改的地方有 2 个：

```go
if ctx.Req.Header.Get("token") != "1234" {  // 这里是输入你的 token 密码

	return url.Parse("http://127.0.0.1:8089")  // 这里是你本地的 proxy 接口
```

## 4. 请求

发起请求时，在请求头添加 `token: 1234`。

## 参考资料

- [kubectl proxy 监听与过滤选项](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_proxy/)
- [51CTO 原文](https://blog.51cto.com/hequan/2435698)
