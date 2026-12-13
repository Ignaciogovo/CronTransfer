# CronTransfer — contenedor del programa (CLI + cron)
# Imagen fijada con soporte; antes era "ubuntu" sin fijar y el build ya no
# funcionaba (pip del sistema bloqueado por PEP 668 en Ubuntu reciente).
FROM python:3.13-slim-bookworm

LABEL maintainer="IgnacioGovantes <ignaciogovo@gmail.com>"

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Europe/Madrid \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends cron supervisor tzdata nano \
    && rm -rf /var/lib/apt/lists/*

COPY python/requirements.txt /python/requirements.txt
RUN pip install --no-cache-dir -r /python/requirements.txt
COPY python/program/ /python/program/

# /.claves guarda la clave de cifrado de contraseñas SSH: debe ser un volumen
# persistente (ver docker-compose), si se pierde las contraseñas guardadas en
# la base de datos dejan de poder descifrarse.
RUN mkdir -p /.claves /log /source /var/log/supervisor /.textos
COPY textos/ /.textos/
COPY supervisor/supervisord.conf /etc/supervisor/supervisord.conf
COPY crontransfer-run.sh /usr/local/bin/crontransfer-run
COPY start.sh /start.sh
RUN chmod +x /start.sh /usr/local/bin/crontransfer-run \
    && echo "#CronTransfer" >> /etc/crontab

# Alias de comodidad (los comandos documentados en el README)
RUN printf '%s\n' \
    'alias hi="cat /.textos/bienvenida.txt"' \
    'alias cron_insert="python3 /python/program/inputs.py"' \
    'alias cron_delete="python3 /python/program/borrado.py"' \
    'alias cron_select="python3 /python/program/consultas.py"' \
    'alias cron_daily="python3 /python/program/inputsfast.py"' \
    'alias cron_run="python3 /python/program/compartir.py a"' \
    'alias cron_stop="python3 /python/program/update_status.py stop"' \
    'alias cron_activate="python3 /python/program/update_status.py activate"' \
    'alias cron_help="cat /.textos/help.txt"' \
    >> ~/.bashrc

VOLUME ["/source"]
CMD ["/start.sh"]
