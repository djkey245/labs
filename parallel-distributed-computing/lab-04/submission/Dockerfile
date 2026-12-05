FROM eclipse-temurin:21-jdk
WORKDIR /app
COPY java/ java/
RUN javac -encoding UTF-8 -d out java/*.java
CMD ["java", "-cp", "out", "Task1Runnable"]
