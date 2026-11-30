"""Convierte el manifiesto Flatpak del original en uno con todas las versiones fijadas.

Uso: python -m linux.make_manifest <manifiesto-original.json> <salida.json>
Los parches (patches/linux/*.patch) deben copiarse junto al manifiesto de salida.
"""
import copy
import json
import sys
from pathlib import Path

from scripts.versions import load_versions

ROOT = Path(__file__).resolve().parent.parent

GIT_PINS = {
    "libkleo": "LIBKLEO_COMMIT",
    "kmbox": "KMBOX_COMMIT",
    "mimetreeparser": "MIMETREEPARSER_COMMIT",
    "kpimtextedit": "KPIMTEXTEDIT_COMMIT",
    "ktextaddons": "KTEXTADDONS_COMMIT",
}


def pin_manifest(manifest: dict, versions: dict[str, str], patches: list[str]) -> dict:
    result = copy.deepcopy(manifest)
    kleopatra = None
    for module in result["modules"]:
        # un módulo puede ser la ruta a otro archivo, que no podríamos verificar
        if not isinstance(module, dict) or "modules" in module:
            raise ValueError(f"Módulo anidado o externo no admitido: {module}")
        name = module["name"]
        if name == "kleopatra":
            kleopatra = module
            continue
        for source in module.get("sources", []):
            if not isinstance(source, dict):
                raise ValueError(f"{name}: fuente externa no admitida: {source}")
            if source["type"] == "git":
                if name not in GIT_PINS:
                    raise ValueError(f"{name}: módulo git sin commit fijado en versions.env")
                source.pop("branch", None)
                source.pop("tag", None)
                source["commit"] = versions[GIT_PINS[name]]
            elif source["type"] in ("archive", "file") and not source.get("sha256"):
                raise ValueError(f"{name}: descarga sin sha256")

    if kleopatra is None:
        raise ValueError("El manifiesto no tiene el módulo kleopatra")
    kleopatra["sources"] = [{"type": "dir", "path": "kleopatra"}] + [{"type": "patch", "path": p} for p in patches]
    kleopatra.setdefault("config-opts", []).append("-DENABLE_AKONADISUPPORT=OFF")
    return result


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    source, target = map(Path, argv)
    patches = sorted(p.name for p in (ROOT / "patches" / "linux").glob("*.patch"))
    result = pin_manifest(json.loads(source.read_text(encoding="utf-8")), load_versions(ROOT / "versions.env"), patches)
    target.write_text(json.dumps(result, indent=4) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
