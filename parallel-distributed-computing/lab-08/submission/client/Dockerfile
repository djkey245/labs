# Етап збірки
FROM eclipse-temurin:21-jdk AS build
WORKDIR /src
COPY Client.java .
RUN javac -d /out Client.java

# Етап виконання (лише JRE)
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /out /app
CMD ["java", "-cp", "/app", "Client"]
