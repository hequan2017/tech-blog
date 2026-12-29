# hequan’s Tech Blog

**[Read online](https://hequan2017.github.io/tech-blog/)** · [All posts](https://hequan2017.github.io/tech-blog/#/all) · [English Markdown](posts/en/) · [简体中文](README.md)

This archive brings together **416 posts** I published or collected on [51CTO](https://blog.51cto.com/hequan) from **2016 to 2025**. Topics include Linux operations, backend development with Go and Python, Kubernetes, OpenStack, Vue, security and personal essays.

**[5 areas and 20 categories](#browse-by-category-and-year)** · [Chinese](posts/) and [English](posts/en/) editions · **832 Markdown files** · **164 local images**

[Questions](#start-with-a-question) · [Reading paths](#reading-paths) · [Website tips](#reading-on-the-website) · [Local preview and search](#local-preview-and-full-text-search) · [Maintenance](#site-structure-and-maintenance) · [Feedback](#feedback-and-sources)

## Start with a question

| Question | Suggested reading |
| --- | --- |
| Which services does a product lookup skip on a cache hit? | [Application Deployment Architecture and Request Flow](<posts/en/2018-01-30-APP程序上线架构图-2066721.md>) |
| How do I check disk dependencies and the bridge after cloning a VM? | [Installing and Cloning KVM Guests with Bridged Networking](<posts/en/2024-12-25-kvm的安装 部署 测试 网络-12930481.md>) |
| What happens to the 95th percentile when two links peak at different times? | [Calculating 95th-Percentile Bandwidth Across Links in Go](<posts/en/2022-07-08-go 计算网络带宽95值-5454845.md>) |
| If two builds finish out of order, which result belongs to my request? | [Triggering and Tracking Jenkins Builds with Python](<posts/en/2019-11-28-python jenkins 打包构建代码-2454600.md>) |
| How can I type in a second field without changing the first selection? | [Autocomplete for Multiple Inputs with Vue 3 and Element Plus](<posts/en/2022-01-13-vue 自动补全输入框 多个输入框-4921590.md>) |
| How can I test deduplication, missing fields and Excel output offline? | [Testing Job Listing Extraction and Excel Export with Python](<posts/en/2025-09-05-抓取某招聘网站数据，测试用-14178617.md>) |
| How can I verify a reader’s DELETE request never reaches the handler? | [Role-Based Authorization in Gin with Casbin](<posts/en/2019-01-10-go gin+casbin RBAC 简单例子-2341145.md>) |

## Reading paths

Each row suggests an order for working through a set of examples. The articles span several years. Check software versions, service names and network settings before combining configurations.

| Topic | Read in order | Check your result |
| --- | --- | --- |
| Go and InfluxDB | [Set up a bucket](<posts/en/2023-06-01-docker部署influxdb-6396307.md>) → [Sample each CPU](<posts/en/2023-05-31-go 获取多核心CPU 使用率-6388467.md>) → [Store CPU readings](<posts/en/2023-06-01-go 调用influxdb 保存CPU 使用率-6396335.md>) → [Compare HTTP and SDK writes](<posts/en/2023-07-13-go influxdb 批量写入 api-6711517.md>) | Can you retrieve separate usage readings for two CPU cores at the same timestamp? |
| Kubernetes storage | [Static PVs and PVCs](<posts/en/2022-09-07-k8s pv pvc nfs简单例子-5658718.md>) → [Dynamic provisioning](<posts/en/2022-09-07-k8s Storage Class 搭建 测试-5658976.md>) → [Shared volumes](<posts/en/2022-09-07-k8s 部署nginx Deployment StatefulSet sc-5659413.md>) | Do all three pods serve the same test page when queried individually? |
| Jenkins releases | [Track a build](<posts/en/2019-11-28-python jenkins 打包构建代码-2454600.md>) → [Require approval](<posts/en/2023-05-09-在jenkins构建时，先执行这个，钉钉审批通过，则继续执行，钉钉审批失败，则不执行简陋的审批工作流。-6258555.md>) → [Deploy and roll back](<posts/en/2020-10-24-jenkins 流水线控制 发布回滚jar包-2543374.md>) | With two builds waiting, does approving one leave the other on hold? |
| Vue and Go | [Autocomplete](<posts/en/2022-01-13-vue 自动补全输入框 多个输入框-4921590.md>) → [Map product IDs](<posts/en/2022-03-18-vue3 多选传对象 到 go-5118065.md>) → [Deploy with Compose](<posts/en/2022-03-24-dockerfile vue+go 发布 例子 docker-compose-5146223.md>) | When two products share a name, does the selected ID survive a reload? |
| OpenStack Mitaka | [Identity and images](<posts/en/2016-08-29-Openstack Mitaka for Centos7.2 部署指南（一）-1844084.md>) → [Compute and networking](<posts/en/2016-09-03-Openstack Mitaka for Centos7.2 部署指南（二）-1846001.md>) → [Volumes and objects](<posts/en/2016-09-04-Openstack Mitaka for Centos7.2 部署指南（三）-1846096.md>) | Do the guest MAC address and fixed IP match the Neutron port? |

### Django CMDB in six parts

Build a server inventory from an empty database. The first three articles cover setup, templates and users. The remaining three connect the asset records to a dashboard and an API.

1. [Environment and database](<posts/en/2019-11-01-Django之入门 CMDB系统 (一) 基础环境-2447140.md>)
2. [Templates and static files](<posts/en/2019-11-01-Django之入门 CMDB系统 (二) 前端模板-2447143.md>)
3. [Users and sign-in](<posts/en/2019-11-01-Django之入门 CMDB系统 (三) 登录注销-2447145.md>)
4. [Assets and pagination](<posts/en/2019-11-01-Django之入门 CMDB系统 (四) 增删改查-2447147.md>)
5. [Vue dashboard](<posts/en/2019-11-14-Django之入门 CMDB系统 (五) 前后端分离之前端-2450408.md>)
6. [DRF API](<posts/en/2019-11-15-Django之入门 CMDB系统 (六) 前后端分离之后端-2450628.md>)

**Try it.** Sign in with a read-only account and filter the list to a single asset. Check that the list and detail views enforce the same permissions. Attempt an update and verify that the request is denied and the stored value stays unchanged.

## Browse by category and year

The links below open filtered lists on the website. Select **EN** in the upper right to browse English titles. Each bilingual pair counts as one post. The archive keeps the original categories, so some Kubernetes deployment guides appear under [Clustering](https://hequan2017.github.io/tech-blog/#/c/cluster).

| Area | Posts | Categories and counts |
| --- | ---: | --- |
| [Operations](https://hequan2017.github.io/tech-blog/#/g/ops) | 176 | [Linux](https://hequan2017.github.io/tech-blog/#/c/Linux) 64 · [Clustering](https://hequan2017.github.io/tech-blog/#/c/cluster) 41 · [LNMP](https://hequan2017.github.io/tech-blog/#/c/lnmp) 33 · [Shell](https://hequan2017.github.io/tech-blog/#/c/shell) 9 · [Automation](https://hequan2017.github.io/tech-blog/#/c/autoops) 7 · [Tomcat](https://hequan2017.github.io/tech-blog/#/c/tomcat) 6 · [Fundamentals](https://hequan2017.github.io/tech-blog/#/c/ops-basics) 5 · [Ansible](https://hequan2017.github.io/tech-blog/#/c/ansible) 5 · [Zabbix](https://hequan2017.github.io/tech-blog/#/c/zabbix) 4 · [Cobbler](https://hequan2017.github.io/tech-blog/#/c/cobbler) 2 |
| [Backend](https://hequan2017.github.io/tech-blog/#/g/backend) | 158 | [Python](https://hequan2017.github.io/tech-blog/#/c/python) 88 · [Go](https://hequan2017.github.io/tech-blog/#/c/go) 67 · [API](https://hequan2017.github.io/tech-blog/#/c/backend) 3 |
| [Cloud](https://hequan2017.github.io/tech-blog/#/g/cloud) | 45 | [Kubernetes](https://hequan2017.github.io/tech-blog/#/c/kubernetes) 24 · [OpenStack](https://hequan2017.github.io/tech-blog/#/c/openstack) 21 |
| [Frontend](https://hequan2017.github.io/tech-blog/#/g/frontend) | 26 | [Web](https://hequan2017.github.io/tech-blog/#/c/frontend) 13 · [Vue](https://hequan2017.github.io/tech-blog/#/c/vue) 10 · [TypeScript](https://hequan2017.github.io/tech-blog/#/c/typescript) 3 |
| [Essays and security](https://hequan2017.github.io/tech-blog/#/g/essays) | 11 | [Essays](https://hequan2017.github.io/tech-blog/#/c/essays) 9 · [Security](https://hequan2017.github.io/tech-blog/#/c/security) 2 |

**[Yearly archive](INDEX.md#按年份总表)** · Select a year to open its section in the Chinese index. The number in parentheses is the post count for that year.

- [2025](INDEX.md#2025-年1-篇) (1) · [2024](INDEX.md#2024-年9-篇) (9) · [2023](INDEX.md#2023-年34-篇) (34) · [2022](INDEX.md#2022-年40-篇) (40) · [2021](INDEX.md#2021-年20-篇) (20)
- [2020](INDEX.md#2020-年12-篇) (12) · [2019](INDEX.md#2019-年55-篇) (55) · [2018](INDEX.md#2018-年78-篇) (78) · [2017](INDEX.md#2017-年55-篇) (55) · [2016](INDEX.md#2016-年112-篇) (112)

## Reading on the website

- **Find a post.** Press `/` to focus the search box in [All posts](https://hequan2017.github.io/tech-blog/#/all). Typing searches titles and categories across the archive. Press `Esc` to clear the field. The list loads 60 posts at a time.
- **Compare translations.** Use **EN / 中** to change languages while keeping the same article open. English mode also matches Chinese titles. The browser remembers your language and theme. Shared links open in the reader’s preferred language.
- **Follow an example.** Check the introduction and technical notes for versions and assumptions. Architecture diagrams show service relationships, and flowcharts trace data through code. Use the outline to jump to a section, copy a code block or click an image to enlarge it.
- **Trace a source.** Each article ends with further reading and the original 51CTO link. Dates refer to the first publication. Titles, code and diagrams may have been revised later.

> **Test in isolation.** Some posts document older environments such as CentOS 7 and OpenStack Mitaka. Use test credentials and back up data before changing disks, networks, databases or cloud resources.

## Local preview and full-text search

You need Git and Python 3. If you already have a checkout, run only the last command from its root.

```sh
git clone https://github.com/hequan2017/tech-blog.git
cd "tech-blog"
python3 -m http.server 8000 --bind 127.0.0.1
```

Open the [local article list](http://127.0.0.1:8000/#/all). Press `Ctrl+C` to stop the server. The site fetches JSON and Markdown over HTTP and needs no build step. Opening `index.html` directly from the filesystem may prevent the browser from loading the index.

The website searches titles and categories. To look up a setting, command or error in the article text, run [ripgrep](https://github.com/BurntSushi/ripgrep) from the repository root. This example finds the PVC setting `storageClassName` in both languages.

```sh
rg -n -i --glob "*.md" "storageClassName" "posts/"
```

The website loads Marked, highlight.js and Mermaid from a CDN on demand. If the CDN is unavailable, you may see raw Markdown or diagram source. To read offline, open the files in a Markdown viewer with Mermaid support and keep the directory structure intact for images.

## Site structure and maintenance

The [site](index.html) loads two indexes to build the list, then fetches Markdown in the selected language when you open a post. Both editions use the same filename and share one article URL. If the English file cannot be loaded, the site tries the Chinese original and displays a notice.

```mermaid
flowchart LR
    A["posts-index.json"]
    B["posts-en-index.json"]
    C["index.html article list"]
    D["Chinese Markdown"]
    E["English Markdown"]
    F["Local images"]
    G["Article and diagrams"]
    A --> C
    B --> C
    C --> D
    C --> E
    D --> G
    E --> G
    F --> G
```

| File | What to keep in sync |
| --- | --- |
| [Chinese posts](posts/) and [English posts](posts/en/) | Use matching filenames and the same `date`, `category` and `source` values. The English file also includes `lang: "en"`. |
| [Shared images](posts/assets/) | Use `assets/…` from Chinese posts and `../assets/…` from English posts. Write alt text in the language of each article. |
| [Article index](posts-index.json) | `t` is the Chinese title, `d` the date, `c` the category, `f` the file path and `u` the original URL. |
| [English title index](posts-en-index.json) | Maps filenames to English titles. Regenerate it after changing a translated title. |
| [Complete index](INDEX.md) | Each post appears once by category and once by year. Update both entries when a Chinese title changes. |

### Check an edit

1. Update both editions of the example and its diagrams. Keep existing file paths stable. Compare the diagram connections, image paths and reference links in both files.
2. If English titles or the file list changed, run `python3 "scripts/rebuild_en_index.py" --missing`. This **rewrites the English title index** and lists missing translations.
3. Run the following checks from the repository root, then switch languages in the local preview and inspect the diagrams and code blocks.

```sh
python3 "scripts/check_all.py"
git diff --check
```

The [offline checker](scripts/check_all.py) compares article pairs, metadata, index entries, image paths, code fences, diagram edges and reference URLs. It does not visit external links, render diagrams or execute examples. Test version-specific behavior separately.

## Feedback and sources

If a command fails, a translation is unclear or an image is missing, [open an issue](https://github.com/hequan2017/tech-blog/issues). Include the article link, language, section, software versions, expected result and actual result. Remove credentials and personal information from logs and screenshots.

The original posts were archived from [hequan’s 51CTO blog](https://blog.51cto.com/hequan) as Markdown on 28 September 2026. Translations, diagrams and example revisions followed. Rights to posts, reprinted material and images remain with their respective authors. Please credit the author and link to the original source.
