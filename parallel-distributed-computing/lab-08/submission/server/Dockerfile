# Етап збірки
FROM eclipse-temurin:21-jdk AS build
WORKDIR /src
COPY Server.java .
RUN javac -d /out Server.java

# Етап виконання (лише JRE)
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /out /app
EXPOSE 5000
CMD ["java", "-cp", "/app", "Server"]
