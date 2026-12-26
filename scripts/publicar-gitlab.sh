#!/usr/bin/env bash
# Publica no GitLab o estado actual de `main`, sem o histórico deste
# repositório: cada publicação é um só commit em cima da anterior.
# Não muda de branch nem faz deploy (isso é o `git push producao main`).
#
# Uso: bash scripts/publicar-gitlab.sh "Mensagem do commit"
set -euo pipefail

message="${1:?Indica a mensagem do commit}"
git remote get-url gitlab >/dev/null 2>&1 || { echo "Falta o remoto: git remote add gitlab <url>"; exit 1; }

# E-mail sem dados pessoais, só para estes commits públicos.
export GIT_AUTHOR_NAME="Milice Muhate" GIT_COMMITTER_NAME="Milice Muhate"
export GIT_AUTHOR_EMAIL="50483524+MiliceMuhate@users.noreply.github.com"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

# Se o GitLab não responder, falha aqui em vez de recomeçar o histórico.
parent=$(git ls-remote gitlab refs/heads/main | cut -f1)
if [ -n "$parent" ]; then
  git fetch -q gitlab main
  if git diff --quiet "$parent" main; then echo "Nada de novo para publicar."; exit 0; fi
  commit=$(git commit-tree "main^{tree}" -p "$parent" -m "$message")
else
  commit=$(git commit-tree "main^{tree}" -m "$message")
fi
git push gitlab "$commit:refs/heads/main"
