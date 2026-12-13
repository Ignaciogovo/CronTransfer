# Escritura de los servicios programados en /etc/crontab.
# La base de datos es la fuente de verdad: al arrancar, inicio.py regenera
# la sección de CronTransfer entera desde la BD (todos_crontab), así que
# recrear el contenedor ya no pierde la programación.
import os
import sys

import connect_db as cdb

MARCA = "#CronTransfer"
# El comando pasa por un envoltorio que carga el entorno desde
# /etc/crontransfer.env (600); la contraseña de la BD ya no va en el crontab.
COMANDO = "/usr/local/bin/crontransfer-run"


def ruta_crontab():
    return os.getenv("CRONTRANSFER_CRONTAB", "/etc/crontab")


def DefinirCrontab(data):
    # datos: minutos horas dias meses DiasDeSemana(weekday) comando log id
    log = "NULL" if data["log"] is None else data["log"]
    return f'{data["crontab"]} root {COMANDO} {log} {data["id"]}\n'


def CrearCrontab(crontab):
    with open(ruta_crontab(), "a") as archivoCrontab:
        archivoCrontab.write(crontab)


def RealizarCrontab(id):
    db = cdb.DataBase()
    data = db.select_un_servicio(id)
    crontab = DefinirCrontab(data)
    try:
        CrearCrontab(crontab)
    except OSError as e:
        print(f"Se ha intentado realizar la escritura de crontab pero algo ha fallado: {e}")
        sys.exit(1)


def borrar_Crontab():
    """Deja el crontab solo hasta la marca #CronTransfer (inclusive).

    Si la marca no existe (contenedor nuevo), la añade al final.
    """
    ruta = ruta_crontab()
    try:
        with open(ruta) as f:
            lineas = f.readlines()
    except FileNotFoundError:
        lineas = []
    conservadas = []
    for linea in lineas:
        conservadas.append(linea)
        if MARCA in linea:
            break
    else:
        if conservadas and not conservadas[-1].endswith("\n"):
            conservadas[-1] += "\n"
        conservadas.append(MARCA + "\n")
    with open(ruta, "w") as fp:
        fp.writelines(conservadas)


# Con esta función insertamos todos los crontab almacenados en la base de datos
def todos_crontab():
    db = cdb.DataBase()
    datos = db.select_servicios()
    if datos != 0:
        for data in datos:
            crontab = DefinirCrontab(data)
            try:
                CrearCrontab(crontab)
            except OSError as e:
                print(f'Se ha intentado realizar la escritura de crontab con id: {data["id"]} pero algo ha fallado: {e}')
