#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if bash stack stop; then
  echo "DASHJUS parado. Os dados locais foram preservados."
  exit 0
fi
if [[ -t 0 ]]; then read -r -p "Falha ao parar. Pressione Enter para fechar."; fi
exit 1
