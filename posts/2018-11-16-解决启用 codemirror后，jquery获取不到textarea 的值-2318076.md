---
title: "CodeMirror 5 编辑后如何读取 textarea 的最新值"
date: "2018-11-16 17:54:25"
category: "frontend"
source: "https://blog.51cto.com/hequan/2318076"
---
> **内容介绍**
>
> 本文解决一个常见的前端小坑：对 textarea 启用 CodeMirror 编辑器后，直接用 jQuery 的 `$("#config").val()` 取不到编辑器里最新的内容。正确做法是调用 CodeMirror 实例的 getValue() 方法（或先 save() 同步回 textarea 再取值），文中给出了简短示例。

> **技术备注**
>
> 该问题至今在 CodeMirror 5 上仍然存在，解决方法通用；CodeMirror 6 已重写为模块化 API（EditorView.state.doc.toString()），如果使用新版请注意写法不同。

---

## 架构与流程

```mermaid
flowchart LR
    A["编辑器内容"]
    B["直接读取"]
    C["同步回文本框"]
    D["表单序列化"]
    E["提交值"]
    A --> B
    A --> C
    C --> D
    B --> E
    D --> E
```

## 实践要点

在编辑器末尾输入一行新内容，不移开焦点就点击提交。比较编辑器值、文本框值与网络请求正文，确认提交逻辑读取了最新文本，换行也保留完整。

## 例子

```html
<textarea id="config" name="config"  class="form-control"></textarea>
```

```javascript
window.editor_two = CodeMirror.fromTextArea(document.getElementById("config"), {
                            lineNumbers: true,
                            matchBrackets: true,
                            styleActiveLine: true
                        });

 var d = {'config': editor_two.getValue() };
```

## 参考资料

- [CodeMirror 5 与文本框同步](https://codemirror.net/5/doc/manual.html#fromTextArea)
- [51CTO 原文](https://blog.51cto.com/hequan/2318076)
