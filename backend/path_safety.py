"""Shared path traversal prevention helpers for Carpeta Pedagógica 2.0."""
import os
import re


def safe_segment(value: str, fallback: str = "Asignatura_Sin_Nombre") -> str:
    """Sanitize a single path segment (folder name) removing traversal and invalid characters."""
    clean = str(value or "").replace("\x00", "")
    clean = clean.replace("..", "").replace("/", " ").replace("\\", " ")
    clean = re.sub(r'[<>:"/\\|?*]', "", clean)
    clean = re.sub(r"\s+", " ", clean).strip(" .")
    return clean if clean else fallback


def safe_filename(value: str, fallback: str = "archivo") -> str:
    """Return a sanitized basename with no directory components."""
    raw = str(value or "").replace("\x00", "").replace("\\", "/")
    base = os.path.basename(raw)
    base = base.replace("..", "")
    base = re.sub(r'[<>:"/\\|?*]', "_", base).strip(" .")
    return base if base else fallback


def safe_resolve_under(base_dir: str, *parts: str) -> str:
    """Resolve parts under base_dir and raise ValueError if the path escapes base_dir."""
    base_real = os.path.realpath(base_dir)
    target_real = os.path.realpath(os.path.join(base_real, *parts))
    if target_real != base_real and not target_real.startswith(base_real + os.sep):
        raise ValueError("Ruta fuera del directorio permitido.")
    return target_real
