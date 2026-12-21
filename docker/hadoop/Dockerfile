FROM ubuntu:22.04

ARG HADOOP_VERSION=3.4.3

ENV DEBIAN_FRONTEND=noninteractive
ENV JAVA_HOME=/opt/java
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
ENV PATH="${PATH}:${JAVA_HOME}/bin:${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin"

# Installation des dependances
RUN apt-get update && apt-get install -y \
    openjdk-11-jdk-headless \
    python3 \
    curl \
    ca-certificates \
    procps \
    iputils-ping \
    && rm -rf /var/lib/apt/lists/*

# Configuration de Java
RUN ln -s "$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")" /opt/java

# Installation de Hadoop
RUN curl -fSL "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
    -o /tmp/hadoop.tar.gz \
    && tar -xzf /tmp/hadoop.tar.gz -C /opt \
    && mv /opt/hadoop-${HADOOP_VERSION} /opt/hadoop \
    && rm /tmp/hadoop.tar.gz

# Creation de l'utilisateur et des repertoires
RUN useradd -m -s /bin/bash hadoop \
    && mkdir -p /data/namenode /data/datanode /opt/hadoop/logs \
    && chown -R hadoop:hadoop /data /opt/hadoop

COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /home/hadoop

USER hadoop

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]

CMD ["check"]