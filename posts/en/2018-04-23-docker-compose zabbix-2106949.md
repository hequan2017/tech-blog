---
title: "Deploying a Four-Service Zabbix Stack with Docker Compose"
date: "2018-04-23 19:33:56"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2106949"
lang: "en"
---
> **About this post**
>
> This post presents a docker-compose setup that brings up a complete Zabbix monitoring stack in one go: four services — mysql-server (5.7, utf8 charset), zabbix-server-mysql (10051), zabbix-web-nginx-mysql (port 80, Asia/Shanghai timezone) and zabbix-agent (10050) — interconnected over a self-created bridge network, along with the environment variables and data volume mounts configured for each service.

> **Technical notes**
>
> This historical Compose file uses MySQL 5.7 and old Zabbix image conventions. Pin compatible releases and use independent credentials for a real deployment. The database address now uses the Compose service name and passwords come from the deployment environment.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Browser"]
    B["Zabbix Web"]
    C["MySQL"]
    D["Zabbix server"]
    E["Zabbix agent"]
    A --> B
    B --> C
    D --> C
    E --> D
```

## Practical notes

Point both the web frontend and server at the same `mysql-server` database. If the UI works but metrics are stale, match the agent hostname `monitor` with the registered host and check connection direction and ports for the selected collection mode. Verify ingestion using the latest value’s timestamp.

## 1. docker-compose.yml

```yaml
version: '3.6'
services:
  mysql-server:
    hostname: mysql-server
    container_name: mysql-server
    image: mysql:5.7
    ports:
      - 3306:3306
    networks:
      - zabbix
    volumes:
      - /data/mysql5721/data:/var/lib/mysql
    command: --character-set-server=utf8
    environment:
      MYSQL_ROOT_PASSWORD: "${MYSQL_ROOT_PASSWORD:?required}"
      MYSQL_DATABASE: zabbix
      MYSQL_USER: zabbix
      MYSQL_PASSWORD: "${MYSQL_PASSWORD:?required}"

  zabbix-web-nginx-mysql:
    hostname: zabbix-web-nginx-mysql
    container_name: zabbix-web-nginx-mysql
    image: zabbix/zabbix-web-nginx-mysql:latest
    networks:
      - zabbix
    links:
      - mysql-server:mysql-server
      - zabbix-server:zabbix-server
    ports:
      - 80:80
    environment:
      DB_SERVER_HOST: mysql-server
      MYSQL_DATABASE: zabbix
      MYSQL_USER: zabbix
      MYSQL_PASSWORD: "${MYSQL_PASSWORD:?required}"
      MYSQL_ROOT_PASSWORD: "${MYSQL_ROOT_PASSWORD:?required}"
      ZBX_SERVER_NAME: web-name
      PHP_TZ: Asia/Shanghai

  zabbix-server:
    hostname: zabbix-server-mysql
    image: zabbix/zabbix-server-mysql:latest
    networks:
      - zabbix
    links:
      - mysql-server:mysql-server
    container_name: zabbix-server-mysql
    ports:
      - 10051:10051
    environment:
      DB_SERVER_HOST: mysql-server
      MYSQL_DATABASE: zabbix
      MYSQL_USER: zabbix
      MYSQL_PASSWORD: "${MYSQL_PASSWORD:?required}"
      MYSQL_ROOT_PASSWORD: "${MYSQL_ROOT_PASSWORD:?required}"
      ZBX_AGENT: zabbix-agent


  zabbix-agent:
    hostname: zabbix-agent
    image: zabbix/zabbix-agent:latest
    networks:
      - zabbix
    container_name: zabbix-agent
    links:
      - zabbix-server:zabbix-server
    ports:
      - 10050:10050
    environment:
      ZBX_HOSTNAME: monitor
      ZBX_UNSAFEUSERPARAMETERS: 1


networks:
  zabbix:
    driver: bridge
    driver_opts:
      com.docker.network.enable_ipv6: "false"
```

## References

- [Deploying Zabbix with containers](https://www.zabbix.com/documentation/current/en/manual/installation/containers)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2106949)
