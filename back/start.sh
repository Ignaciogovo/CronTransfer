#!/bin/bash
# Arranque: preparar clave de cifrado, entorno para cron y crontab desde la
# base de datos; si algo de eso falla, salir con error (el contenedor se
# reinicia) en vez de quedarse corriendo a medias.
set -e
python3 /python/program/inicio.py
exec supervisord -c /etc/supervisor/supervisord.conf
