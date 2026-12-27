# CronTransfer — base de datos (MySQL 8.4 LTS, fijada)
# Las credenciales ya no van en la imagen: las aporta docker-compose desde
# el archivo .env (ver .env.example en la raíz del repo).
FROM mysql:8.4

LABEL maintainer="IgnacioGovantes <ignaciogovo@gmail.com>"

ENV MYSQL_DATABASE=CronTransfer \
    TZ=Europe/Madrid

COPY init.sql /docker-entrypoint-initdb.d/init.sql
