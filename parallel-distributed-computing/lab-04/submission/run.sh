#!/bin/sh
# Запуск усіх завдань ЛР4 у Docker (Java 21, Temurin). Виконувати з папки submission/.
mkdir -p output
docker run --rm --name lab04-run -v "$PWD":/app -w /app eclipse-temurin:21-jdk sh -c '
  rm -rf out && javac -encoding UTF-8 -d out java/*.java &&
  java -version 2> output/java_version.txt &&
  for i in 1 2 3 4; do
    case $i in 1) c=Task1Runnable;; 2) c=Task2Thread;; 3) c=Task3Sync;; 4) c=Task4Executor;; esac
    java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp out $c > output/task$i.txt 2>&1
  done; rm -rf out'
