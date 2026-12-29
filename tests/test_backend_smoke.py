"""Smoke tests for carpeta-pedagogica-2.0 backend configuration and sanitization."""
import ast
import os
import py_compile
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_sanitize_folder_name():
    main_path = os.path.join(ROOT, "backend", "main.py")
    with open(main_path, encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src, filename=main_path)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "sanitize_folder_name":
            mod = ast.Module(body=[node], type_ignores=[])
            ns = {"re": re}
            exec(compile(mod, main_path, "exec"), ns)
            return ns["sanitize_folder_name"]
    raise AssertionError("No se encontró sanitize_folder_name en backend/main.py")


class TestCarpetaPedagogicaSmoke(unittest.TestCase):
    def test_backend_files_compile(self):
        for rel in ("backend/main.py", "backend/ai_service.py"):
            py_compile.compile(os.path.join(ROOT, rel), doraise=True)

    def test_no_invalid_gemini_3_models(self):
        for rel in (".env.example", "backend/.env.example", "backend/ai_service.py", "backend/main.py"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                txt = f.read()
            self.assertNotIn("gemini-3.5", txt, f"{rel} contiene modelo gemini-3.5 inválido")
            self.assertNotIn("gemini-3.6", txt, f"{rel} contiene modelo gemini-3.6 inválido")

    def test_sanitize_folder_name_blocks_traversal_and_invalid_chars(self):
        sanitize = load_sanitize_folder_name()
        self.assertNotIn("..", sanitize("../../etc/passwd"))
        self.assertNotIn("/", sanitize("A/B\\C"))
        self.assertNotIn("\\", sanitize("A/B\\C"))
        for ch in '<>:"|?*':
            self.assertNotIn(ch, sanitize(f"Curso{ch}Test"))
        self.assertEqual(sanitize(""), "Asignatura_Sin_Nombre")

    def test_requirements_include_all_runtime_deps(self):
        with open(os.path.join(ROOT, "backend", "requirements.txt"), encoding="utf-8") as f:
            req = f.read().lower()
        for pkg in ("requests", "google-auth-oauthlib", "google-api-python-client"):
            self.assertIn(pkg, req, f"Falta dependencia requerida en backend/requirements.txt: {pkg}")

    def test_no_hardcoded_windows_user_paths_in_backend(self):
        backend_dir = os.path.join(ROOT, "backend")
        for fn in os.listdir(backend_dir):
            if not fn.endswith(".py"):
                continue
            with open(os.path.join(backend_dir, fn), encoding="utf-8", errors="replace") as f:
                txt = f.read()
            self.assertNotIn("C:\\Users\\", txt, f"Ruta local Windows encontrada en backend/{fn}")

    def test_shell_scripts_syntax_valid(self):
        import subprocess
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
