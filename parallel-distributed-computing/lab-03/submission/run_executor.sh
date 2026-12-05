#!/bin/bash
# TCP-сервер з ExecutorService (4 потоки) і клієнт з 10 паралельними запитами; два контейнери.
cd "$(dirname "$0")"
IMG=eclipse-temurin:21-jdk
NET=pdc-lab03
docker network create $NET >/dev/null 2>&1
mkdir -p build/executor output
docker run --rm -v "$PWD/executor:/src" -v "$PWD/build/executor:/out" $IMG sh -c "javac -d /out /src/*.java" || exit 1
docker rm -f lab03-exec-server >/dev/null 2>&1
docker run -d --name lab03-exec-server --network $NET --hostname exec-server \
  -v "$PWD/build/executor:/app" $IMG java -cp /app TaskServer >/dev/null
sleep 2
docker run --rm --name lab03-exec-client --network $NET -v "$PWD/build/executor:/app" $IMG \
  java -cp /app TaskClient exec-server | tee output/executor_client.txt
docker logs lab03-exec-server > output/executor_server.txt 2>&1
docker rm -f lab03-exec-server >/dev/null
