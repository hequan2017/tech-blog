---
title: "用 goInception 审核 MySQL 语句与核对备份"
date: "2019-06-13 15:46:41"
category: "go"
source: "https://blog.51cto.com/hequan/2408482"
---
> **内容介绍**
>
> 用 Python 连接 goInception，读取 SQL 的逐条审核、执行和备份结果。

> **技术备注**
>
> 原例中的 `--execute=1` 会执行写操作，`--backup=1` 不能替代恢复验证。下方仅保留隔离环境的历史调用方式，密码已改为占位符。

---

## 架构与流程

```mermaid
flowchart LR
    A["Python 客户端"]
    B["goInception"]
    C["审核结果"]
    D["获批执行"]
    E["业务库"]
    F["备份库"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

## 实践要点

先对照输出中的 `order_id` 找到建表和插入两行，再分别核对错误级别、受影响行数与备份库。某条语句执行成功不代表整批都能恢复。用独立测试库验证回滚后表结构和数据是否符合预期。

#### 官网地址

> https://github.com/hanchuanchuan/goInception

#### 安装

```shell
git clone https://github.com/hanchuanchuan/goInception.git
cd goInception
```

#### 修改配置

- 开启备份

```shell
vim config/config.toml

[inc]

backup_host="127.0.0.1"
backup_port=3306
backup_user="backup_test"
backup_password="<TEST_PASSWORD>"
```

#### 启动

```shell
make parser
go build -o goInception tidb-server/main.go

./goInception -config=config/config.toml
```

```shell
pip install pymysql prettytable
```

#### 代码

```python
import pymysql
import prettytable as pt
tb = pt.PrettyTable()

sql = '''/*--user=review_test;--password=<TEST_PASSWORD>;--host=192.168.100.90;--check=0;--port=3306;--execute=1;--backup=1;*/
inception_magic_start;
use go;
create table t1(id int primary key,c1 int,c2 int );
insert into t1(id,c1,c2) values(1,1,1);
inception_magic_commit;'''

conn = pymysql.connect(host='127.0.0.1', user='', passwd='',
                       db='', port=4000, charset="utf8mb4")
cur = conn.cursor()
cur.execute(sql)
result = cur.fetchall()
tb.field_names = [i[0] for i in cur.description]
cur.close()
conn.close()
for row in result:
    tb.add_row(row)
print(tb)
```

#### 结果

```text
+----------+----------+-------------+----------------------+---------------+----------------------------------------------------+---------------+------------------------+------------------------+--------------+---------+-------------+
| order_id |  stage   | error_level |     stage_status     | error_message |                        sql                         | affected_rows |        sequence        |     backup_dbname      | execute_time | sqlsha1 | backup_time |
+----------+----------+-------------+----------------------+---------------+----------------------------------------------------+---------------+------------------------+------------------------+--------------+---------+-------------+
|    1     | EXECUTED |      0      | Execute Successfully |      None     |                       use go                       |       0       | 1560411582_21_00000000 |          None          |    0.000     |   None  |      0      |
|    2     | EXECUTED |      0      | Execute Successfully |      None     | create table t1(id int primary key,c1 int,c2 int ) |       0       | 1560411582_21_00000001 | 192_168_100_90_3306_go |    0.006     |   None  |      0      |
|          |          |             | Backup Successfully  |               |                                                    |               |                        |                        |              |         |             |
|    3     | EXECUTED |      0      | Execute Successfully |      None     |       insert into t1(id,c1,c2) values(1,1,1)       |       1       | 1560411582_21_00000002 | 192_168_100_90_3306_go |    0.002     |   None  |    0.004    |
|          |          |             | Backup Successfully  |               |                                                    |               |                        |                        |              |         |             |
+----------+----------+-------------+----------------------+---------------+----------------------------------------------------+---------------+------------------------+------------------------+--------------+---------+-------------+
```

## 参考资料

- [goInception 项目与使用说明](https://github.com/hanchuanchuan/goInception)
- [51CTO 原文](https://blog.51cto.com/hequan/2408482)
