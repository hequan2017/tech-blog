---
title: "GoCelery 与 Redis：注册、投递和验证加法任务"
date: "2021-10-15 10:58:13"
category: "go"
source: "https://blog.51cto.com/hequan/4221137"
---
> **内容介绍**
>
> 演示 Go 版 Celery 客户端/服务端（`gocelery`）的基本用法：服务端通过 Redis 作为 Broker 与 Backend 注册 `worker.add` 任务并启动 Worker；客户端同样连接 Redis，向队列投递固定参数的任务。Python Celery 也可以作为客户端调用 Go 的 Worker，实现跨语言任务队列。

> **技术备注**
>
> 示例使用本地测试 Redis 和一个 worker。客户端和 worker 应约定相同的任务名、参数类型及序列化格式。原作者曾在 Windows 环境遇到问题，复现时请记录系统与依赖版本。

---

## 架构与流程

```mermaid
flowchart LR
    A["Go 客户端"]
    B["Redis 消息队列"]
    C["GoCelery Worker"]
    D["加法任务"]
    E["结果存储"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

先用固定参数 2 和 3 投递一次 `worker.add`，预期只出现一条结果为 5 的任务。客户端成功入队后再核对 worker 日志与结果后端，区分投递成功和执行成功。

## celery

> python也可以调用 go的server，具体方法 可以看github

## server

```go
package main

import (
	"fmt"
	"time"

	"github.com/gocelery/gocelery"
	"github.com/gomodule/redigo/redis"
)

func main() {
	// create redis connection pool
	redisPool := &redis.Pool{
		Dial: func() (redis.Conn, error) {
			c, err := redis.DialURL("redis://127.0.0.1:6379/0")
			if err != nil {
				return nil, err
			}
			return c, err
		},
	}

	// initialize celery client
	cli, err := gocelery.NewCeleryClient(
		gocelery.NewRedisBroker(redisPool),
		&gocelery.RedisCeleryBackend{Pool: redisPool},
		1, // number of workers
	)
	if err != nil {
		panic(err)
	}

	// task
	add := func(a, b int) int {
		fmt.Println(a + b)
		return a + b
	}

	// register task
	cli.Register("worker.add", add)

	// start workers (non-blocking call)
	cli.StartWorker()

	// wait for client request
	time.Sleep(time.Minute)

	// stop workers gracefully (blocking call)
	cli.StopWorker()

}
```

## client

```go
package main

import (
	"github.com/gocelery/gocelery"
	"github.com/gomodule/redigo/redis"
)

func main() {
	redisPool1 := &redis.Pool{
		Dial: func() (redis.Conn, error) {
			c, err := redis.DialURL("redis://127.0.0.1:6379/0")
			if err != nil {
				return nil, err
			}
			return c, err
		},
	}

	// initialize celery client
	cli, err := gocelery.NewCeleryClient(
		gocelery.NewRedisBroker(redisPool1),
		&gocelery.RedisCeleryBackend{Pool: redisPool1},
		1,
	)
	if err != nil {
		panic(err)
	}

	// prepare arguments
	taskName := "worker.add"
	argA := 2
	argB := 3

	// run task
	_, err = cli.Delay(taskName, argA, argB)
	if err != nil {
		panic(err)
	}

}
```

## 参考资料

- [GoCelery 任务与 Redis 示例](https://github.com/gocelery/gocelery)
- [51CTO 原文](https://blog.51cto.com/hequan/4221137)
