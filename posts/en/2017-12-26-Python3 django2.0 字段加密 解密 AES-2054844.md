---
title: "Storing Sensitive Django Fields with AES and Fernet – Legacy Examples"
date: "2017-12-26 17:40:05"
category: "python"
source: "https://blog.51cto.com/hequan/2054844"
lang: "en"
---
> **About this post**
>
> Two legacy Django experiments illustrate AES-CBC and Fernet for recoverable business fields. Use Django’s password hashing mechanism for sign-in credentials.

> **Technical notes**
>
> The old pycrypto dependency and fixed sample keys are for historical study. Protect sensitive fields with a maintained authenticated encryption library and separate key management. `django.core.signing` checks integrity without keeping data confidential.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Business field"]
    B["Key manager"]
    C["Encryption library"]
    D["Stored ciphertext"]
    E["Authorized read"]
    F["Recovered value"]
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    B --> F
```

## Practical notes

Round-trip synthetic business fields containing Unicode, an empty string and multiple lines. Verify that the recovered values match exactly. Log only case IDs and outcomes, keeping keys, plaintext and recoverable samples out of logs.

## 1. Python 3.5 and earlier: pycrypto + AES

Installation:

```shell
pip install pycrypto
```

Code:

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

## 2. Python 3.6: cryptography + Fernet

Installation:

```shell
pip install cryptography
```

Code:

```python
from cryptography.fernet import Fernet

# key = base64.urlsafe_b64encode(os.urandom(32))  generate key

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

## References

- [Django password management](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/)
- [What Django signing protects](https://docs.djangoproject.com/en/5.2/topics/signing/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2054844)
