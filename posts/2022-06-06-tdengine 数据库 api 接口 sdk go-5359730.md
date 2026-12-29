---
title: "Go 通过 database/sql 查询 TDengine 时序数据"
date: "2022-06-06 11:48:10"
category: "go"
source: "https://blog.51cto.com/hequan/5359730"
---
> **内容介绍**
>
> 通过 Go 的 `database/sql` 和早期社区驱动查询 TDengine 的 `teledb.d1001`，读取时间戳与三个测量值。

> **技术备注**
>
> 示例连接串为占位值，实际连接应使用只读账号并妥善保管凭据。驱动名称与连接串语法需要配套，迁移时请核对官方驱动文档。

---

## 架构与流程

```mermaid
flowchart LR
    A["Go 应用"]
    B["SQL 连接池"]
    C["TDengine 驱动"]
    D["REST 接口"]
    E["结果集"]
    F["逐行读取"]
    G["迭代错误检查"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## 实践要点

先用空结果集和一条已知数据分别验证查询。空表应正常结束，类型不匹配应在 Scan 阶段报告错误，迭代中断则通过 `rows.Err()` 检查，避免把不完整的数据当成完整结果。

## 1. 连接与查询示例

查询使用完整表名 `teledb.d1001`，避免依赖连接池中某条连接的默认数据库。

```go
package main

import (
    "database/sql"
    "fmt"
    _ "github.com/wenj91/taos-driver"
    "time"
)

func main() {
    var taosUri = "reader:REDACTED@http(192.168.X.X:6041)/teledb"
    taos, err := sql.Open("taosSql", taosUri)
    if err != nil {
        fmt.Println(err)
        return
    }
    defer taos.Close()
    rows, err := taos.Query("select * from teledb.d1001;")
    if err != nil {
        fmt.Println("failed to select from table, err:", err)
        return
    }
    defer rows.Close()
    for rows.Next() {
        var r struct {
            ts time.Time
            a  float64
            b  int
            c  float64
        }
        err := rows.Scan(&r.ts, &r.a, &r.b, &r.c)
        if err != nil {
            fmt.Println("scan error:\n", err)
            return
        }
        fmt.Println(r.ts, r.a, r.b, r.c)
    }
    if err := rows.Err(); err != nil {
        fmt.Println(err)
    }
}
```

## 参考资料

- [Go 数据库连接池与结果集](https://pkg.go.dev/database/sql)
- [TDengine 官方 Go 驱动](https://github.com/taosdata/driver-go)
- [51CTO 原文](https://blog.51cto.com/hequan/5359730)
