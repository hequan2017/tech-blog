---
title: "Troubleshooting a Missing _config Attribute on a Python Worker"
date: "2018-01-22 13:45:49"
category: "ansible"
source: "https://blog.51cto.com/hequan/2063631"
lang: "en"
---
> **About this post**
>
> How to fix the `AttributeError: 'Worker' object has no attribute '_config'` raised when calling the Ansible API inside a Celery task: Celery's billiard process is not a standard multiprocessing.Process and lacks the `_config` attribute, while Ansible internally calls `multiprocessing.current_process()._config['semprefix']` to build semaphore names, which causes the crash. The workaround is to assign `_config` manually inside the task function.

> **Technical notes**
>
> This traceback comes from Celery 3.x, Ansible 2.4 and Python 3.6. The `_config` attribute is private. The historical workaround explains the failure, and any upgrade still needs testing with the actual worker pool.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Celery task"]
    B["billiard process"]
    C["Ansible executor"]
    D["Semaphore setup"]
    E["Missing attribute"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

Run the same read-only job in a standalone process and in a Celery worker. Compare the tracebacks and Python, billiard and Ansible versions. If only the worker path fails, isolate the executor in a separate process to avoid a lasting dependency on a private attribute patch.

Error when calling the Ansible API from Celery

```python
  File "/usr/local/lib/python3.6/multiprocessing/synchronize.py", line 117, in _make_name
    return '%s-%s' % (process.current_process()._config['semprefix'],
AttributeError: 'Worker' object has no attribute '_config'
```

How to fix it:

Add one line inside the task

```python
 from multiprocessing import current_process


@app.task
def  ansible_task():

        current_process()._config = {'semprefix': '/mp'}

        print(123)
```

## References

- [Python multiprocessing and process objects](https://docs.python.org/3/library/multiprocessing.html)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2063631)
