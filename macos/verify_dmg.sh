#!/usr/bin/env bash
# Comprueba un .dmg de Kleopatra. Uso: verify_dmg.sh <dmg> <directorio de Craft>
set -euo pipefail
dmg=${1:?falta el dmg}
craft_root=${2:?falta el directorio de Craft}
repo=$(cd "$(dirname "$0")/.." && pwd)

# /tmp mantiene cortas las rutas de los sockets de GnuPG
tmp=$(mktemp -d /tmp/kleo.XXXXXX)
hdiutil attach -nobrowse -readonly -mountpoint "$tmp/mnt" "$dmg" > /dev/null
cleanup() {
    hdiutil detach "$tmp/mnt" > /dev/null 2>&1 || true
    if [ -d "$craft_root.off" ]; then mv "$craft_root.off" "$craft_root"; fi
}
trap cleanup EXIT
# una ruta con espacio y "ñ", como puede tenerla un usuario
app="$tmp/Carpeta ñ/Kleopatra.app"
mkdir -p "$tmp/Carpeta ñ"
cp -R "$tmp"/mnt/*.app "$app"
contents="$app/Contents"

for program in kleopatra gpg gpg-agent gpgsm gpgconf dirmngr pinentry-qt; do
    [ -x "$contents/MacOS/$program" ] || { echo "Falta $program en el paquete" >&2; exit 1; }
done
[ -x "$contents/bin/pinentry" ] || { echo "Contents/bin/pinentry no apunta a un programa" >&2; exit 1; }

codesign --verify --deep --strict --verbose=2 "$app"

# Nada puede depender de bibliotecas que solo existen en la máquina de compilación
bad=0
while IFS= read -r file; do
    file -b "$file" | grep -q 'Mach-O' || continue
    # la primera línea de otool es el propio nombre del archivo
    if otool -L "$file" | tail -n +2 | grep -E "$craft_root|/opt/homebrew|/usr/local/"; then
        echo "  ^ en $file" >&2
        bad=1
    fi
done < <(find "$contents" -type f)
[ "$bad" = 0 ] || exit 1

# En otro Mac no existe el árbol de compilación: se oculta para que GnuPG no pueda recurrir a él
mv "$craft_root" "$craft_root.off"

"$contents/MacOS/kleopatra" --version

export KLEOPATRA_GNUPG_ROOTDIR="$contents"
"$contents/bin/gpg" --version | tee "$tmp/gpg-version.txt"
grep -q '^gpg (GnuPG) 2\.5\.24' "$tmp/gpg-version.txt" || { echo "No es el GnuPG empaquetado esperado" >&2; exit 1; }
"$contents/bin/gpgconf" --list-dirs | (cd "$repo" && python3 -m macos.checks dirs "$contents")
python3 "$repo/tests/smoke_gpg.py" --gpg "'$contents/bin/gpg'" --workdir "$tmp"
