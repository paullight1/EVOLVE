FROM node:24-bookworm-slim AS web
WORKDIR /src
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run generate-pwa-assets && npm run build

FROM eclipse-temurin:21-jdk AS server
WORKDIR /src
COPY server/ ./
RUN chmod +x gradlew && ./gradlew --no-daemon assemble

FROM eclipse-temurin:21-jre
WORKDIR /opt/traccar
COPY --from=server /src/target/ ./
COPY server/schema/ ./schema/
COPY server/templates/ ./templates/
COPY --from=web /src/build/ ./web/
COPY web/src/resources/l10n/ ./translations/
COPY deployment/traccar.xml ./conf/traccar.xml
RUN mkdir -p data logs media
EXPOSE 8082 5055/tcp
ENTRYPOINT ["java", "-jar", "tracker-server.jar", "conf/traccar.xml"]
