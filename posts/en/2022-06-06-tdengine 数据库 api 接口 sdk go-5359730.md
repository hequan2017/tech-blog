---
title: "Querying TDengine Time-Series Data with Go database/sql"
date: "2022-06-06 11:48:10"
category: "go"
source: "https://blog.51cto.com/hequan/5359730"
lang: "en"
---
> **About this post**
>
> Query TDengine's `teledb.d1001` through Go's `database/sql` and a legacy community driver, scanning a timestamp and three measurements.

> **Technical notes**
>
> The connection string is a placeholder. Use a read-only account and protect its credentials. Driver names and connection strings must match, so consult the official connector documentation when migrating.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Go application"]
    B["SQL connection pool"]
    C["TDengine driver"]
    D["REST interface"]
    E["Result set"]
    F["Scan rows"]
    G["Check iteration errors"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## Practical notes

Test an empty result set and a single known row. An empty table should complete normally. Distinguish type errors from Scan and iteration failures from `rows.Err()` so partial results cannot pass as complete.

## 1. Connection and Query Example

Use the qualified name `teledb.d1001` so the query is independent of the default database on any one pooled connection.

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

## References

- [Go database connection pools and rows](https://pkg.go.dev/database/sql)
- [Official TDengine Go driver](https://github.com/taosdata/driver-go)
- [Original post on 51CTO](https://blog.51cto.com/hequan/5359730)
