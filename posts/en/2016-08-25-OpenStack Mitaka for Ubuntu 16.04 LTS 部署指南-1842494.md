---
title: "OpenStack Mitaka Installation Resources for Ubuntu 16.04"
date: "2016-08-25 15:59:45"
category: "openstack"
source: "https://blog.51cto.com/hequan/1842494"
lang: "en"
---
> **About this post**
>
> This index preserves the original Ubuntu 16.04 LTS deployment guide citation for OpenStack Mitaka and adds the official release archive.

> **Technical notes**
>
> Mitaka is out of support and the original third-party link may be unavailable. Consult the archive for historical components and the installation guide for later workflows. Keep packages and configuration aligned to one release.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Mitaka release history"]
    B["Ubuntu packages"]
    C["Base services"]
    D["Identity and images"]
    E["Compute and networking"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Practical notes

When comparing old deployment guides, list the package names, configuration paths and expected outcomes for each step. A useful checkpoint shared by Ubuntu and CentOS installations is whether the Glance endpoint appears in the Keystone service catalog.

## Release and Installation Resources

The original Zybuluo guide for OpenStack Mitaka on Ubuntu 16.04 LTS was filed under `ncepuwanghui/note/389373`. The archive does not contain the full guide. Use the official references below for comparison.

## References

- [OpenStack Mitaka release archive](https://releases.openstack.org/mitaka/)
- [OpenStack installation guide](https://docs.openstack.org/install-guide/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/1842494)
