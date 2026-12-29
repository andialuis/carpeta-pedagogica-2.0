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


if __name__ == "__main__":
    unittest.main()
