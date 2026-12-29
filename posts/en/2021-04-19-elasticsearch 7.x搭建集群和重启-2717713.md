---
title: "Deploying and Restarting a Three-Node Elasticsearch 7.3 Cluster"
date: "2021-04-19 14:28:28"
category: "cluster"
source: "https://blog.51cto.com/hequan/2717713"
lang: "en"
---
> **About this post**
>
> Demonstrates how to manually set up a three-node Elasticsearch 7.3 cluster on CentOS 7: installing OpenJDK 11, tuning `vm.max_map_count`, and configuring the cluster name, node roles, discovery seeds, and initial master nodes in `elasticsearch.yml`, then verifying the cluster status via `_cat/health` and `_cat/nodes`. The second half provides safe restart steps: disable shard allocation first, run a `synced flush`, and re-enable automatic allocation after the restart.

> **Technical notes**
>
> This is an Elasticsearch 7.3.2 configuration. Later releases removed `synced flush`, so follow the restart procedure for your release. Avoid unrestricted cross-origin access and anonymous management endpoints. Record and restore the previous shard allocation policy.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Seed hosts"]
    B["Initial election"]
    C["Cluster UUID"]
    D["Rolling restart"]
    E["Shard recovery"]
    F["Health check"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Practical notes

Remove `cluster.initial_master_nodes` from every node after the first successful bootstrap. Before a rolling restart, record the cluster UUID, node count and unassigned shard count. Check that each returning node joined the same cluster and that shard recovery is progressing before moving on.

## Example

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

These commands document maintenance on the old cluster. Yellow and green were observed states, not guaranteed transitions. The final `all` value is appropriate only if that was the original setting.

```shell
# Step 1: Disable automatic shard allocation, so that even newly created indices cannot have data shards allocated.
curl -XPUT http://192.168.100.102:9200/_cluster/settings -d '{
  "transient" : {
    "cluster.routing.allocation.enable" : "none"
  }
}'   -H "Content-Type: application/json"

# Step 2: Synced flush
curl -X POST "192.168.100.102:9200/_flush/synced?pretty"

# Step 3: Check the status
curl http://192.168.100.102:9200/_cluster/settings?pretty

# Status: yellow
curl -XGET http://192.168.100.103:9200/_cat/health?v

curl -XGET http://192.168.100.103:9200/_cat/nodes?v

# Restart

# Step 4: Re-enable automatic shard allocation
curl -XPUT http://192.168.100.102:9200/_cluster/settings -d '{
  "transient" : {
    "cluster.routing.allocation.enable" : "all"
  }
}'   -H "Content-Type: application/json"

# Status: green
curl -XGET http://192.168.100.101:9200/_cat/health?v
```

## References

- [Bootstrapping an Elasticsearch cluster](https://www.elastic.co/docs/deploy-manage/distributed-architecture/discovery-cluster-formation/modules-discovery-bootstrap-cluster)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2717713)
