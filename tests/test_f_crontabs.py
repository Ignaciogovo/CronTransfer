# Ejecutar desde la raíz del repo: python3 -m unittest discover -s tests -v
import os
import sys
import tempfile
import types
import unittest

# f_crontabs importa connect_db (que importa pymysql): sustituirlo por un
# doble para que estos tests no necesiten dependencias ni base de datos.
sys.modules.setdefault("pymysql", types.ModuleType("pymysql"))
sys.modules["pymysql"].MySQLError = Exception
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "back", "python", "program"))

import f_crontabs as cr


class TestCrontabs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, "crontab")
        os.environ["CRONTRANSFER_CRONTAB"] = self.ruta

    def tearDown(self):
        os.environ.pop("CRONTRANSFER_CRONTAB", None)
        self.tmp.cleanup()

    def test_definir_crontab_usa_envoltorio_sin_credenciales(self):
        linea = cr.DefinirCrontab({"crontab": "0 3 * * *", "log": "/log/s1.log", "id": 7})
        self.assertEqual(linea, "0 3 * * * root /usr/local/bin/crontransfer-run /log/s1.log 7\n")
        self.assertNotIn("MYSQL_PASSWORD", linea)

    def test_definir_crontab_log_nulo(self):
        linea = cr.DefinirCrontab({"crontab": "*/5 * * * *", "log": None, "id": 2})
        self.assertIn(" NULL 2\n", linea)

    def test_borrar_crontab_conserva_sistema_y_marca(self):
        with open(self.ruta, "w") as f:
            f.write("SHELL=/bin/sh\n#CronTransfer\n0 3 * * * root viejo 1\n")
        cr.borrar_Crontab()
        with open(self.ruta) as f:
            self.assertEqual(f.read(), "SHELL=/bin/sh\n#CronTransfer\n")

    def test_borrar_crontab_sin_marca_la_anade(self):
        with open(self.ruta, "w") as f:
            f.write("SHELL=/bin/sh\n")
        cr.borrar_Crontab()
        with open(self.ruta) as f:
            self.assertEqual(f.read(), "SHELL=/bin/sh\n#CronTransfer\n")

    def test_borrar_crontab_sin_archivo(self):
        cr.borrar_Crontab()
        with open(self.ruta) as f:
            self.assertEqual(f.read(), "#CronTransfer\n")


if __name__ == "__main__":
    unittest.main()
