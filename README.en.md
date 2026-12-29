# hequan’s Tech Blog

**[Read online](https://hequan2017.github.io/tech-blog/)** · [English articles](posts/en/) · [简体中文](README.md)

This collection brings together **416 posts** I wrote or collected from **2016 to 2025**. It covers Linux operations, clusters, Go, Python, Kubernetes and frontend development. Each post is available in English and Chinese and retains its original publication date, category and [51CTO source](https://blog.51cto.com/hequan).

## Start with a question

| Question | Suggested reading |
| --- | --- |
| Should you add bandwidth samples before or after calculating the percentile? | [Calculating 95th-Percentile Bandwidth Across Links in Go](posts/en/2022-07-08-go%20%E8%AE%A1%E7%AE%97%E7%BD%91%E7%BB%9C%E5%B8%A6%E5%AE%BD95%E5%80%BC-5454845.md) |
| How can a Python script track the particular build it started? | [Triggering and Tracking Jenkins Builds with Python](posts/en/2019-11-28-python%20jenkins%20%E6%89%93%E5%8C%85%E6%9E%84%E5%BB%BA%E4%BB%A3%E7%A0%81-2454600.md) |
| Which services handle a request on its way to the database? | [Application Deployment Architecture and Request Flow](posts/en/2018-01-30-APP%E7%A8%8B%E5%BA%8F%E4%B8%8A%E7%BA%BF%E6%9E%B6%E6%9E%84%E5%9B%BE-2066721.md) |
| What should you check after cloning a virtual machine? | [Installing and Cloning KVM Guests with Bridged Networking](posts/en/2024-12-25-kvm%E7%9A%84%E5%AE%89%E8%A3%85%20%E9%83%A8%E7%BD%B2%20%E6%B5%8B%E8%AF%95%20%E7%BD%91%E7%BB%9C-12930481.md) |
| How can each input field show the right suggestions? | [Autocomplete for Multiple Inputs with Vue 3 and Element Plus](posts/en/2022-01-13-vue%20%E8%87%AA%E5%8A%A8%E8%A1%A5%E5%85%A8%E8%BE%93%E5%85%A5%E6%A1%86%20%E5%A4%9A%E4%B8%AA%E8%BE%93%E5%85%A5%E6%A1%86-4921590.md) |

## Browse by topic

The category links open the [Chinese index](INDEX.md). To browse English titles, select **EN** on the [website](https://hequan2017.github.io/tech-blog/#/all).

| Topic | Posts | Categories and counts |
| --- | ---: | --- |
| [Operations](INDEX.md#ops176-篇) | 176 | [Linux](INDEX.md#linux64-篇) 64 · [Clustering](INDEX.md#cluster41-篇) 41 · [LNMP](INDEX.md#lnmp33-篇) 33 · [Shell](INDEX.md#shell9-篇) 9 · [Automation](INDEX.md#autoops7-篇) 7 · [Tomcat](INDEX.md#tomcat6-篇) 6 · [Fundamentals](INDEX.md#ops-basics5-篇) 5 · [Ansible](INDEX.md#ansible5-篇) 5 · [Zabbix](INDEX.md#zabbix4-篇) 4 · [Cobbler](INDEX.md#cobbler2-篇) 2 |
| [Backend](INDEX.md#backend158-篇) | 158 | [Python](INDEX.md#python88-篇) 88 · [Go](INDEX.md#go67-篇) 67 · [API](INDEX.md#backend3-篇) 3 |
| [Cloud](INDEX.md#cloud45-篇) | 45 | [Kubernetes](INDEX.md#kubernetes24-篇) 24 · [OpenStack](INDEX.md#openstack21-篇) 21 |
| [Frontend](INDEX.md#frontend26-篇) | 26 | [Web](INDEX.md#frontend13-篇) 13 · [Vue](INDEX.md#vue10-篇) 10 · [TypeScript](INDEX.md#typescript3-篇) 3 |
| [Essays and security](INDEX.md#essays11-篇) | 11 | [Essays](INDEX.md#essays9-篇) 9 · [Security](INDEX.md#security2-篇) 2 |

[Browse by year](INDEX.md#按年份总表)

| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 112 | 55 | 78 | 55 | 12 | 20 | 40 | 34 | 9 | 1 |

## Reading the posts

Press `/` on the website to search titles and categories. Switch languages with **EN / 中** without leaving the current article. Use the section outline to navigate, copy code from a block or open an image at full size.

- **Check the context.** The introduction and notes describe the environment, dependencies or background. Dates refer to the original posts.
- **Follow the diagrams.** Architecture diagrams show how services connect. Flowcharts trace how data moves through code. Essays include a visual outline and questions for reflection.
- **Verify before running.** Practical notes describe expected results and common failure modes. Historical examples can change systems, disks or data. Test in isolation and consult the references and original source at the end of each post.

## Local reading and maintenance

[Chinese Markdown](posts/) and [English Markdown](posts/en/) share the same filenames and [local images](posts/assets/). Use a Mermaid-compatible Markdown viewer to read the diagrams offline.

From the repository root, start the server below and open the [local preview](http://127.0.0.1:8000/). No build is required. The browser loads the Markdown renderer, syntax highlighter and diagram library from a CDN.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

The [site](index.html) reads titles, paths and categories from the [article index](posts-index.json) and looks up translated titles in the [English index](posts-en-index.json). Keep filenames and the `date`, `category` and `source` fields stable. Update both articles, diagrams and references together. When a title changes, update the indexes and [table of contents](INDEX.md).

```sh
python3 "scripts/check_all.py"
```

This offline check compares file pairs, metadata, image paths, code fences, diagram edges and reference URLs. It does not contact external sites or execute commands from articles.

## Sources and attribution

The original posts were archived from [hequan’s 51CTO blog](https://blog.51cto.com/hequan) as Markdown on 28 September 2026. Translations, diagrams and example revisions followed. Rights to posts, reprinted material and images remain with their respective authors. Please credit the author and link to the original source.
