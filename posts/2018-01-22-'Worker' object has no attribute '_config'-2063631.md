---
title: "排查 Python 多进程中的 Worker 缺少 _config 属性错误"
date: "2018-01-22 13:45:49"
category: "ansible"
source: "https://blog.51cto.com/hequan/2063631"
---
> **内容介绍**
>
> 在 Celery 任务里调用 Ansible API 时报 `AttributeError: 'Worker' object has no attribute '_config'` 的解决方法：这是因为 Celery 的 billiard 进程不是标准 multiprocessing.Process，缺少 `_config` 属性，而 Ansible 内部用 `multiprocessing.current_process()._config['semprefix']` 生成信号量名导致崩溃。规避方式是在任务函数里手动给 `_config` 赋值。

> **技术备注**
>
> 这份报错来自 Celery 3.x、Ansible 2.4 和 Python 3.6 的旧环境。`_config` 属于私有实现，文末补丁只用于解释当时的故障，升级后仍需在实际使用的进程池中复测。

---

## 架构与流程

```mermaid
flowchart LR
    A["Celery 任务"]
    B["billiard 进程"]
    C["Ansible 执行器"]
    D["信号量初始化"]
    E["缺少私有属性"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## 实践要点

将同一个只读任务分别放在独立进程和 Celery worker 中运行，对照完整堆栈及 Python、billiard、Ansible 版本。若仅 worker 路径失败，可把执行器隔离到独立进程，避免长期依赖私有属性补丁。

celery  调用 ansible api 报错

```python
  File "/usr/local/lib/python3.6/multiprocessing/synchronize.py", line 117, in _make_name
    return '%s-%s' % (process.current_process()._config['semprefix'],
AttributeError: 'Worker' object has no attribute '_config'
```

处理方法：

在任务里面加一句

```python
 from multiprocessing import current_process


@app.task
def  ansible_task():

        current_process()._config = {'semprefix': '/mp'}

        print(123)
```

## 参考资料

- [Python 多进程与进程对象](https://docs.python.org/3/library/multiprocessing.html)
- [51CTO 原文](https://blog.51cto.com/hequan/2063631)
