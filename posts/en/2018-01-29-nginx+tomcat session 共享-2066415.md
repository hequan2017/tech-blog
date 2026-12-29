---
title: "Sharing Sessions Across Tomcat Nodes Behind NGINX"
date: "2018-01-29 15:25:46"
category: "tomcat"
source: "https://blog.51cto.com/hequan/2066415"
lang: "en"
---
> **About this post**
>
> A setup that uses nginx as a reverse proxy in front of two Tomcat instances and implements session replication through Tomcat's own Tribes cluster: configure SimpleTcpCluster/DeltaManager/McastService/NioReceiver in server.xml, add `<distributable/>` to web.xml, and finally use an nginx upstream for load balancing to verify that sessions are synchronized between the two Tomcat instances.

> **Technical notes**
>
> This example discovers cluster members by multicast and replicates sessions over TCP. DeltaManager copies changes to the other members, so measure replication traffic and latency as the cluster grows.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Same browser"]
    B["Nginx"]
    C["Tomcat A"]
    D["Tomcat B"]
    E["Session copy A"]
    F["Session copy B"]
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    E --> F
```

## Practical notes

Write a random session value on test node A, keep the browser cookie and direct the next request to B. Display both the node name and the session value. A changed node with an unchanged value rules out repeated requests to the same server.

The `NioReceiver` here receives cluster messages. Configure the HTTP connector separately.

```text
* tomcat1   192.168.10.153

* tomcat2   192.168.10.154
```

Each of the two servers uses its own address to receive replication messages.

Configure the Cluster under Engine or Host in `server.xml` and set each Receiver to its own local address.

```xml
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

```xml
<distributable/>
```

Place the element above inside `web-app` in the application’s `web.xml`. In an isolated environment use the following `index.jsp` to compare nodes and test markers without exposing real session IDs.

```jsp
<%@ page contentType="text/html; charset=UTF-8" %>
<%
    if (session.getAttribute("marker") == null) {
        session.setAttribute("marker", java.util.UUID.randomUUID().toString());
    }
%>
<p>Node: <%= request.getLocalAddr() %>:<%= request.getLocalPort() %></p>
<p>Marker: <%= session.getAttribute("marker") %></p>
```

```nginx
http {
    upstream tomcatserver {
        server 192.168.10.153:8080 weight=5;
        server 192.168.10.154:8080 weight=5;
    }
    server {
        listen 8080;
        location / {
            proxy_pass http://tomcatserver;
        }
    }
}
```

![Test page on tomcat1 showing the session ID](../assets/2066415/01_23f627c80559b900c1ba53508540897b.png)

![tomcat2 showing the same session ID](../assets/2066415/02_e58c876bd28e52ebe33ff5645e8f3129.png)

## References

- [HTTP load balancing with NGINX](https://nginx.org/en/docs/http/load_balancing.html)
- [Tomcat clustering and session replication](https://tomcat.apache.org/tomcat-9.0-doc/cluster-howto.html)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2066415)
