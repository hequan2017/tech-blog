---
title: "Preserving Decimal Precision in ClickHouse Equality Queries from Go"
date: "2021-12-23 16:44:11"
category: "go"
source: "https://blog.51cto.com/hequan/4837471"
lang: "en"
---
> **About this post**
>
> A Go equality query against a ClickHouse `Decimal(8, 2)` column missed an expected row. Check the column type, bound parameter type and scale before choosing the comparison.

> **Technical notes**
>
> Conversion to floating point can lose exact decimal values. The original `toFloat64(test)` experiment is unreliable for exact matches. The cast syntax below targets ClickHouse.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Decimal text"]
    B["Scale check"]
    C["Decimal parameter"]
    D["Fixed-point column"]
    E["Equality test"]
    F["Matching rows"]
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
```

## Practical notes

Use `1.14`, `1.15` and `1.16` in a `Decimal(8, 2)` column and supply the query value as decimal text `"1.15"`. Only the middle row should match. Reject or round `"1.159"` according to the business rule before querying.

## 1. Keep the decimal column and cast the parameter

```go
value := "1.15"
db.Where("test = CAST(? AS Decimal(8, 2))", value)
```

The placeholder follows the original query builder. Preserve the input as decimal text, validate its range and scale, and bind it as a parameter. Avoid passing it through `float64` or concatenating it into SQL.

## 2. When the source column is floating point

Compare within a tolerance defined by the application and test its boundaries. When cent-level accuracy is required, store values at a consistent decimal scale or as integer cents.

## References

- [ClickHouse fixed-point types and precision](https://clickhouse.com/docs/reference/data-types/decimal)
- [ClickHouse numeric type conversions](https://clickhouse.com/docs/sql-reference/functions/type-conversion-functions)
- [Original post on 51CTO](https://blog.51cto.com/hequan/4837471)
