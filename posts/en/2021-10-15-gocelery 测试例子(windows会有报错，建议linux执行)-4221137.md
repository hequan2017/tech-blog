---
title: "Registering and Testing GoCelery Tasks with Redis"
date: "2021-10-15 10:58:13"
category: "go"
source: "https://blog.51cto.com/hequan/4221137"
lang: "en"
---
> **About this post**
>
> Demonstrates the basic usage of the Go Celery client/server (`gocelery`): the server uses Redis as both Broker and Backend, registers the `worker.add` task, and starts the Worker; the client likewise connects to Redis and dispatches tasks with fixed arguments to the queue. Python Celery can also act as a client to invoke the Go Worker, enabling a cross-language task queue.

> **Technical notes**
>
> The sample uses a local test Redis instance and one worker. Match task names, argument types and serialization formats on both sides. The author observed a problem on Windows, so record the OS and dependency versions when reproducing it.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Go client"]
    B["Redis broker"]
    C["GoCelery worker"]
    D["Addition task"]
    E["Result backend"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Start with a single `worker.add` submission using 2 and 3 and expect one task with result 5. After enqueueing, check the worker log and result backend separately to distinguish delivery from execution.

## celery

> Python can also call the Go server; see GitHub for the details.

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

## References

- [GoCelery tasks and Redis examples](https://github.com/gocelery/gocelery)
- [Original post on 51CTO](https://blog.51cto.com/hequan/4221137)
