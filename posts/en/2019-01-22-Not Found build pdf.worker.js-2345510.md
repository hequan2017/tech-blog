---
title: "Diagnosing a Missing pdf.worker.js in PDF.js"
date: "2019-01-22 16:59:07"
category: "frontend"
source: "https://blog.51cto.com/hequan/2345510"
lang: "en"
---
> **About this post**
>
> This post records the solution to the error `Setting up fake worker failed: "Cannot load script at: /build/pdf.worker.js"` when previewing PDFs with pdf.js on the frontend: since pdf.worker.js is loaded from an incorrect path, you need to modify the worker path and the default PDF file path configuration in viewer.js.

> **Technical notes**
>
> It is now more recommended to import pdfjs-dist via ES Module / npm and specify the worker path through `GlobalWorkerOptions.workerSrc` (optionally with a CDN or a bundler), instead of directly modifying the viewer.js source, which is less likely to be overwritten on upgrades.

---

## Architecture and flow

```mermaid
flowchart LR
    A["PDF.js viewer"]
    B["Worker script"]
    C["PDF document"]
    D["Document parsing"]
    E["Page rendering"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

## Practical notes

Inspect the worker and PDF requests separately. A worker request returning the HTML home page with status 200 points to a static path or route fallback problem. Check that the library and worker versions also match.

## pdf.js

Official website: https://mozilla.github.io/pdf.js/

### Usage Error

```text
Setting up fake worker failed: "Cannot load script at: http://127.0.0.1/build/pdf.worker.js".

Not Found: /build/pdf.worker.js
```

Solution: modify viewer.js

- Line 4489 `value`: change it to the actual path of pdf.worker.js
- Line 4353 `value`: change it to the path of the PDF file

## References

- [PDF.js FAQ and version compatibility](https://github.com/mozilla/pdf.js/wiki/Frequently-Asked-Questions)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2345510)
