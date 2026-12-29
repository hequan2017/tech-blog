---
title: "CentOS 7.2 部署 OpenStack Mitaka（一）：Keystone 与 Glance"
date: "2016-08-29 21:58:02"
category: "openstack"
source: "https://blog.51cto.com/hequan/1844084"
---
> **内容介绍**
>
> 系列第一篇在 CentOS 7.2 上配置数据库、消息队列与缓存，再通过 Keystone 创建身份和服务目录，最后上传 CirrOS 镜像验证 Glance。

> **技术备注**
>
> 旧版管理令牌和独立管理端口仅供历史对照。使用 Identity v3 时按部署环境选择认证端点。镜像的公开范围需单独审批，普通实验可保留项目私有可见性。

---

## 架构与流程

```mermaid
flowchart LR
    A["客户端"]
    B["Keystone 认证"]
    C["令牌和服务目录"]
    D["Glance API"]
    E["镜像元数据"]
    F["镜像文件"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

## 实践要点

用同一个普通项目账号依次核对身份范围、服务目录里的镜像端点和可见镜像清单。管理员能看到 CirrOS 而普通用户看不到时，先检查镜像归属与可见性，避免把权限差异误判为上传失败。

旧稿参考了 Ubuntu 的部署记录。CentOS 的软件包、服务单元和配置文件路径需要分别核对。

## 4.1 配置 OpenStack 基础服务

安装 RDO Mitaka 源与 OpenStack client：

```bash
yum install centos-release-openstack-mitaka
yum install python-openstackclient
```

安装 MariaDB：

```text
yum install mariadb mariadb-server python2-PyMySQL
[root@controller ~]# vim /etc/my.cnf.d/openstack.cnf
```

```ini
[mysqld]
bind-address = 10.0.0.11
default-storage-engine = innodb
innodb_file_per_table
max_connections = 4096
collation-server = utf8_general_ci
character-set-server = utf8
```

```bash
systemctl enable mariadb.service
systemctl start mariadb.service
mysql_secure_installation   ## 设置密码
```

安装 NoSQL 数据库（MongoDB）（Controller Node）：

注：只有计量服务（Telemetry Service）用到。

```text
yum install mongodb-server mongodb
[root@controller ~]# vim /etc/mongod.conf
```

```ini
bind_ip = 10.0.0.11
smallfiles = true
```

```bash
systemctl enable mongod.service
systemctl start mongod.service
```

安装消息队列服务 RabbitMQ（Controller Node）：

```bash
yum install rabbitmq-server
systemctl enable rabbitmq-server.service
systemctl start rabbitmq-server.service
rabbitmqctl add_user openstack openstack   ## 密码
Creating user "openstack" ...
rabbitmqctl set_permissions openstack ".*" ".*" ".*"   ## 权限
Setting permissions for user "openstack" in vhost "/" ...
```

安装 Memcached（Controller Node）：

身份服务（Identity Service）认证机制需要使用 Memcached 缓存令牌（Token）。

```bash
yum install memcached python-memcached
systemctl enable memcached.service
systemctl start memcached.service
```

## 4.2 身份服务配置（Identity Service Keystone）

Identity 服务采用 RESTful 设计，使用 REST API 提供 Web 服务接口。

注：常见的 Web Service 方式有 SOAP、WSDL、REST。

部署节点：Controller Node

在 MariaDB（MySQL）中创建 keystone 数据库：

```sql
mysql -uroot -p123456
CREATE DATABASE keystone;
GRANT ALL PRIVILEGES ON keystone.* TO 'keystone'@'localhost' IDENTIFIED BY 'keystone';
GRANT ALL PRIVILEGES ON keystone.* TO 'keystone'@'%' IDENTIFIED BY 'keystone';
flush privileges;
quit;
```

`%` 代表所有的 host 都能远程访问该 MySQL。但 MySQL 官方文档指出，`%` 并不包括 localhost，因此需要对 localhost 和 % 都进行授权。

生成临时管理身份认证令牌（ADMIN_TOKEN），作为 keystone 初始配置时使用：

```bash
openssl rand -hex 10
EXAMPLE_BOOTSTRAP_TOKEN
```

安装 Keystone 和 Apache HTTP Server with mod_wsgi。

本文采用 Apache HTTP server with mod_wsgi 监听端口 5000 和 35357 提供身份服务。默认 keystone 服务已经监听端口 5000 和 35357，为避免冲突，需首先关闭 keystone 服务：

```bash
yum install openstack-keystone httpd mod_wsgi
vim /etc/keystone/keystone.conf
```

```ini
admin_token = ADMIN_TOKEN
connection = mysql+pymysql://keystone:KEYSTONE_DBPASS@controller/keystone
provider = fernet    ## Fernet令牌提供者
```

将配置信息写入到身份服务数据库 keystone，并初始化 Fernet keys：

```bash
su -s /bin/sh -c "keystone-manage db_sync" keystone
keystone-manage fernet_setup --keystone-user keystone --keystone-group keystone
```

修改 httpd 配置：

```bash
vim /etc/httpd/conf/httpd.conf
```

```ini
ServerName controller
```

`vim /etc/httpd/conf.d/wsgi-keystone.conf`：

```apache
Listen 5000
Listen 35357

<VirtualHost *:5000>
    WSGIDaemonProcess keystone-public processes=5 threads=1 user=keystone group=keystone display-name=%{GROUP}
    WSGIProcessGroup keystone-public
    WSGIScriptAlias / /usr/bin/keystone-wsgi-public
    WSGIApplicationGroup %{GLOBAL}
    WSGIPassAuthorization On
    ErrorLogFormat "%{cu}t %M"
    ErrorLog /var/log/httpd/keystone-error.log
    CustomLog /var/log/httpd/keystone-access.log combined

    <Directory /usr/bin>
        Require all granted
    </Directory>
</VirtualHost>

<VirtualHost *:35357>
    WSGIDaemonProcess keystone-admin processes=5 threads=1 user=keystone group=keystone display-name=%{GROUP}
    WSGIProcessGroup keystone-admin
    WSGIScriptAlias / /usr/bin/keystone-wsgi-admin
    WSGIApplicationGroup %{GLOBAL}
    WSGIPassAuthorization On
    ErrorLogFormat "%{cu}t %M"
    ErrorLog /var/log/httpd/keystone-error.log
    CustomLog /var/log/httpd/keystone-access.log combined

    <Directory /usr/bin>
        Require all granted
    </Directory>
</VirtualHost>
```

```bash
systemctl enable httpd.service
systemctl start httpd.service
```

创建服务实体（Service Entity）和 API 路径（API Endpoints），先设置环境变量：

```bash
vim admin   ## 设置环境变量
export OS_TOKEN=EXAMPLE_BOOTSTRAP_TOKEN
export OS_URL=http://controller:35357/v3
export OS_IDENTITY_API_VERSION=3
source admin
```

创建服务实体。身份服务管理着一个 OpenStack 的服务目录，通过服务目录确定其他服务是否可用：

```bash
openstack service create --name keystone --description "OpenStack Identity" identity
```

创建 API 路径。OpenStack 每个服务可使用三种 API 路径变体：admin、internal 和 public。默认情况下，admin 类型的 API 路径可修改用户（user）和租户（tenant），而 internal 和 public 类型的 API 路径不允许该操作：

```bash
openstack endpoint create --region RegionOne identity public http://controller:5000/v3
openstack endpoint create --region RegionOne identity internal http://controller:5000/v3
openstack endpoint create --region RegionOne identity admin http://controller:35357/v3
```

创建域（Domain）、项目（Project）、用户（User）、角色（Role）：

```bash
openstack domain create --description "Default Domain" default
openstack project create --domain default --description "Admin Project" admin
openstack user create --domain default --password-prompt admin
openstack role create admin
```

创建的任何角色都必须映射到 OpenStack 配置文件 policy.json 指定的角色：

```bash
openstack role add --project admin --user admin admin
```

创建服务项目：

```bash
openstack project create --domain default --description "Service Project" service
```

常规（非管理员）的任务应该使用一个普通的项目和用户：

```bash
openstack project create --domain default --description "Demo Project" demo
openstack user create --domain default --password-prompt demo
openstack role create user
```

将普通用户角色授予示例项目和示例用户：

```bash
openstack role add --project demo --user demo user
```

出于安全考虑，禁用临时身份认证令牌机制：修改文件 `vi /etc/keystone/keystone-paste.ini`，从 `[pipeline:public_api]`、`[pipeline:admin_api]`、`[pipeline:api_v3]` 处移除 `admin_token_auth` 配置信息。

取消环境变量 OS_TOKEN 和 OS_URL：

```bash
unset OS_TOKEN OS_URL
```

为 admin 用户申请一个身份认证令牌：

```bash
openstack --os-auth-url http://controller:35357/v3 --os-project-domain-name default --os-user-domain-name default --os-project-name admin --os-username admin token issue
```

为 demo 用户申请一个身份认证令牌：

```bash
openstack --os-auth-url http://controller:5000/v3 --os-project-domain-name default --os-user-domain-name default --os-project-name demo --os-username demo token issue
```

其他申请方法：创建 OpenStack 客户端环境脚本。

```bash
vim admin-openrc
```

```bash
export OS_PROJECT_DOMAIN_NAME=default
export OS_USER_DOMAIN_NAME=default
export OS_PROJECT_NAME=admin
export OS_USERNAME=admin
export OS_PASSWORD='<ADMIN_PASSWORD>'
export OS_AUTH_URL=http://controller:35357/v3
export OS_AUTH_TYPE=password
export OS_IDENTITY_API_VERSION=3
export OS_IMAGE_API_VERSION=2
```

```bash
source admin-openrc
openstack token issue
```

```bash
vim demo-openrc
```

```bash
export OS_PROJECT_DOMAIN_NAME=default
export OS_USER_DOMAIN_NAME=default
export OS_PROJECT_NAME=demo
export OS_USERNAME=demo
export OS_PASSWORD=demo
export OS_AUTH_URL=http://controller:5000/v3
export OS_AUTH_TYPE=password
export OS_IDENTITY_API_VERSION=3
export OS_IMAGE_API_VERSION=2
```

```bash
source demo-openrc
openstack token issue
```

## 4.3 镜像服务配置（Image Service Glance）

用户可使用 OpenStack 镜像服务提供的 REST API 查询、注册、恢复虚拟机镜像。

部署节点：Controller Node

```sql
mysql -uroot -p123456
CREATE DATABASE glance;
GRANT ALL PRIVILEGES ON glance.* TO 'glance'@'localhost' IDENTIFIED BY 'glance';
GRANT ALL PRIVILEGES ON glance.* TO 'glance'@'%' IDENTIFIED BY 'glance';
flush privileges;
```

```bash
. admin-openrc
```

在 OpenStack 中创建一个 glance 用户：

```bash
openstack user create --domain default --password-prompt glance
User Password: glance
Repeat User Password: glance
```

将 admin 角色授予 glance 用户和 service 项目：

```bash
openstack role add --project service --user glance admin
```

创建 glance 服务实体：

```bash
openstack service create --name glance --description "OpenStack Image" image
```

创建镜像服务 API 路径：

```bash
openstack endpoint create --region RegionOne image public http://controller:9292
openstack endpoint create --region RegionOne image internal http://controller:9292
openstack endpoint create --region RegionOne image admin http://controller:9292
```

安装和配置 Glance 服务组件：

```bash
yum install openstack-glance
vim /etc/glance/glance-api.conf
```

```ini
connection = mysql+pymysql://glance:GLANCE_DBPASS@controller/glance
```

在 [keystone_authtoken] 和 [paste_deploy] 处，配置身份服务访问。

注：注释掉 [keystone_authtoken] 处所有默认内容，M 版默认是全注释掉的。

```ini
[keystone_authtoken]
...
auth_uri = http://controller:5000
auth_url = http://controller:35357
memcached_servers = controller:11211
auth_type = password
project_domain_name = default
user_domain_name = default
project_name = service
username = glance
password = GLANCE_PASS

[paste_deploy]
...
flavor = keystone
```

在 [glance_store] 处配置本地文件系统存储和镜像文件存储位置：

```ini
stores = file,http
default_store = file
filesystem_store_datadir = /var/lib/glance/images/
```

```bash
vim /etc/glance/glance-registry.conf
```

```ini
connection = mysql+pymysql://glance:GLANCE_DBPASS@controller/glance
[keystone_authtoken]
auth_uri = http://controller:5000
auth_url = http://controller:35357
memcached_servers = controller:11211
auth_type = password
project_domain_name = default
user_domain_name = default
project_name = service
username = glance
password = GLANCE_PASS
[paste_deploy]
flavor = keystone
```

将配置信息写入 glance 数据库：

```bash
su -s /bin/sh -c "glance-manage db_sync" glance
```

忽略所有有关"弃用"（deprecate）的输出：

```text
Option "verbose" from group "DEFAULT" is deprecated for removal.  Its value may be silently ignored in the future.
/usr/lib/python2.7/site-packages/oslo_db/sqlalchemy/enginefacade.py:1056: OsloDBDeprecationWarning: EngineFacade is deprecated; please use oslo_db.sqlalchemy.enginefacade
expire_on_commit=expire_on_commit, _conf=conf)
```

启动服务并上传 cirros 测试镜像：

```text
systemctl enable openstack-glance-api.service openstack-glance-registry.service
systemctl start openstack-glance-api.service openstack-glance-registry.service
wget http://download.cirros-cloud.net/0.3.4/cirros-0.3.4-x86_64-disk.img
openstack image create "cirros" --file cirros-0.3.4-x86_64-disk.img --disk-format qcow2 --container-format bare --public
[root@controller ~]# openstack image list
+--------------------------------------+--------+--------+
| ID                                   | Name   | Status |
+--------------------------------------+--------+--------+
| 9866bbe8-5efb-43e4-9c22-3984a63276c8 | cirros | active |
+--------------------------------------+--------+--------+
```

## 参考资料

- [OpenStackClient 镜像 v2 命令](https://docs.openstack.org/python-openstackclient/latest/cli/command-objects/image/v2/index.html)
- [Keystone 安装与数据库配置](https://docs.openstack.org/keystone/latest/install/keystone-install-rdo.html)
- [51CTO 原文](https://blog.51cto.com/hequan/1844084)
