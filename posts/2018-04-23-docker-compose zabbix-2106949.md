---
title: "用 Docker Compose 部署 Zabbix 四服务监控环境"
date: "2018-04-23 19:33:56"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2106949"
---
> **内容介绍**
>
> 本文给出一份一键拉起 Zabbix 监控套件的 docker-compose 编排：包含 mysql-server（5.7、utf8 字符集）、zabbix-server-mysql（10051）、zabbix-web-nginx-mysql（80 端口、Asia/Shanghai 时区）与 zabbix-agent（10050）四个服务，通过自建 bridge 网络互联，并给出各服务的环境变量与数据卷挂载配置。

> **技术备注**
>
> 该编排保留了 MySQL 5.7 和旧版 Zabbix 镜像写法，仅供学习。实际部署应固定兼容版本，使用独立的凭据。数据库地址已改为 Compose 服务名，密码由部署环境提供。

---

## 架构与流程

```mermaid
flowchart LR
    A["浏览器"]
    B["Zabbix Web"]
    C["MySQL"]
    D["Zabbix 服务端"]
    E["采集代理"]
    A --> B
    B --> C
    D --> C
    E --> D
```

## 实践要点

让 Web 和服务端通过 `mysql-server` 访问同一个数据库。若能登录界面但没有新监控值，核对代理配置的 `monitor` 与平台中的主机名是否一致，再按采集模式检查连接方向和端口。以最近数据的时间戳验证完整链路。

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

## 参考资料

- [使用容器部署 Zabbix](https://www.zabbix.com/documentation/current/en/manual/installation/containers)
- [51CTO 原文](https://blog.51cto.com/hequan/2106949)
