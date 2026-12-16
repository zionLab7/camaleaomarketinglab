#!/bin/sh
# Run inside the checkout. The login belongs only to the editorial service.
set -eu
cd "$(dirname "$0")/.."
docker compose exec -T editorial codex --version
docker compose exec -T editorial test -w /home/cml/.codex
if docker compose exec -T editorial codex login status 2>&1 | grep -q 'Logged in using ChatGPT'; then
    echo 'Já existe uma sessão ChatGPT. Ela foi preservada.'
else
    echo 'Use o link oficial e o código temporário exibidos a seguir. Não compartilhe o código.'
    docker compose exec editorial codex login --device-auth
    docker compose exec -T editorial codex login status
fi
echo 'Após conferir a marca e o calendário, defina CML_CODEX_ENABLED=true no .env.'
echo 'Recrie o executor com docker compose up -d --no-deps editorial.'
