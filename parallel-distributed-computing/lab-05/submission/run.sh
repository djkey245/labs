#!/usr/bin/env bash
# Запуск усіх завдань ЛР5 у Docker (JDK 21). Виконувати з папки submission/.
set -e
cd "$(dirname "$0")"
IMG=eclipse-temurin:21-jdk
JOPTS="-Xmx1500m"
mkdir -p output build
run() { docker run --rm --name "lab05-$1" -v "$PWD":/app -w /app $IMG "${@:2}"; }
run javac javac -encoding UTF-8 -d build java/*.java
run task1 java $JOPTS -cp build Task1Decomposition | tee output/task1.txt
run task2 java $JOPTS -cp build QuickSorts | tee output/task2.txt
run task3 java $JOPTS -cp build Task3Pattern | tee output/task3.txt
run task4 java $JOPTS -cp build Task4Benchmark | tee output/task4.txt
../../.venv/bin/python plot.py
