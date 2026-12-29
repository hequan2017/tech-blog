---
title: "Django 敏感字段存储：AES 与 Fernet 历史示例"
date: "2017-12-26 17:40:05"
category: "python"
source: "https://blog.51cto.com/hequan/2054844"
---
> **内容介绍**
>
> 本文保留早期 Django 项目中使用 AES-CBC 和 Fernet 处理可恢复业务字段的两份实验记录。登录密码应使用 Django 的密码哈希机制。

> **技术备注**
>
> 旧版 pycrypto 与硬编码密钥仅用于理解历史实现。实际敏感数据应使用受维护的认证加密库和独立密钥管理。`django.core.signing` 用于验证完整性，不能提供内容保密性。

---

## 架构与流程

```mermaid
flowchart LR
    A["业务字段"]
    B["密钥管理"]
    C["受管加密库"]
    D["密文字段"]
    E["授权读取"]
    F["恢复原值"]
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    B --> F
```

## 实践要点

只用虚构业务字段做往返测试，包含中文、空字符串和多行文本，并确认解密结果与输入逐字一致。日志只记用例编号和成功状态，密钥、明文和可解密样本均不进入日志。

## 1. Python 3.5 及以前：pycrypto + AES

安装：

```shell
pip install pycrypto
```

代码：

```python
import base64
from Crypto.Cipher import AES
from Crypto import Random

BS = 16
key = "1234567890123456"
pad = lambda s: s + (BS - len(s) % BS) * chr(BS - len(s) % BS)
unpad = lambda s : s[:-ord(s[len(s)-1:])]

class AESCipher:
    def __init__(self, key):
        self.key = key

    def encrypt(self, raw):
        raw = pad(raw)
        iv = Random.new().read(AES.block_size)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        return base64.urlsafe_b64encode(iv + cipher.encrypt(raw))

    def decrypt(self, enc):
        enc = base64.urlsafe_b64decode(enc.encode('utf-8'))
        iv = enc[:BS]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(enc[BS:]))

a = AESCipher(key=key)
b = a.encrypt(raw='123456')
b1 = b.decode()
print(b1,type(b),type(b1))

c = a.decrypt(enc='N4wGyzPTnggQtUr_gyGcsxMzU136thzPIc8y3mJ2uxg=')
print(c)
```

## 2. Python 3.6 版本：cryptography + Fernet

安装：

```shell
pip install cryptography
```

代码：

```python
from cryptography.fernet import Fernet

# key = base64.urlsafe_b64encode(os.urandom(32))  生成key

def  encrypt_p(password):
        f = Fernet('Ow2Qd11KeZS_ahNOMicpWUr3nu3RjOUYa0_GEuMDlOc=')
        p1 = password.encode()
        token = f.encrypt(p1)
        p2 = token.decode()
        return   p2

def  decrypt_p(password):
        f = Fernet('Ow2Qd11KeZS_ahNOMicpWUr3nu3RjOUYa0_GEuMDlOc=')
        p1 = password.encode()
        token = f.decrypt(p1)
        p2 = token.decode()
        return p2
```

## 参考资料

- [Django 密码管理](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/)
- [Django 数据签名的用途](https://docs.djangoproject.com/en/5.2/topics/signing/)
- [51CTO 原文](https://blog.51cto.com/hequan/2054844)
