# Cifrado de las contraseñas SSH guardadas en la base de datos (Fernet).
#
# La clave vive en /.claves/clave.key (volumen persistente en compose).
# IMPORTANTE: la versión 0.5 regeneraba la clave en cada arranque del
# contenedor, así que tras un reinicio las contraseñas ya guardadas no se
# podían descifrar. Ahora la clave solo se genera si no existe.
import os

from cryptography.fernet import Fernet

RUTA_CLAVE_POR_DEFECTO = "/.claves/clave.key"


def ruta_clave():
    return os.getenv("CRONTRANSFER_KEY_FILE", RUTA_CLAVE_POR_DEFECTO)


def genera_clave():
    """Genera la clave solo si no existe ya una válida. Devuelve la ruta."""
    ruta = ruta_clave()
    if os.path.isfile(ruta) and os.path.getsize(ruta) > 0:
        return ruta
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    clave = Fernet.generate_key()
    # Escritura con permisos 600 desde el principio, sin ventana legible.
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, clave)
    finally:
        os.close(fd)
    return ruta


def cargar_clave():
    ruta = ruta_clave()
    try:
        with open(ruta, "rb") as archivo_clave:
            return archivo_clave.read()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"No existe la clave de cifrado en {ruta}. "
            "¿Está montado el volumen de claves? Sin ella no se pueden "
            "descifrar las contraseñas SSH guardadas."
        ) from None


def encriptar_pass(pswd):
    f = Fernet(cargar_clave())
    return f.encrypt(pswd.encode())


def desencriptar_pass(pswd):
    f = Fernet(cargar_clave())
    return f.decrypt(pswd).decode()
