# Preparación al arrancar el contenedor (lo llama start.sh):
#   1. Validar la configuración (variables de entorno).
#   2. Generar la clave de cifrado solo si no existe (antes se regeneraba en
#      cada arranque y las contraseñas SSH guardadas dejaban de descifrarse).
#   3. Escribir /etc/crontransfer.env (600) para que cron tenga el entorno,
#      sin incrustar la contraseña de la BD en /etc/crontab.
#   4. Esperar a la base de datos y regenerar la sección de CronTransfer del
#      crontab desde la BD, para que recrear el contenedor no pierda la
#      programación.
# Es idempotente: ejecutarlo en cada arranque es seguro.
import os
import shlex
import sys

from cifradopass import genera_clave

VARIABLES_ENV_CRON = ("TZ", "MYSQL_HOST", "MYSQL_PORT", "MYSQL_DATABASE",
                      "MYSQL_USER", "MYSQL_PASSWORD", "CRONTRANSFER_KEY_FILE")


def escribir_env_cron(ruta="/etc/crontransfer.env"):
    lineas = []
    for nombre in VARIABLES_ENV_CRON:
        valor = os.getenv(nombre)
        if valor:
            lineas.append(f"{nombre}={shlex.quote(valor)}\n")
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, "".join(lineas).encode())
    finally:
        os.close(fd)
    os.chmod(ruta, 0o600)


def main():
    os.environ.setdefault("TZ", "Europe/Madrid")
    faltan = [n for n in ("MYSQL_USER", "MYSQL_PASSWORD") if not os.getenv(n)]
    if faltan:
        print("Faltan variables de entorno obligatorias: " + ", ".join(faltan)
              + ". Revisa el archivo .env (ver .env.example).", file=sys.stderr)
        return 1

    genera_clave()
    escribir_env_cron()

    # Import tardío: connect_db necesita el entorno ya validado.
    import f_crontabs as cr
    from connect_db import esperar_base_de_datos

    if not esperar_base_de_datos():
        print("La base de datos no responde; no se regenera el crontab.",
              file=sys.stderr)
        return 1
    cr.borrar_Crontab()
    cr.todos_crontab()
    print("CronTransfer listo: clave, entorno de cron y crontab regenerado desde la BD.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
