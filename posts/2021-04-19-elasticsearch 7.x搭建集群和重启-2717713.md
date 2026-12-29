---
title: "Elasticsearch 7.3 三节点集群部署与重启"
date: "2021-04-19 14:28:28"
category: "cluster"
source: "https://blog.51cto.com/hequan/2717713"
---
> **内容介绍**
>
> 演示在 CentOS 7 上手工搭建 Elasticsearch 7.3 三节点集群：安装 OpenJDK 11、调整 `vm.max_map_count`、配置 `elasticsearch.yml` 中的集群名、节点角色、发现种子与初始主节点，并通过 `_cat/health`、`_cat/nodes` 验证集群状态。后半部分给出安全重启步骤：先关闭分片分配、执行 `synced flush`，重启后再恢复自动分片。

> **技术备注**
>
> 本文保留 Elasticsearch 7.3.2 的历史配置。新版已移除 `synced flush`，重启流程应按目标版本核对。避免开放通配的跨域访问或匿名管理端口，分片分配策略需记录原值并在维护后恢复。

---

## 架构与流程

```mermaid
flowchart LR
    A["发现种子"]
    B["首次选主"]
    C["集群标识"]
    D["逐台重启"]
    E["分片恢复"]
    F["健康复核"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## 实践要点

首次选主成功后，从各节点配置移除 `cluster.initial_master_nodes`，已有集群重启时不要重复引导。滚动重启前记录集群 UUID、节点数和未分配分片数。每台返回后先核对 UUID 与分片恢复进度，再继续下一台。

## 示例

```shell
yum install java-11-openjdk-devel.x86_64

echo vm.max_map_count=655360 >> /etc/sysctl.conf
sysctl -p

wget https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-7.3.2-linux-x86_64.tar.gz
tar -zxvf elasticsearch-7.3.2-linux-x86_64.tar.gz
mv elasticsearch-7.3.2 /data
adduser es
chown -R es /data/elasticsearch-7.3.2

```

`elasticsearch.yml`

```yaml
cluster.name: es-cluster
node.name: test1
node.master: true
node.data: true
http.port: 9200
transport.tcp.port: 9300
transport.tcp.compress: true
path.data: /data/es
path.logs: /data/logs
network.host: 192.168.100.101

discovery.zen.fd.ping_timeout: 1m
discovery.zen.fd.ping_retries: 5
discovery.seed_hosts: ["192.168.100.101", "192.168.100.102", "192.168.100.103"]
cluster.initial_master_nodes: ["test1", "test2","test3"]

http.cors.enabled: true
http.cors.allow-origin: "*"
```

```shell
bin/elasticsearch
```

```shell
curl -XGET http://192.168.100.101:9200/_cat/health?v

curl -XGET http://192.168.100.103:9200/_cat/nodes?v

curl -XGET http://192.168.100.101:9200/_cat/indices?v

curl -XPUT http://192.168.100.102:9200/cmdb/user/4 -d "{\"email\":\"test@\",\"name\":\"test\",\"username\":\"@test\"}"  -H "Content-Type: application/json"

curl -XGET http://192.168.100.101:9200/cmdb/user/4
```

以下是旧集群的维护记录。黄色和绿色是当时的观测值，不是必然的状态转换。最后一步写入 `all` 仅适用于原设置确为 `all` 的情况。

```shell
# 一：关闭自动分片，即使新建index也无法分配数据分片。
curl -XPUT http://192.168.100.102:9200/_cluster/settings -d '{
  "transient" : {
    "cluster.routing.allocation.enable" : "none"
  }
}'   -H "Content-Type: application/json"

# 二：同步刷新
curl -X POST "192.168.100.102:9200/_flush/synced?pretty"

# 三：查看状态
curl http://192.168.100.102:9200/_cluster/settings?pretty

# 状态为: yellow
curl -XGET http://192.168.100.103:9200/_cat/health?v

curl -XGET http://192.168.100.103:9200/_cat/nodes?v

# 重启

# 四：启动 自动分片
curl -XPUT http://192.168.100.102:9200/_cluster/settings -d '{
  "transient" : {
    "cluster.routing.allocation.enable" : "all"
  }
}'   -H "Content-Type: application/json"

# 状态为: green
curl -XGET http://192.168.100.101:9200/_cat/health?v
```

## 参考资料

- [Elasticsearch 集群首次引导](https://www.elastic.co/docs/deploy-manage/distributed-architecture/discovery-cluster-formation/modules-discovery-bootstrap-cluster)
- [51CTO 原文](https://blog.51cto.com/hequan/2717713)
