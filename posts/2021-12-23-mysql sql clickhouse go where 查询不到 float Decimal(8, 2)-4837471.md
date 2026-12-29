---
title: "Go 查询 ClickHouse 时如何避免 Decimal 等值比较丢失精度"
date: "2021-12-23 16:44:11"
category: "go"
source: "https://blog.51cto.com/hequan/4837471"
---
> **内容介绍**
>
> 用 Go 查询 ClickHouse 时，`Decimal(8, 2)` 列的等值条件没有返回预期记录。先核对列类型、参数类型和小数位数，再选择比较方式。

> **技术备注**
>
> 定点值转为浮点数后可能无法精确表示。原先的 `toFloat64(test)` 仅能解释当时的排查思路，不能作为精确匹配的通用修复。本文的类型转换语法适用于 ClickHouse。

---

## 架构与流程

```mermaid
flowchart LR
    A["十进制文本"]
    B["参数精度校验"]
    C["Decimal 参数"]
    D["原始定点列"]
    E["等值比较"]
    F["匹配结果"]
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
```

## 实践要点

给 `Decimal(8, 2)` 列准备 `1.14`、`1.15`、`1.16` 三个样本，将查询值以十进制文本 `"1.15"` 传入。只应匹配中间一行。若输入为 `"1.159"`，先按业务规则拒绝或舍入，再构造查询。

## 1. 保留定点列，转换参数

```go
value := "1.15"
db.Where("test = CAST(? AS Decimal(8, 2))", value)
```

示例沿用原查询构造器的占位符。`value` 应从输入阶段就保留十进制文本，校验范围和小数位数后再绑定。不要先把输入转为 `float64` 再拼接 SQL。

## 2. 原始列为浮点数时

按业务允许的误差范围比较，并测试边界点。若数据本来就要求精确到分，写入时使用统一精度的定点类型或以分为单位的整数。

## 参考资料

- [ClickHouse 定点数类型与精度](https://clickhouse.com/docs/reference/data-types/decimal)
- [ClickHouse 数值类型转换](https://clickhouse.com/docs/sql-reference/functions/type-conversion-functions)
- [51CTO 原文](https://blog.51cto.com/hequan/4837471)
