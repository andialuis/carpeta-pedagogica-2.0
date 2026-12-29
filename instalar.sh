#!/usr/bin/env bash
# Instalador multiplataforma (macOS / Linux) para Carpeta Pedagógica 2.0
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== [1/4] Verificando Python 3 y Node.js ==="
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Instala Python 3.10+ primero."; exit 1; }
command -v node >/dev/null 2>&1 || { echo "ERROR: Instala Node.js 18+ primero."; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "ERROR: Instala npm primero."; exit 1; }
python3 --version
node --version

echo "=== [2/4] Configurando entorno virtual e instalando dependencias del backend ==="
python3 -m venv "$ROOT/backend/venv"
"$ROOT/backend/venv/bin/pip" install --upgrade pip
"$ROOT/backend/venv/bin/pip" install -r "$ROOT/backend/requirements.txt"

echo "=== [3/4] Preparando archivo backend/.env ==="
if [[ ! -f "$ROOT/backend/.env" && -f "$ROOT/backend/.env.example" ]]; then
  cp "$ROOT/backend/.env.example" "$ROOT/backend/.env"
  echo "Creado backend/.env desde backend/.env.example (agrega tu GEMINI_API_KEY si deseas IA)."
fi

echo "=== [4/4] Instalando dependencias del frontend ==="
(cd "$ROOT/frontend" && npm install)

echo "Instalación completada. Ejecuta ./iniciar.sh para levantar la aplicación."
