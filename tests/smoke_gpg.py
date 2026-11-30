"""Prueba de humo de un GnuPG: claves desechables en un directorio temporal.

Uso: python smoke_gpg.py --gpg "<comando>" [--workdir DIR]
No prueba la interfaz gráfica ni pinentry.
"""
import argparse
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

USER = "humo@example.invalid"
PASSPHRASE = "correcta"
PLAIN = "prueba ñ.txt"
HOMES = ("a", "b")


class SmokeError(Exception):
    pass


def run_cycle(gpg: list[str], workdir: Path, run=subprocess.run) -> None:
    workdir = Path(workdir)
    program = Path(gpg[-1])
    gpgconf = [*gpg[:-1], str(program.with_name("gpgconf" + program.suffix))]
    # rutas relativas a workdir: así los sockets del agente quedan cortos
    for home in HOMES:
        (workdir / home).mkdir(mode=0o700)
    (workdir / PLAIN).write_bytes("contenido de prueba ñ\n".encode())

    def call(command):
        return run(command, cwd=workdir, capture_output=True, timeout=180)

    def gpg_command(home, *args, passphrase=PASSPHRASE):
        return [*gpg, "--homedir", home, "--batch", "--no-tty", "--status-fd", "1",
                "--pinentry-mode", "loopback", "--passphrase", passphrase, *args]

    def must(home, *args):
        result = call(gpg_command(home, *args))
        if result.returncode != 0:
            raise SmokeError(f"gpg {' '.join(args)} salió con {result.returncode}:\n"
                             f"{result.stderr.decode(errors='replace')}")
        return result.stdout

    def kill(home):
        call([*gpgconf, "--homedir", home, "--kill", "all"])

    try:
        must("a", "--quick-generate-key", f"Prueba Humo <{USER}>", "default", "default", "never")
        must("a", "--armor", "--output", "secreta.asc", "--export-secret-keys", USER)
        must("b", "--import", "secreta.asc")
        must("a", "--trust-model", "always", "--recipient", USER, "--local-user", USER,
             "--output", "cifrado.gpg", "--sign", "--encrypt", PLAIN)
        status = must("b", "--output", "descifrado.txt", "--decrypt", "cifrado.gpg")
        for expected in (b"DECRYPTION_OKAY", b"GOODSIG"):
            if expected not in status:
                raise SmokeError(f"Falta {expected.decode()} al descifrar")
        if (workdir / "descifrado.txt").read_bytes() != (workdir / PLAIN).read_bytes():
            raise SmokeError("El archivo descifrado no coincide con el original")

        kill("b")  # olvida la contraseña en caché
        result = call(gpg_command("b", "--output", "no-debe-existir.txt", "--decrypt", "cifrado.gpg",
                                  passphrase="incorrecta"))
        leaked = workdir / "no-debe-existir.txt"
        if result.returncode == 0:
            raise SmokeError("Se descifró con una contraseña incorrecta")
        if leaked.exists() and leaked.stat().st_size:
            raise SmokeError("La contraseña incorrecta dejó un archivo con contenido")
    finally:
        for home in HOMES:
            kill(home)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpg", required=True)
    parser.add_argument("--workdir")
    args = parser.parse_args(argv)
    try:
        with tempfile.TemporaryDirectory(dir=args.workdir, ignore_cleanup_errors=True) as tmp:
            run_cycle(shlex.split(args.gpg), Path(tmp))
    except (SmokeError, OSError, subprocess.TimeoutExpired) as error:
        print(f"FALLO: {error}", file=sys.stderr)
        return 1
    print("OK: crear, exportar, importar, cifrar, firmar, descifrar y verificar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
