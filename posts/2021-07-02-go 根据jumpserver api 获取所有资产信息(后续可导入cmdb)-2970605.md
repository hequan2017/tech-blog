---
title: "Go 处理 JumpServer 资产响应与 CMDB 导入校验"
date: "2021-07-02 15:23:54"
category: "go"
source: "https://blog.51cto.com/hequan/2970605"
---
> **内容介绍**
>
> 原项目通过 JumpServer API 获取授权范围内的资产，准备导入 CMDB。这里用两页本地样本展示逐页读取、标识校验和去重。

> **技术备注**
>
> 示例不连接真实实例，`id` 和 `hostname` 来自脱敏的资产记录。接入时应对照实际版本的分页结构转换字段，检查分页是否完整，并避免在日志中打印令牌或整份资产响应。

---

## 架构与流程

```mermaid
flowchart LR
    A["已授权资产响应"]
    B["分页解析"]
    C["字段检查"]
    D["按实例 ID 去重"]
    E["CMDB 导入预览"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

用两页脱敏数据测试导入预览，让同一资产跨页出现两次，并保留两个同名但 ID 不同的资产。按唯一标识去重后再核对数量，缺少标识的记录应单独报告。

## 本地验证两页资产数据

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Asset struct {
	ID       string `json:"id"`
	Hostname string `json:"hostname"`
}

func main() {
	pages := []string{
		`[{"id":"a","hostname":"web"},{"id":"b","hostname":"db"}]`,
		`[{"id":"b","hostname":"db"},{"id":"c","hostname":"web"},{"hostname":"test"}]`,
	}
	byID := make(map[string]Asset)
	missing := 0
	for _, page := range pages {
		var assets []Asset
		if err := json.Unmarshal([]byte(page), &assets); err != nil {
			panic(err)
		}
		for _, asset := range assets {
			if asset.ID == "" {
				missing++
				continue
			}
			byID[asset.ID] = asset
		}
	}
	fmt.Printf("unique=%d missing=%d\n", len(byID), missing)
}
```

预期输出为 `unique=3 missing=1`。两个名为 `web` 的记录各有独立 ID，重复的 `b` 仅计一次。

## 参考资料

- [Go JSON 数据解析](https://pkg.go.dev/encoding/json)
- [51CTO 原文](https://blog.51cto.com/hequan/2970605)
