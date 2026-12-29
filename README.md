# hequan 的技术博客

**[在线阅读](https://hequan2017.github.io/tech-blog/)** · [全部文章](https://hequan2017.github.io/tech-blog/#/all) · [分类与年份目录](INDEX.md) · [English](README.en.md)

我把 **2016–2025 年**在 [51CTO](https://blog.51cto.com/hequan) 发表和整理的 **416 篇**文章收录在这里。内容涵盖 Linux 运维、Go 与 Python 后端开发、Kubernetes 与 OpenStack、Vue 前端开发，以及随笔与信息安全。

**[5 个方向、20 个分类](#按分类和年份浏览)** · [中文文章](posts/)与[英文译文](posts/en/) · **832 份 Markdown** · **164 张本地图片**

[问题导读](#从一个实际问题开始) · [专题阅读](#专题阅读) · [在线阅读技巧](#在线阅读技巧) · [本地预览与全文检索](#本地预览与全文检索) · [内容维护](#站点结构与内容维护) · [反馈](#反馈与来源)

## 从一个实际问题开始

| 遇到的问题 | 推荐阅读 |
| --- | --- |
| 缓存命中后，一次商品查询会少经过哪些服务？ | [应用上线架构图与请求链路](<posts/2018-01-30-APP程序上线架构图-2066721.md>) |
| 克隆虚拟机后，怎样确认基盘依赖和网桥配置？ | [KVM 虚拟机安装、克隆与网桥配置](<posts/2024-12-25-kvm的安装 部署 测试 网络-12930481.md>) |
| 两条线路的流量峰值错开时，先求和还是先算分位数？ | [用 Go 计算多线路带宽的 95 分位值](<posts/2022-07-08-go 计算网络带宽95值-5454845.md>) |
| 后触发的构建先完成了，怎样找到自己那次构建的结果？ | [用 Python 触发 Jenkins 构建并跟踪结果](<posts/2019-11-28-python jenkins 打包构建代码-2454600.md>) |
| 在第二行输入时，怎样保留第一行的补全结果？ | [Vue 3 与 Element Plus 实现多输入框自动补全](<posts/2022-01-13-vue 自动补全输入框 多个输入框-4921590.md>) |
| 如何用离线样页验证去重、缺失字段和 Excel 导出？ | [Python 招聘信息解析、Excel 导出与离线验证](<posts/2025-09-05-抓取某招聘网站数据，测试用-14178617.md>) |
| 如何证明只读用户的删除请求没有进入业务函数？ | [在 Gin 中用 Casbin 实现基于角色的访问控制](<posts/2019-01-10-go gin+casbin RBAC 简单例子-2341145.md>) |

## 专题阅读

下面的文章按实验步骤排列，示例来自不同年份。跨篇使用配置时，先核对软件版本、服务名称和网络环境。

| 专题 | 建议顺序 | 验证结果 |
| --- | --- | --- |
| Go 与 InfluxDB | [初始化测试桶](<posts/2023-06-01-docker部署influxdb-6396307.md>) → [逐核采样](<posts/2023-05-31-go 获取多核心CPU 使用率-6388467.md>) → [写入时序数据](<posts/2023-06-01-go 调用influxdb 保存CPU 使用率-6396335.md>) → [比较 HTTP 与 SDK](<posts/2023-07-13-go influxdb 批量写入 api-6711517.md>) | 能否查到同一时刻两个 CPU 核心各自的使用率？ |
| Kubernetes 存储 | [静态 PV 与 PVC](<posts/2022-09-07-k8s pv pvc nfs简单例子-5658718.md>) → [动态供给](<posts/2022-09-07-k8s Storage Class 搭建 测试-5658976.md>) → [多副本共享卷](<posts/2022-09-07-k8s 部署nginx Deployment StatefulSet sc-5659413.md>) | 逐个访问三个 Pod，能否读到同一版测试页？ |
| Jenkins 发布 | [跟踪构建号](<posts/2019-11-28-python jenkins 打包构建代码-2454600.md>) → [审批放行](<posts/2023-05-09-在jenkins构建时，先执行这个，钉钉审批通过，则继续执行，钉钉审批失败，则不执行简陋的审批工作流。-6258555.md>) → [发布与回滚](<posts/2020-10-24-jenkins 流水线控制 发布回滚jar包-2543374.md>) | 同时有两个构建等待审批，批准其中一个后，另一个是否仍在等待？ |
| Vue 与 Go | [独立补全](<posts/2022-01-13-vue 自动补全输入框 多个输入框-4921590.md>) → [关联产品 ID](<posts/2022-03-18-vue3 多选传对象 到 go-5118065.md>) → [容器部署](<posts/2022-03-24-dockerfile vue+go 发布 例子 docker-compose-5146223.md>) | 两个产品同名时，保存并重新打开页面后，关联的 ID 是否正确？ |
| OpenStack Mitaka | [身份与镜像](<posts/2016-08-29-Openstack Mitaka for Centos7.2 部署指南（一）-1844084.md>) → [实例与网络](<posts/2016-09-03-Openstack Mitaka for Centos7.2 部署指南（二）-1846001.md>) → [块与对象存储](<posts/2016-09-04-Openstack Mitaka for Centos7.2 部署指南（三）-1846096.md>) | 实例的 MAC 和固定 IP 是否与 Neutron 端口记录一致？ |

### Django CMDB 六篇连读

这组文章从空数据库开始，逐步搭建一个管理服务器资产的系统。前三篇介绍运行环境、页面模板与用户管理，后三篇把资产数据接入前端和 API。

1. [环境与数据库](<posts/2019-11-01-Django之入门 CMDB系统 (一) 基础环境-2447140.md>)
2. [模板与静态资源](<posts/2019-11-01-Django之入门 CMDB系统 (二) 前端模板-2447143.md>)
3. [用户与登录](<posts/2019-11-01-Django之入门 CMDB系统 (三) 登录注销-2447145.md>)
4. [资产管理与分页](<posts/2019-11-01-Django之入门 CMDB系统 (四) 增删改查-2447147.md>)
5. [Vue 管理界面](<posts/2019-11-14-Django之入门 CMDB系统 (五) 前后端分离之前端-2450408.md>)
6. [DRF 接口](<posts/2019-11-15-Django之入门 CMDB系统 (六) 前后端分离之后端-2450628.md>)

**动手验证** 用只读账号筛选一条资产，依次访问列表、详情和修改接口。检查列表与详情的权限范围是否一致，再确认修改请求被拒绝、数据库保持原值。

## 按分类和年份浏览

下表链接直接打开在线站点的分类列表。篇数按文章计算，每组中英文只计一次。文章保留原始分类，部分 Kubernetes 部署笔记收录在[集群](https://hequan2017.github.io/tech-blog/#/c/cluster)中。

| 方向 | 篇数 | 分类与篇数 |
| --- | ---: | --- |
| [系统运维](https://hequan2017.github.io/tech-blog/#/g/ops) | 176 | [Linux](https://hequan2017.github.io/tech-blog/#/c/Linux) 64 · [集群](https://hequan2017.github.io/tech-blog/#/c/cluster) 41 · [LNMP](https://hequan2017.github.io/tech-blog/#/c/lnmp) 33 · [Shell](https://hequan2017.github.io/tech-blog/#/c/shell) 9 · [自动化平台](https://hequan2017.github.io/tech-blog/#/c/autoops) 7 · [Tomcat](https://hequan2017.github.io/tech-blog/#/c/tomcat) 6 · [运维基础](https://hequan2017.github.io/tech-blog/#/c/ops-basics) 5 · [Ansible](https://hequan2017.github.io/tech-blog/#/c/ansible) 5 · [Zabbix](https://hequan2017.github.io/tech-blog/#/c/zabbix) 4 · [Cobbler](https://hequan2017.github.io/tech-blog/#/c/cobbler) 2 |
| [后端开发](https://hequan2017.github.io/tech-blog/#/g/backend) | 158 | [Python](https://hequan2017.github.io/tech-blog/#/c/python) 88 · [Go](https://hequan2017.github.io/tech-blog/#/c/go) 67 · [API](https://hequan2017.github.io/tech-blog/#/c/backend) 3 |
| [云计算](https://hequan2017.github.io/tech-blog/#/g/cloud) | 45 | [Kubernetes](https://hequan2017.github.io/tech-blog/#/c/kubernetes) 24 · [OpenStack](https://hequan2017.github.io/tech-blog/#/c/openstack) 21 |
| [前端开发](https://hequan2017.github.io/tech-blog/#/g/frontend) | 26 | [Web](https://hequan2017.github.io/tech-blog/#/c/frontend) 13 · [Vue](https://hequan2017.github.io/tech-blog/#/c/vue) 10 · [TypeScript](https://hequan2017.github.io/tech-blog/#/c/typescript) 3 |
| [随笔与安全](https://hequan2017.github.io/tech-blog/#/g/essays) | 11 | [随笔](https://hequan2017.github.io/tech-blog/#/c/essays) 9 · [信息安全](https://hequan2017.github.io/tech-blog/#/c/security) 2 |

**[按年查阅](INDEX.md#按年份总表)** 点击年份查看文章清单，括号内是当年篇数。

- [2025](INDEX.md#2025-年1-篇) (1) · [2024](INDEX.md#2024-年9-篇) (9) · [2023](INDEX.md#2023-年34-篇) (34) · [2022](INDEX.md#2022-年40-篇) (40) · [2021](INDEX.md#2021-年20-篇) (20)
- [2020](INDEX.md#2020-年12-篇) (12) · [2019](INDEX.md#2019-年55-篇) (55) · [2018](INDEX.md#2018-年78-篇) (78) · [2017](INDEX.md#2017-年55-篇) (55) · [2016](INDEX.md#2016-年112-篇) (112)

## 在线阅读技巧

- **找文章** 在[全部文章](https://hequan2017.github.io/tech-blog/#/all)中按 `/` 聚焦搜索框，输入标题关键词或分类名。输入后会在全站匹配，按 `Esc` 清空。列表每次显示 60 篇，可继续加载。
- **对照译文** 用右上角的 **EN / 中** 切换同一篇文章。英文模式也能搜中文标题。浏览器会记住语言和明暗主题，分享文章链接时，读者按自己的语言偏好打开。
- **看懂示例** 先读介绍和技术备注，核对适用版本。部署文章用架构图标明服务关系，编程文章用流程图说明数据走向。正文旁的目录可以跳转小节，代码块可复制，图片可点击放大。
- **核对出处** 文末的参考资料包含延伸阅读和 51CTO 原文。文章日期沿用原始发布时间，代码、标题和图解可能经过后续修订。

> **复现提示** 部分笔记记录了 CentOS 7、OpenStack Mitaka 等历史环境。涉及磁盘、网络、数据库或云资源的操作，请在隔离环境中验证，使用测试凭据并先备份数据。

## 本地预览与全文检索

准备 Git 和 Python 3。已有本地仓库时，直接在仓库根目录运行最后一行。

```sh
git clone https://github.com/hequan2017/tech-blog.git
cd "tech-blog"
python3 -m http.server 8000 --bind 127.0.0.1
```

打开 [本地文章列表](http://127.0.0.1:8000/#/all)，按 `Ctrl+C` 停止服务。站点通过 HTTP 读取 JSON 和 Markdown，无需构建。直接双击 `index.html` 可能导致浏览器无法加载索引。

站内搜索匹配标题和分类。查找正文中的配置项、命令或报错时，可在仓库根目录用 [ripgrep](https://github.com/BurntSushi/ripgrep) 同时搜索中英文，例如查找 PVC 配置中的 `storageClassName`。

```sh
rg -n -i --glob "*.md" "storageClassName" "posts/"
```

网页按需从 CDN 加载 Marked、highlight.js 和 Mermaid。网络受限时，正文或图表可能显示为源码。离线阅读可直接用支持 Mermaid 的 Markdown 阅读器打开文章，保留相对目录即可显示本地图片。

## 站点结构与内容维护

[站点入口](index.html)先加载两份索引，打开文章时再按语言读取 Markdown。中英文文件同名，切换语言时沿用同一个文章地址。英文文件加载失败时，页面会提示并尝试显示中文原文。

```mermaid
flowchart LR
    A["posts-index.json"]
    B["posts-en-index.json"]
    C["index.html 文章列表"]
    D["中文 Markdown"]
    E["英文 Markdown"]
    F["本地图片"]
    G["文章与图解"]
    A --> C
    B --> C
    C --> D
    C --> E
    D --> G
    E --> G
    F --> G
```

| 文件 | 维护时需要同步的内容 |
| --- | --- |
| [中文文章](posts/) 和 [英文文章](posts/en/) | 同名文件保留相同的 `date`、`category` 和 `source`，英文文件另有 `lang: "en"`。 |
| [共享图片](posts/assets/) | 中文使用 `assets/…`，英文使用 `../assets/…`。两种语言的图片说明分别撰写。 |
| [文章索引](posts-index.json) | `t` 是中文标题，`d` 是日期，`c` 是分类，`f` 是文件路径，`u` 是原文链接。 |
| [英文标题索引](posts-en-index.json) | 用文件名查找英文标题。英文标题改动后可用下方脚本重新生成。 |
| [完整目录](INDEX.md) | 分类目录和年份总表各列出每篇文章一次。修改中文标题时同步更新两处。 |

### 修改文章后如何检查

1. 在同名的两份文章中同步修订示例和图解，保留原文件路径。检查图中的节点关系、图片相对路径和文末参考链接。
2. 若英文标题或文件清单发生变化，运行 `python3 "scripts/rebuild_en_index.py" --missing`。此命令会**重写英文标题索引**并列出缺少译文的文件。
3. 在仓库根目录运行下列检查，再通过本地预览切换语言，核对图解与代码显示。

```sh
python3 "scripts/check_all.py"
git diff --check
```

[离线校验脚本](scripts/check_all.py)检查文章配对、元数据、目录、图片路径、代码围栏、图表连线和文末引用。它不会请求外部链接、渲染图表或执行文章中的代码。涉及具体版本的示例仍需单独验证。

## 反馈与来源

发现命令失效、翻译有误或图片缺失时，欢迎[提交 Issue](https://github.com/hequan2017/tech-blog/issues)。请附上文章链接、语言、出错的小节、软件版本及预期和实际结果。日志和截图请先移除令牌、密码和个人信息。

原始内容于 2026 年 9 月 28 日从 [hequan 的 51CTO 博客](https://blog.51cto.com/hequan) 整理为 Markdown，随后补充翻译、图解与示例修订。文章、转载内容和图片的权利归各自作者所有，引用时请保留作者和原始出处。
