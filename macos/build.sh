#!/usr/bin/env bash
# Compila Kleopatra para macOS con KDE Craft. Uso: build.sh <directorio de Craft vacío>
# Deja el resultado en <craft>/tmp/*.dmg. Compatible con el bash 3.2 de macOS.
set -euo pipefail
craft_root=${1:?falta el directorio de Craft}
repo=$(cd "$(dirname "$0")/.." && pwd)
. "$repo/versions.env"

work=$(mktemp -d)

# 1. Craft en el commit fijado, con el instalador verificado
git init -q "$work/craft"
git -C "$work/craft" fetch -q --depth 1 https://github.com/KDE/craft "$CRAFT_COMMIT"
git -C "$work/craft" checkout -q FETCH_HEAD
echo "$CRAFT_BOOTSTRAP_SHA256  $work/craft/setup/CraftBootstrap.py" | shasum -a 256 -c -
python3 "$work/craft/setup/CraftBootstrap.py" --prefix "$craft_root" --localDev "$work/craft" --use-defaults

# craftenv.sh no admite el modo estricto
set +eu
. "$craft_root/craft/craftenv.sh"
set -eu

# 2. Recetas oficiales en el commit fijado, más las nuestras
blueprints="$craft_root/etc/blueprints/locations/craft-blueprints-kde"
if [ ! -d "$blueprints/.git" ]; then
    echo "No se encontraron las recetas como repositorio git en $blueprints" >&2
    exit 1
fi
git -C "$blueprints" fetch -q --depth 1 origin "$BLUEPRINTS_COMMIT"
git -C "$blueprints" checkout -q "$BLUEPRINTS_COMMIT"

OVERLAY="$repo/macos/craft-blueprints" SETTINGS="$craft_root/etc/CraftSettings.ini" python3 - <<'PY'
import configparser, os
path = os.environ["SETTINGS"]
settings = configparser.ConfigParser(interpolation=None)
settings.optionxform = str
settings.read(path, encoding="utf-8")
for section in ("Blueprints", "BlueprintVersions"):
    if not settings.has_section(section):
        settings.add_section(section)
settings["Blueprints"]["Locations"] = os.environ["OVERLAY"]
settings["BlueprintVersions"]["EnableDailyUpdates"] = "False"
with open(path, "w", encoding="utf-8") as file:
    settings.write(file)
PY

# 3. Código de Kleopatra con los cambios de macOS
bash "$repo/linux/fetch_upstream.sh" "$work/kleopatra"
(cd "$repo" && python3 -m macos.apply_changes "$work/kleopatra")
craft --set srcDir="$work/kleopatra" kde/pim/kleopatra

# 4. Compilar. Los paquetes con receta propia se construyen sin la caché binaria,
#    que podría entregar la variante oficial sin nuestros ajustes.
craft --install-deps kde/pim/kleopatra
for package in libs/gcrypt libs/assuan2 libs/pinentry libs/gnupg kde/pim/mimetreeparser kde/pim/kleopatra; do
    craft --no-cache "$package"
done
craft --package kde/pim/kleopatra
craft --print-installed > "$craft_root/tmp/paquetes-instalados.txt"
