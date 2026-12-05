#!/bin/bash
# Spark: компіляція в temurin-21 (--release 11) з jars зі Spark-образу, запуск через spark-submit в apache/spark:3.5.3.
# Jars лежать у ../src/spark-jars (витягнуті з образу: docker create + docker cp), не здаються.
cd "$(dirname "$0")"
JARS="$PWD/../src/spark-jars"
if [ ! -d "$JARS" ]; then
  docker create --name lab03-sparkjars apache/spark:3.5.3 >/dev/null
  docker cp lab03-sparkjars:/opt/spark/jars "$JARS"; docker rm lab03-sparkjars >/dev/null
fi
mkdir -p build/spark output
docker run --rm -v "$PWD/spark:/src" -v "$PWD/build/spark:/out" -v "$JARS:/jars:ro" eclipse-temurin:21-jdk \
  javac -proc:none --release 11 -cp "/jars/*" -d /out /src/SparkSum.java || exit 1
docker run --rm -v "$PWD/build/spark:/out" eclipse-temurin:21-jdk sh -c "cd /out && jar cf sparksum.jar *.class"
jar_dir="$PWD/build/spark"
docker run --rm --name lab03-spark -v "$jar_dir:/app" apache/spark:3.5.3 \
  /opt/spark/bin/spark-submit --master 'local[*]' --class SparkSum \
  /app/sparksum.jar 2>&1 \
  | grep -v -E " INFO | WARN |^Setting default|^Using Spark|^WARNING" | tee output/spark.txt
