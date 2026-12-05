#!/bin/bash
# Java RMI у двох контейнерах однієї docker-мережі (тільки Docker, JDK у системі не потрібен).
cd "$(dirname "$0")"
IMG=eclipse-temurin:21-jdk
NET=pdc-lab03
docker network create $NET >/dev/null 2>&1
mkdir -p build/rmi output
docker run --rm -v "$PWD/rmi:/src" -v "$PWD/build/rmi:/out" $IMG sh -c "javac -d /out /src/*.java" || exit 1
docker rm -f lab03-rmi-server >/dev/null 2>&1
docker run -d --name lab03-rmi-server --network $NET --hostname rmi-server \
  -v "$PWD/build/rmi:/app" $IMG java -Djava.rmi.server.hostname=rmi-server -cp /app CalculatorServer >/dev/null
sleep 3
docker run --rm --name lab03-rmi-client --network $NET -v "$PWD/build/rmi:/app" $IMG \
  java -cp /app CalculatorClient rmi-server | tee output/rmi_client.txt
docker logs lab03-rmi-server > output/rmi_server.txt 2>&1
docker rm -f lab03-rmi-server >/dev/null
