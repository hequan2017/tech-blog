---
title: "NGINX 与 Tomcat 集群的会话共享"
date: "2018-01-29 15:25:46"
category: "tomcat"
source: "https://blog.51cto.com/hequan/2066415"
---
> **内容介绍**
>
> 用 nginx 反向代理两台 Tomcat 并通过 Tomcat 自身的 Tribes 集群实现 Session 复制的方案：server.xml 配置 SimpleTcpCluster/DeltaManager/McastService/NioReceiver，web.xml 加 `<distributable/>`，最后用 nginx upstream 做负载均衡验证 session 在两台 Tomcat 间同步。

> **技术备注**
>
> 示例通过组播发现集群成员，通过 TCP 复制会话。DeltaManager 会向其他成员复制变更，节点数增加时应测量复制流量与时延。

---

## 架构与流程

```mermaid
flowchart LR
    A["同一浏览器"]
    B["Nginx"]
    C["Tomcat A"]
    D["Tomcat B"]
    E["会话副本 A"]
    F["会话副本 B"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    E --> F
```

## 实践要点

在测试节点 A 写入一个随机会话值，保留浏览器 Cookie，再让下一次请求由节点 B 处理。页面同时显示节点名和会话值，只有节点改变而值保留，才能排除请求一直落到同一节点的情况。

示例中的 `NioReceiver` 负责接收集群消息，HTTP 连接器另行配置。

```shell
* tomcat1   192.168.10.153

* tomcat2   192.168.10.154
```

以下配置中，两台服务器各自使用本机地址接收复制消息。

```html
##添加如下内容，         注意更换   address="192.168.10.154"  为本机IP
vim /usr/local/tomcat/conf/server.xml

<Cluster className="org.apache.catalina.ha.tcp.SimpleTcpCluster"
                 channelSendOptions="8">

          <Manager className="org.apache.catalina.ha.session.DeltaManager"
                   expireSessionsOnShutdown="false"
                   notifyListenersOnReplication="true"/>

          <Channel className="org.apache.catalina.tribes.group.GroupChannel">
            <Membership className="org.apache.catalina.tribes.membership.McastService"
                        address="228.0.0.4"
                        port="45564"
                        frequency="500"
                        dropTime="3000"/>
            <Receiver className="org.apache.catalina.tribes.transport.nio.NioReceiver"
                      address="192.168.10.154"
                      port="4000"
                      autoBind="100"
                      selectorTimeout="5000"
                      maxThreads="6"/>

            <Sender className="org.apache.catalina.tribes.transport.ReplicationTransmitter">
              <Transport className="org.apache.catalina.tribes.transport.nio.PooledParallelSender"/>
            </Sender>
            <Interceptor className="org.apache.catalina.tribes.group.interceptors.TcpFailureDetector"/>
            <Interceptor className="org.apache.catalina.tribes.group.interceptors.MessageDispatchInterceptor"/>
          </Channel>

          <Valve className="org.apache.catalina.ha.tcp.ReplicationValve"
                 filter=""/>
          <Valve className="org.apache.catalina.ha.session.JvmRouteBinderValve"/>

          <Deployer className="org.apache.catalina.ha.deploy.FarmWarDeployer"
                    tempDir="/tmp/war-temp/"
                    deployDir="/tmp/war-deploy/"
                    watchDir="/tmp/war-listen/"
                    watchEnabled="false"/>

          <ClusterListener className="org.apache.catalina.ha.session.ClusterSessionListener"/>
        </Cluster>
```

```html
##  修改 web文件，在</web-app>  上面  添加一行内容
vim /usr/local/tomcat/webapps/ROOT/WEB-INF/web.xml

<distributable/>
vim      index.jsp
<%@ page contentType="text/html; charset=GBK" %>
<%@ page import="java.util.*" %>
<html>
    <head>
        <title>Cluster App Test</title>
    </head>
    <body>
    Server Info: <%  out.println(request.getLocalAddr() + " : " + request.getLocalPort()+"<br/>");%>
    <%
    out.println("<br/> ID " + session.getId()+"<br/>");   // 如果有新的 Session 属性设置
    String dataName = request.getParameter("dataName");
        if (dataName != null && dataName.length() > 0) {
            String dataValue = request.getParameter("dataValue");
            session.setAttribute(dataName, dataValue);
        }
     %>
     </body>
</html>
```

```shell
##配置 nginx负责均衡，进行测试

        upstream tomcatserver {

        server 192.168.10.153:8080 weight=5;
        server  192.168.10.154:8080  weight=5;

        }

        location    / {

            proxy_pass http://tomcatserver;  #来自jsp请求交给tomcat处理
        }
```

![tomcat1 节点测试页显示会话 ID](assets/2066415/01_23f627c80559b900c1ba53508540897b.png)

![tomcat2 节点显示相同会话 ID](assets/2066415/02_e58c876bd28e52ebe33ff5645e8f3129.png)

## 参考资料

- [NGINX HTTP 负载均衡](https://nginx.org/en/docs/http/load_balancing.html)
- [Tomcat 集群与会话复制](https://tomcat.apache.org/tomcat-9.0-doc/cluster-howto.html)
- [51CTO 原文](https://blog.51cto.com/hequan/2066415)
