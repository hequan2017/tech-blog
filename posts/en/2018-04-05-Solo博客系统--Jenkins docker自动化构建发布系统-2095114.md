---
title: "Automating Solo Blog Releases with Jenkins, Docker and Harbor"
date: "2018-04-05 20:24:32"
category: "kubernetes"
source: "https://blog.51cto.com/hequan/2095114"
lang: "en"
---
> **About this post**
>
> A hands-on record of building an automated build-and-release pipeline for the Solo blog system with Jenkins + Docker: a self-hosted git bare repository stores the code; the Jenkins container mounts docker.sock to build images and push them to a private Harbor registry; Poll SCM triggers the Maven build by polling every minute; and finally the Solo container is rebuilt and started on the Docker host remotely over SSH.

> **Technical notes**
>
> This pipeline dates to 2018. Mounting the host Docker socket gives build jobs extensive control over the host. Isolate build workers, scope registry credentials and check compatibility with the chosen Jenkins and Java releases.

---

## Architecture and flow

```mermaid
flowchart LR
    A["Git repository"]
    B["Jenkins polling"]
    C["Maven build"]
    D["Docker image"]
    E["Harbor registry"]
    F["Solo container"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Practical notes

Record the source commit, Jenkins build number and Harbor digest together. After deployment, match the Solo container to that digest and smoke-test the home page and a known post. Roll back to the previously verified image to avoid dependency changes during a rebuild.

## Illustrations

![Jenkins automated release environment plan, division of work across three servers](../assets/2095114/01_a2f996f35d2f81ba2ec75f4906b23bbf.jpg)
![Environment tool versions, including maven, jenkins and docker versions](../assets/2095114/02_20d586154eba556461fd88e24ecd513b.jpg)

### Deployment

#### git server

```shell
yum install git
useradd git
passwd git

su - git -c "git init --bare /home/git/solo.git"
```

#### docker

The original `:5000` lacked a hostname. Appending a second JSON object would also invalidate an existing `daemon.json`. Configure both hosts to trust the HTTPS certificate for `harbor.example.com`. Give the builder push credentials and the deployment host pull-only credentials.

#### Jenkins server

```shell
wget https://codeload.github.com/b3log/solo/zip/master
unzip master

## lets jenkins pull code without a key
ssh-keygen    -t rsa
ssh-copy-id   git@192.168.1.112

git clone git@192.168.1.112:/home/git/solo.git
cp -rf solo-master/* solo/
cd solo

 # docker server IP and listening port
vim   src/main/resources/latke.properties
# serverHost=192.168.1.111
# serverPort=80

# upload the code
git add .
git commit  -m "all"
git push origin  master
```

#### Build a base image

```shell
cat >>  Dockerfile << EOF

FROM jenkins

USER root
RUN echo '' > /etc/apt/sources.list.d/jessie-backports.list && \
    wget http://mirrors.163.com/.help/sources.list.jessie -O /etc/apt/sources.list

RUN apt-get update && apt-get install -y git libltdl-dev

EOF

docker  build   -t  jenkins:v1  .
```

#### Start jenkins

```shell
docker run -d \
--name jenkins \
-p 8080:8080 \
-v /var/jenkins_home/:/var/jenkins_home \
-v /usr/local/apache-maven-3.5.0:/usr/local/maven \
-v /usr/local/jdk1.8.0_45:/usr/local/jdk \
-v /var/run/docker.sock:/var/run/docker.sock \
-v $(which docker):/usr/bin/docker \
-v ~/.ssh:/root/.ssh \
jenkins:v1
```

#### Upload the tomcat base image to the harbor server

```dockerfile
FROM centos:7
MAINTAINER   hequan

RUN yum install unzip iproute -y

ENV JAVA_HOME /usr/local/jdk

ADD apache-tomcat-8.0.46.tar.gz /usr/local
RUN mv /usr/local/apache-tomcat-8.0.46 /usr/local/tomcat

WORKDIR /usr/local/tomcat
EXPOSE 8080
ENTRYPOINT ["./bin/catalina.sh", "run"]
```

```shell
docker  build  -t  harbor.example.com/test/tomcat:v1  .
docker  push  harbor.example.com/test/tomcat:v1
```

---

```text
Start and configure jdk, git, maven

Plugins - Advanced    https://updates.jenkins.io/update-center.json
```

```text
Configure Credentials -- (global) -- Add Credentials
SSH Username with private key
root
From the Jenkins master ~/.ssh
Configure passwordless login to the docker server: Manage Jenkins -- System settings --
SSH remote
hosts
192.168.1.111 22root(docker)
```

### Create a job

#### git

```text
git@192.168.1.112:/home/git/solo.git
```

#### Poll SCM

```text
* * * * *
```

#### Build

`clean install -Dmaven.test.skip=true`

#### Post Steps

##### Execute shell

```shell
cd "$WORKSPACE" || exit 1
cat > Dockerfile <<EOF
FROM  harbor.example.com/test/tomcat:v1

COPY  target/solo.war  /tmp/ROOT.war

RUN  rm -rf /usr/local/tomcat/webapps/*  && \
     unzip   /tmp/ROOT.war  -d  /usr/local/tomcat/webapps/ROOT  && \
     rm -f /tmp/ROOT.war

WORKDIR /usr/local/tomcat
EXPOSE 8080
ENTRYPOINT  ["./bin/catalina.sh","run"]
EOF

docker  build  -t  harbor.example.com/test/solo:v1  .
docker  push  harbor.example.com/test/solo:v1
```

##### Execute shell script on remote host  using ssh

```shell
# Verify the image first. If the name is in use, complete a planned cutover with rollback available before starting.
docker pull harbor.example.com/test/solo:v1 || exit 1
docker  run   -itd   --name solo    -p 80:8080  -v /usr/local/jdk1.8.0_45/:/usr/local/jdk  harbor.example.com/test/solo:v1
```

---

### Build

## References

- [Using Docker in Jenkins Pipelines](https://www.jenkins.io/doc/book/pipeline/docker/)
- [Original post on 51CTO](https://blog.51cto.com/hequan/2095114)
