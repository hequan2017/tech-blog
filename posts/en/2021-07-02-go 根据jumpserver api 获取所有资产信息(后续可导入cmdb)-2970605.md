---
title: "Processing JumpServer Asset Responses in Go for CMDB Imports"
date: "2021-07-02 15:23:54"
category: "go"
source: "https://blog.51cto.com/hequan/2970605"
lang: "en"
---
> **About this post**
>
> The original project retrieved authorized assets from the JumpServer API for a CMDB import. Two local fixtures demonstrate page processing, ID validation and deduplication.

> **Technical notes**
>
> The example runs offline with synthetic `id` and `hostname` fields. Adapt the pagination envelope to the installed version, verify page completeness and keep tokens and full asset responses out of logs.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Authorized response"]
    B["Page parsing"]
    C["Field checks"]
    D["Deduplicate by ID"]
    E["CMDB import preview"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Use two sanitized pages with one repeated asset and two distinct IDs sharing a hostname. Deduplicate by stable ID and reconcile the resulting count. Report records without an ID separately.

## Validate two local asset pages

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

Expect `unique=3 missing=1`. The two `web` hosts have different IDs, and the duplicate `b` is counted once.

## References

- [JSON decoding in Go](https://pkg.go.dev/encoding/json)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2970605)
