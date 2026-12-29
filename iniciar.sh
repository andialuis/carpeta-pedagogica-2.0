#!/usr/bin/env bash
# Arranque multiplataforma (macOS / Linux) para Carpeta Pedagógica 2.0
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "Deteniendo servicios..."
  [[ -n "$BACKEND_PID" ]] && kill "$BACKEND_PID" 2>/dev/null || true
  [[ -n "$FRONTEND_PID" ]] && kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

if [[ ! -x "$ROOT/backend/venv/bin/uvicorn" ]]; then
  echo "ERROR: No se encontró backend/venv/bin/uvicorn. Ejecuta ./instalar.sh primero."
  exit 1
fi

echo "=== Iniciando Backend FastAPI (http://127.0.0.1:8000) ==="
(cd "$ROOT/backend" && ./venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000 --reload) &
BACKEND_PID=$!

echo "=== Iniciando Frontend Next.js (http://localhost:3001) ==="
(cd "$ROOT/frontend" && npm run dev -- -p 3001) &
FRONTEND_PID=$!

echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3001"
echo "Pulsa Ctrl+C para detener ambos servicios."
wait
