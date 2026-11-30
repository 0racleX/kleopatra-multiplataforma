"""Comprobaciones de la compilación de macOS.

Uso: python -m macos.checks head <repositorio> <commit>
     gpgconf --list-dirs | python -m macos.checks dirs <Contents>
"""
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote


def check_head(repo: Path, commit: str) -> None:
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                          check=True, capture_output=True, text=True).stdout.strip()
    if head != commit:
        raise ValueError(f"{repo} está en {head} y debía estar en {commit}")


def check_dirs(listing: str, contents: str) -> None:
    """Los programas y datos de GnuPG deben estar dentro del paquete."""
    dirs = dict(line.split(":", 1) for line in listing.splitlines() if ":" in line)
    root = os.path.realpath(contents)
    for name in ("bindir", "libexecdir", "datadir"):
        if name not in dirs:
            raise ValueError(f"gpgconf no informó {name}")
        path = os.path.realpath(unquote(dirs[name]))
        if not path.startswith(root + os.sep):
            raise ValueError(f"{name} apunta fuera del paquete: {path}")


if __name__ == "__main__":
    try:
        if sys.argv[1:2] == ["head"] and len(sys.argv) == 4:
            check_head(Path(sys.argv[2]), sys.argv[3])
        elif sys.argv[1:2] == ["dirs"] and len(sys.argv) == 3:
            check_dirs(sys.stdin.buffer.read().decode("utf-8"), sys.argv[2])
        else:
            sys.exit(__doc__)
    except ValueError as error:
        sys.exit(f"FALLO: {error}")
