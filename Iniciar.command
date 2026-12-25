#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if ! docker info >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1; then
  echo "Abra o Docker com Compose v2 e tente novamente."
elif bash stack; then
  url=http://127.0.0.1:8080
  echo "DASHJUS disponível em $url"
  if [[ $(uname) == Darwin ]]; then
    open "$url" && exit 0
  else
    xdg-open "$url" && exit 0
  fi
  echo "Abra o endereço acima no navegador."
else
  echo "Falha ao iniciar. Confira a conexão e as portas 8080 e 55433."
fi
if [[ -t 0 ]]; then read -r -p "Pressione Enter para fechar."; fi
exit 1
