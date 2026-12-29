# hequan 的技术博客

**[在线阅读](https://hequan2017.github.io/tech-blog/)** · [完整目录](INDEX.md) · [English](README.en.md)

这里收录了我在 **2016–2025 年**写下和整理的 **416 篇**技术笔记与随笔。主题从 Linux 运维、集群部署延伸到 Go、Python、Kubernetes 和前端开发。每篇都有中文和英文两个版本，保留原始发布日期、分类和 [51CTO](https://blog.51cto.com/hequan) 出处。

## 从一个实际问题开始

| 想解决的问题 | 推荐阅读 |
| --- | --- |
| 多条线路的带宽应该先求和，还是先算分位数？ | [用 Go 计算多线路带宽的 95 分位值](posts/2022-07-08-go%20%E8%AE%A1%E7%AE%97%E7%BD%91%E7%BB%9C%E5%B8%A6%E5%AE%BD95%E5%80%BC-5454845.md) |
| Python 脚本如何判断自己触发的构建是否完成？ | [用 Python 触发 Jenkins 构建并跟踪结果](posts/2019-11-28-python%20jenkins%20%E6%89%93%E5%8C%85%E6%9E%84%E5%BB%BA%E4%BB%A3%E7%A0%81-2454600.md) |
| 一个请求经过哪些服务才到达数据库？ | [应用上线架构图与请求链路](posts/2018-01-30-APP%E7%A8%8B%E5%BA%8F%E4%B8%8A%E7%BA%BF%E6%9E%B6%E6%9E%84%E5%9B%BE-2066721.md) |
| 虚拟机克隆后，如何核对磁盘和网络？ | [KVM 虚拟机安装、克隆与网桥配置](posts/2024-12-25-kvm%E7%9A%84%E5%AE%89%E8%A3%85%20%E9%83%A8%E7%BD%B2%20%E6%B5%8B%E8%AF%95%20%E7%BD%91%E7%BB%9C-12930481.md) |
| 多个输入框如何各自显示正确的补全结果？ | [Vue 3 与 Element Plus 实现多输入框自动补全](posts/2022-01-13-vue%20%E8%87%AA%E5%8A%A8%E8%A1%A5%E5%85%A8%E8%BE%93%E5%85%A5%E6%A1%86%20%E5%A4%9A%E4%B8%AA%E8%BE%93%E5%85%A5%E6%A1%86-4921590.md) |

## 按主题浏览

| 方向 | 篇数 | 分类与篇数 |
| --- | ---: | --- |
| [系统运维](INDEX.md#ops176-篇) | 176 | [Linux](INDEX.md#linux64-篇) 64 · [集群](INDEX.md#cluster41-篇) 41 · [LNMP](INDEX.md#lnmp33-篇) 33 · [Shell](INDEX.md#shell9-篇) 9 · [自动化平台](INDEX.md#autoops7-篇) 7 · [Tomcat](INDEX.md#tomcat6-篇) 6 · [基础运维](INDEX.md#ops-basics5-篇) 5 · [Ansible](INDEX.md#ansible5-篇) 5 · [Zabbix](INDEX.md#zabbix4-篇) 4 · [Cobbler](INDEX.md#cobbler2-篇) 2 |
| [后端开发](INDEX.md#backend158-篇) | 158 | [Python](INDEX.md#python88-篇) 88 · [Go](INDEX.md#go67-篇) 67 · [API](INDEX.md#backend3-篇) 3 |
| [云计算](INDEX.md#cloud45-篇) | 45 | [Kubernetes](INDEX.md#kubernetes24-篇) 24 · [OpenStack](INDEX.md#openstack21-篇) 21 |
| [前端开发](INDEX.md#frontend26-篇) | 26 | [Web](INDEX.md#frontend13-篇) 13 · [Vue](INDEX.md#vue10-篇) 10 · [TypeScript](INDEX.md#typescript3-篇) 3 |
| [随笔与安全](INDEX.md#essays11-篇) | 11 | [随笔](INDEX.md#essays9-篇) 9 · [信息安全](INDEX.md#security2-篇) 2 |

[按年份查看全部文章](INDEX.md#按年份总表)

| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 112 | 55 | 78 | 55 | 12 | 20 | 40 | 34 | 9 | 1 |

## 怎样阅读

在[在线站点](https://hequan2017.github.io/tech-blog/#/all)按 `/` 搜索标题或分类，用右上角的 **EN / 中** 切换同一篇文章的语言。文章内可以按小节跳转、复制代码并查看大图。

- **先看适用范围。** 开头的介绍和技术备注说明示例所用的版本、依赖或写作背景。发布日期是原文的时间。
- **沿图读正文。** 部署文章用架构图标明服务关系，编程文章用流程图说明数据走向，随笔配有内容脉络和延伸思考。
- **复现前核对条件。** 实践要点给出检查步骤、预期结果或常见错误。旧环境的命令可能改动系统、磁盘或数据，请先在隔离环境验证，再对照文末资料和原文。

## 本地阅读与维护

仓库包含 [中文 Markdown](posts/)、[英文 Markdown](posts/en/) 和 [本地图片](posts/assets/)。两种语言使用同名文件，便于按文章 ID 对照。离线阅读图解时，请使用支持 Mermaid 的 Markdown 阅读器。

在仓库根目录运行下面的命令，然后打开 [本地预览](http://127.0.0.1:8000/)。站点无需构建，Markdown、语法高亮和图表库由浏览器从 CDN 加载。

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

[站点入口](index.html) 从[文章索引](posts-index.json)加载标题、路径和分类，并通过[英文索引](posts-en-index.json)匹配译文标题。更新文章时保留文件路径和 `date`、`category`、`source`，同步两种语言的正文、图解和文末资料。标题变更还应更新索引和[目录](INDEX.md)。

```sh
python3 "scripts/check_all.py"
```

校验脚本离线检查双语配对、元数据、图片路径、代码围栏、图表连线和文末引用。它不会访问外部地址或执行文章里的命令。

## 来源与署名

原始内容于 2026 年 9 月 28 日从 [hequan 的 51CTO 博客](https://blog.51cto.com/hequan) 整理为 Markdown，随后补充翻译、图解与示例修订。文章、转载内容和图片的权利归各自作者所有，引用时请保留作者和原始出处。
