#!/bin/sh
# Запуск усіх завдань ЛР6 у Docker (Java 21). Виконувати з папки submission/.
set -e
cd "$(dirname "$0")"
mkdir -p output out
D="docker run --rm -v $PWD:/app -w /app eclipse-temurin:21-jdk"
$D sh -c 'javac -encoding UTF-8 -d out java/*.java && java -version 2>&1 | head -1' > output/build.txt 2>&1
cat output/build.txt
$D java -cp out Task1Deadlock deadlock > output/task1_deadlock.txt 2>&1 || true
$D java -cp out Task1Deadlock ordered  > output/task1_ordered.txt 2>&1
$D java -cp out SharedResource         > output/task2_counter.txt 2>&1
$D java -cp out Task2Lock              > output/task2_lock.txt 2>&1
$D java -cp out Task3Semaphore         > output/task3_semaphore.txt 2>&1
$D java -cp out Task4TimeoutLock       > output/task4_timeout.txt 2>&1
tail -n +1 output/task*.txt
