"""Smoke and security regression tests for carpeta-pedagogica-2.0."""
import importlib.util
import os
import py_compile
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(ROOT, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from path_safety import safe_segment, safe_filename, safe_resolve_under  # noqa: E402


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestCarpetaPedagogicaSmoke(unittest.TestCase):
    def test_all_python_files_compile(self):
        checked = 0
        for base in ("backend", ".agents"):
            base_path = os.path.join(ROOT, base)
            if not os.path.isdir(base_path):
                continue
            for dirpath, dirnames, filenames in os.walk(base_path):
                dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "node_modules")]
                for fn in filenames:
                    if fn.endswith(".py"):
                        py_compile.compile(os.path.join(dirpath, fn), doraise=True)
                        checked += 1
        self.assertGreater(checked, 10)

    def test_path_safety_blocks_traversal_and_invalid_chars(self):
        self.assertNotIn("..", safe_segment("../../etc/passwd"))
        self.assertNotIn("/", safe_segment("A/B\\C"))
        self.assertNotIn("\\", safe_segment("A/B\\C"))
        for ch in '<>:"|?*':
            self.assertNotIn(ch, safe_segment(f"Curso{ch}Test"))
        self.assertEqual(safe_segment(""), "Asignatura_Sin_Nombre")

        self.assertEqual(safe_filename("../evil.zip"), "evil.zip")
        self.assertEqual(safe_filename("sub/evil.zip"), "evil.zip")
        self.assertNotIn("\x00", safe_filename("evil\x00.zip"))
        self.assertEqual(safe_filename("backup_2027.zip"), "backup_2027.zip")

        with tempfile.TemporaryDirectory() as tmp:
            ok_path = safe_resolve_under(tmp, "report.xlsx")
            self.assertTrue(ok_path.startswith(os.path.realpath(tmp)))
            with self.assertRaises(ValueError):
                safe_resolve_under(tmp, "../outside.txt")
            with self.assertRaises(ValueError):
                safe_resolve_under(tmp, "/etc/passwd")

    def test_plantilla_html_escaping(self):
        plantilla_path = os.path.join(
            ROOT,
            "backend",
            "agents",
            "AGENTES-ETAPA-4-VISUALIZAR",
            "AGENTES",
            "ucb-visualizar-datos",
            "scripts",
            "plantilla.py",
        )
        plantilla = _load_module("plantilla_test", plantilla_path)
        cfg = {
            "ancho_tablero": 1100,
            "colores": {
                "ucb": "#003366",
                "ucb2": "#0b4f8a",
                "teal": "#0f766e",
                "teal2": "#14b8a6",
                "coral": "#e11d48",
                "gold": "#d97706",
                "lav": "#7c3aed",
            },
        }
        html_out = plantilla.armar(
            cfg,
            "<script>alert(1)</script>",
            "<img src=x onerror=alert(2)>",
            ["<p>Panel</p>"],
            "<b>Pie</b>",
        )
        self.assertNotIn("<script>alert(1)</script>", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
        self.assertNotIn("<img src=x onerror=alert(2)>", html_out)
        self.assertIn("&lt;img src=x onerror=alert(2)&gt;", html_out)
        self.assertNotIn("<b>Pie</b>", html_out)
        self.assertIn("&lt;b&gt;Pie&lt;/b&gt;", html_out)

    def test_no_invalid_gemini_3_models_in_source(self):
        pat = re.compile(r"gemini-3\.")
        for base in ("backend", "frontend/src", ".agents"):
            base_path = os.path.join(ROOT, base)
            for dirpath, dirnames, filenames in os.walk(base_path):
                dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "node_modules")]
                for fn in filenames:
                    if not fn.endswith((".py", ".ts", ".tsx", ".js", ".json", ".gs", ".md")):
                        continue
                    full = os.path.join(dirpath, fn)
                    with open(full, encoding="utf-8", errors="replace") as f:
                        txt = f.read()
                    self.assertIsNone(pat.search(txt), f"Modelo gemini-3.* encontrado en {full}")

    def test_no_token_pickle_or_personal_drive_ids_or_windows_paths(self):
        forbidden = ("token.pickle", "1g2QRr1X", "1jPfFlrbsy", "1Fzz1Xdxd", "C:\\Users\\")
        for base in ("backend", "frontend/src", ".agents"):
            base_path = os.path.join(ROOT, base)
            for dirpath, dirnames, filenames in os.walk(base_path):
                dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "node_modules")]
                for fn in filenames:
                    if not fn.endswith((".py", ".ts", ".tsx", ".js", ".json", ".gs")):
                        continue
                    full = os.path.join(dirpath, fn)
                    with open(full, encoding="utf-8", errors="replace") as f:
                        txt = f.read()
                    for tok in forbidden:
                        self.assertNotIn(tok, txt, f"Patrón prohibido '{tok}' encontrado en {full}")

    def test_requirements_include_all_runtime_deps(self):
        with open(os.path.join(ROOT, "backend", "requirements.txt"), encoding="utf-8") as f:
            req = f.read().lower()
        for pkg in ("requests", "google-auth-oauthlib", "google-api-python-client", "matplotlib"):
            self.assertIn(pkg, req, f"Falta dependencia requerida en backend/requirements.txt: {pkg}")

    def test_shell_scripts_syntax_valid(self):
        for script in ("instalar.sh", "iniciar.sh"):
            path = os.path.join(ROOT, script)
            self.assertTrue(os.path.exists(path), f"Falta {script}")
            try:
                proc = subprocess.run(["bash", "-n", path], capture_output=True, text=True)
            except FileNotFoundError:
                self.skipTest("bash no disponible")
            self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
