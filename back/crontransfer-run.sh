#!/bin/sh
# Envoltorio que usa cron: carga el entorno (credenciales de la BD) desde un
# archivo con permisos 600 escrito por inicio.py, en vez de incrustar la
# contraseña en /etc/crontab como hacía la versión 0.5.
set -a
[ -f /etc/crontransfer.env ] && . /etc/crontransfer.env
set +a
exec python3 /python/program/compartir.py "$@"
