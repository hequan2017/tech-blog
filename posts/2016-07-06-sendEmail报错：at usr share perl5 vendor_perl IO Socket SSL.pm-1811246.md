---
title: "排查 sendEmail 的 IO::Socket::SSL 报错"
date: "2016-07-06 15:52:06"
category: "zabbix"
source: "https://blog.51cto.com/hequan/1811246"
---
> **内容介绍**
>
> 本文处理 Zabbix 告警邮件脚本 sendEmail 在 CentOS 7.2 上的报错 "invalid SSL_version specified at /usr/share/perl5/vendor_perl/IO/Socket/SSL.pm":先贴完整报错(含 SSL_verify_mode 弃用警告),再引用 sendEmail 官方 FAQ 说明原因是 perl 版本差异(CentOS 7.2 自带 5.16,CentOS 6.5 为 5.10),最后给出解决办法:源码编译安装 perl 5.10.0 到 /usr/local/perl,备份并软链替换 /usr/bin/perl,降级后即可正常发信。

> **技术备注**
>
> 下文保留当时降级 Perl 的排障记录。请勿替换系统 Perl 或强制使用 SSLv3、TLS 1.0。应选用维护中的邮件客户端及 TLS 库，保留证书校验并核对服务端支持的协议。

---

## 架构与流程

```mermaid
flowchart LR
    A["Zabbix 告警"]
    B["邮件客户端"]
    C["TLS 握手"]
    D["证书或协议错误"]
    E["SMTP 回执"]
    F["收件箱"]
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
```

## 实践要点

把“TLS 握手失败”和“SMTP 已接受邮件但收件箱未收到”分开定位。先在测试邮箱验证证书链和服务器名称，再核对 SMTP 回执及投递日志，避免通过关闭证书校验来掩盖问题。

## 1. 报错现象

sendEmail 发邮件的时候,出现如下报错:

```shell
*******************************************************************
 Using the default of SSL_verify_mode of SSL_VERIFY_NONE for client
 is deprecated! Please set SSL_verify_mode to SSL_VERIFY_PEER
 together with SSL_ca_file|SSL_ca_path for verification.
 If you really don't want to verify the certificate and keep the
 connection open to Man-In-The-Middle attacks please set
 SSL_verify_mode explicitly to SSL_VERIFY_NONE in your application.
*******************************************************************
  at /usr/bin/sendEmail line 1906.
invalid SSL_version specified at /usr/share/perl5/vendor_perl/IO/Socket/SSL.pm line 415.
```

## 2. 原因:官方 FAQ 与 perl 版本差异

查阅了很多资料,在 sendEmail 官网 <http://caspian.dotconf.net/menu/Software/SendEmail/> 上找到了下面这段话:

**Q:** I get the error "invalid SSL_version specified at /System/Library/Perl/Extras/5.16/IO/Socket/SSL.pm line 332.a on my Apple. What do I do?

**A:** Here's what I got from one user. It's a workaround until I put a real fix in:

> Fixed it by using Perl v5.12 that's still on OSX Mavericks.
> (just changed sendEmail line 1 from `#!/usr/bin/perl -w` to `#!/usr/bin/perl5.12 -w`)

centos7.2 默认是 perl 的版本是 5.16,centos6.5 的是 5.10,后来把 7 的版本换成 5.10,就可以正常发邮件了。

## 3. 解决:安装 perl 5.10.0

```shell
#### perl安装
     wget http://www.cpan.org/src/5.0/perl-5.10.0.tar.gz
     tar -zxf perl-5.10.0.tar.gz
     cd perl-5.10.0
     ./configure.gnu -des -Dprefix=/usr/local/perl
     echo $?
     make
     make test
     make install
     mv /usr/bin/perl /usr/bin/perl.bak
     ln -s /usr/local/perl/bin/perl /usr/bin/perl
     perl -v
```

## 参考资料

- [RFC 8996 停用 TLS 1.0 与 1.1](https://www.rfc-editor.org/rfc/rfc8996.html)
- [51CTO 原文](https://blog.51cto.com/hequan/1811246)
