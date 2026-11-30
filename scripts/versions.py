"""Lee y valida versions.env, la lista de versiones fijadas."""
import re
from pathlib import Path

REQUIRED = (
    "KLEOPATRA_TAG",
    "KLEOPATRA_COMMIT",
    "LIBKLEO_COMMIT",
    "MIMETREEPARSER_COMMIT",
    "KMBOX_COMMIT",
    "KPIMTEXTEDIT_COMMIT",
    "KTEXTADDONS_COMMIT",
    "CRAFT_COMMIT",
    "CRAFT_BOOTSTRAP_SHA256",
    "BLUEPRINTS_COMMIT",
    "MAC_OVERLAY_COMMIT",
)

_LENGTHS = {"_COMMIT": 40, "_SHA256": 64}


def load_versions(path: Path) -> dict[str, str]:
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise ValueError(f"Línea sin '=': {line}")
        values[key] = value

    missing = [key for key in REQUIRED if not values.get(key)]
    if missing:
        raise ValueError(f"Faltan claves: {', '.join(missing)}")
    for key, value in values.items():
        for suffix, length in _LENGTHS.items():
            if key.endswith(suffix) and not re.fullmatch(f"[0-9a-f]{{{length}}}", value):
                raise ValueError(f"{key} debe tener {length} caracteres hexadecimales")
    return values
