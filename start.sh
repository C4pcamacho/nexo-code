#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"
if command -v pkg >/dev/null 2>&1; then
  if ! command -v python >/dev/null 2>&1; then
    echo "Instalando Python en Termux..."
    pkg install -y python
  fi
  if ! command -v git >/dev/null 2>&1; then
    echo "Instalando Git (opcional)..."
    pkg install -y git
  fi
fi
if ! command -v python >/dev/null 2>&1; then
  echo "Python no está instalado. Instálalo y vuelve a ejecutar start.sh."
  exit 1
fi
python install.py
