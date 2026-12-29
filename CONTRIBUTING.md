# Guía de Contribución

Gracias por contribuir a **Carpeta Pedagógica 2.0**.

## Cómo colaborar

1. Crea un *fork* y trabaja en una rama descriptiva (`feat/...` o `fix/...`).
2. Nunca incluyas datos reales de estudiantes, archivos `.env`, tokens ni credenciales OAuth.
3. Antes de abrir tu Pull Request, ejecuta las pruebas locales:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
4. Describe claramente el cambio pedagógico o técnico y si requiere actualizar `backend/requirements.txt` o `frontend/package.json`.
