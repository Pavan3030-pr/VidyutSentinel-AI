FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /build
COPY backend/pom.xml .
COPY backend/src ./src
RUN mvn -B -ntp package
FROM eclipse-temurin:21-jre-jammy AS java
FROM python:3.12-slim-bookworm
COPY --from=java /opt/java/openjdk /opt/java/openjdk
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv
COPY ml-service/requirements-ml.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements-ml.txt 'fastapi>=0.115,<1' 'uvicorn>=0.34,<1'
COPY ml-service/app ./app
COPY --from=build /build/target/inspection-api-1.0.0.jar ./api.jar
COPY deploy.sh .
USER 10001:10001
EXPOSE 10000
CMD ["bash","deploy.sh"]
