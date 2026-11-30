#!/usr/bin/env bash
# Descarga Kleopatra en el commit fijado. Uso: fetch_upstream.sh <destino>
set -euo pipefail
dest=${1:?falta el directorio de destino}
root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/versions.env"

git init -q "$dest"
git -C "$dest" fetch -q --depth 1 https://github.com/KDE/kleopatra "$KLEOPATRA_COMMIT"
git -C "$dest" checkout -q FETCH_HEAD
actual=$(git -C "$dest" rev-parse HEAD)
if [ "$actual" != "$KLEOPATRA_COMMIT" ]; then
    echo "Commit inesperado: $actual (se esperaba $KLEOPATRA_COMMIT)" >&2
    exit 1
fi
