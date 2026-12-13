# Ejecutar desde la raíz del repo: python3 -m unittest discover -s tests -v
# Requiere las dependencias de back/python/requirements.txt (paramiko).
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "back", "python", "program"))

import f_SSH


class TestKnownHosts(unittest.TestCase):
    def test_ruta_por_defecto_junto_a_la_clave(self):
        os.environ.pop("CRONTRANSFER_KNOWN_HOSTS", None)
        self.assertEqual(f_SSH.ruta_known_hosts(), "/.claves/known_hosts")

    def test_ruta_configurable_por_entorno(self):
        os.environ["CRONTRANSFER_KNOWN_HOSTS"] = "/tmp/kh_prueba"
        try:
            self.assertEqual(f_SSH.ruta_known_hosts(), "/tmp/kh_prueba")
        finally:
            os.environ.pop("CRONTRANSFER_KNOWN_HOSTS", None)


if __name__ == "__main__":
    unittest.main()
