# Ejecutar desde la raíz del repo: python3 -m unittest discover -s tests -v
import os
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "back", "python", "program"))

import cifradopass as cp


class TestCifradoPass(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, "claves", "clave.key")
        os.environ["CRONTRANSFER_KEY_FILE"] = self.ruta

    def tearDown(self):
        os.environ.pop("CRONTRANSFER_KEY_FILE", None)
        self.tmp.cleanup()

    def test_genera_clave_con_permisos_600(self):
        cp.genera_clave()
        self.assertTrue(os.path.isfile(self.ruta))
        self.assertEqual(stat.S_IMODE(os.stat(self.ruta).st_mode), 0o600)

    def test_no_regenera_clave_existente(self):
        # Regresión 0.5: regenerar en cada arranque rompía el descifrado
        # de las contraseñas SSH ya guardadas en la base de datos.
        cp.genera_clave()
        cifrado = cp.encriptar_pass("secreto-de-prueba")
        cp.genera_clave()  # segundo "arranque"
        self.assertEqual(cp.desencriptar_pass(cifrado), "secreto-de-prueba")

    def test_cargar_sin_clave_da_error_claro(self):
        with self.assertRaises(FileNotFoundError):
            cp.cargar_clave()


if __name__ == "__main__":
    unittest.main()
