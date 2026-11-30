# Kleopatra para macOS y Linux: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Producir un Flatpak para Linux y un `.dmg` para macOS (arm64 e Intel) de Kleopatra v26.08.3.

**Architecture:** Repositorio de empaquetado: GitHub Actions descarga el original en un commit fijado, aplica `patches/` y compila. La lógica propia son scripts de Python probados en local.

**Tech Stack:** Python 3.11+ (solo biblioteca estándar, `unittest`), flatpak-builder, KDE Craft, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-30-kleopatra-multiplataforma-design.md`

## Global Constraints

- Base: etiqueta `v26.08.3`, nunca `master`. Todo origen con commit fijado o sha256; una suma que no coincide detiene la compilación.
- No se descarga código de Kleopatra ni de sus dependencias en el equipo del usuario (`git ls-remote` solo consulta referencias).
- No se modifica código criptográfico. Cada corrección es un archivo en `patches/`.
- Nunca sobrescribir la configuración existente en `~/.gnupg`.
- Las pruebas usan claves desechables en un directorio temporal.
- GPL: cada paquete va acompañado de este repositorio, los commits usados y los avisos de licencia.
- Nada se declara funcionando sin haberlo probado en un sistema real.
- No se sube nada a GitHub; lo hace el usuario.

## Cambio respecto al diseño (requiere aprobación)

El diseño pide pinentry-mac. No se encontró receta de Craft para pinentry-mac ni para GnuPG en el repositorio oficial de recetas. El port `sleep/kleopatra-mac` (GPL) tiene recetas propias de GnuPG 2.5 y **pinentry-qt**. Este plan usa pinentry-qt y adapta esas recetas, revisadas y fijadas por commit.

## Review Focus

1. Usuario con `gpg-agent.conf` propio: debe quedar idéntico (Tarea 6).
2. Rutas con espacios y caracteres como `ñ`: cifrar y descifrar funciona (Tarea 3).
3. Contraseña incorrecta: error, sin archivo de salida con contenido (Tarea 3).
4. Linux sin gpg-agent en ejecución en el sistema: las operaciones funcionan o la autocomprobación lo explica (Tarea 5).
5. Mac con otro GnuPG instalado (Homebrew, GPG Suite): la app usa el suyo y sigue funcionando (Tarea 6).

---

### Task 1: Base del repositorio y versiones fijadas

**Files:** Create `versions.env`, `scripts/versions.py`, `tests/test_versions.py`, `.gitignore`, `README.md`

**Interfaces:** Produces `load_versions(path: Path) -> dict[str, str]`; lanza `ValueError` si una clave `*_COMMIT` no son 40 hex, una `*_SHA256` no son 64 hex, o falta una clave de `REQUIRED`.

`REQUIRED`: `KLEOPATRA_TAG`, `KLEOPATRA_COMMIT`, `LIBKLEO_COMMIT`, `MIMETREEPARSER_COMMIT`, `KMBOX_COMMIT`, `KPIMTEXTEDIT_COMMIT`, `KTEXTADDONS_COMMIT`, `CRAFT_COMMIT`, `CRAFT_BOOTSTRAP_SHA256`, `BLUEPRINTS_COMMIT`, `MAC_OVERLAY_COMMIT`.

- [ ] **Step 1:** `git init -b main`.
- [ ] **Step 2:** Escribir pruebas: `test_rejects_short_commit` (`assertRaises(ValueError)` con `LIBKLEO_COMMIT=abc`), `test_rejects_missing_key`, `test_repo_file_is_valid` (`KLEOPATRA_TAG == "v26.08.3"`).
- [ ] **Step 3:** `python -m unittest discover tests -v` → FAIL.
- [ ] **Step 4:** Implementar `load_versions` (líneas `CLAVE=valor`, `#` comenta).
- [ ] **Step 5:** Llenar `versions.env`. Conocidos: `KLEOPATRA_COMMIT=0dc08188fa62188391e6495e4a14c7cd710fea35`, `LIBKLEO_COMMIT=38089cf4dd1d7443235b0968bc787cca6f7f170e`, `MIMETREEPARSER_COMMIT=fa0abb8251a1fc76f95148066b14dc7d391549bc`, `KMBOX_COMMIT=3ada5ede4e58fff6c91c91fdf492b105e2db2576`. Comprobar esos cuatro y obtener el resto con `git ls-remote <url> <ref>` (si la etiqueta es anotada, usar la línea `^{}`):
  - kpimtextedit: `https://invent.kde.org/pim/kpimtextedit`, `v26.08.3`
  - ktextaddons: `https://invent.kde.org/libraries/ktextaddons`, rama `1.9`
  - Craft: `https://github.com/KDE/craft`, `master`
  - recetas: `https://github.com/KDE/craft-blueprints-kde`, `master`
  - overlay: `https://github.com/sleep/kleopatra-mac`, `feat/macos`
  - sha256: de `https://raw.githubusercontent.com/KDE/craft/<CRAFT_COMMIT>/setup/CraftBootstrap.py`, calculada en memoria.
- [ ] **Step 6:** Pruebas → PASS. README con propósito, licencia GPL y estado "no compilado". Commit `chore: base del repositorio y versiones fijadas`.

### Task 2: Manifiesto Flatpak fijado

**Files:** Create `linux/make_manifest.py`, `tests/test_make_manifest.py`

**Interfaces:**
- Consumes: `load_versions`.
- Produces: `pin_manifest(manifest: dict, versions: dict[str,str], patches: list[str]) -> dict`; CLI `make_manifest.py <upstream.json> <out.json>`.

El manifiesto original se toma del commit fijado en CI, así sus sumas no se copian a mano.

- [ ] **Step 1:** Pruebas con un manifiesto mínimo en el propio test:
  - `test_git_modules_pinned`: `libkleo`, `kmbox`, `mimetreeparser`, `kpimtextedit`, `ktextaddons` quedan con `commit` igual a su clave y sin `branch`.
  - `test_unknown_git_module_fails`: un módulo git sin clave lanza `ValueError`.
  - `test_unverified_archive_fails`: fuente `archive` sin `sha256` lanza `ValueError`.
  - `test_kleopatra_source`: el módulo `kleopatra` usa fuente `dir` con `path` `kleopatra`, seguida de una fuente `patch` por cada elemento de `patches`, en orden; `config-opts` contiene `-DENABLE_AKONADISUPPORT=OFF`.
  - `test_input_not_mutated`.
- [ ] **Step 2:** Ejecutar → FAIL.
- [ ] **Step 3:** Implementar. Los parches de Linux son `patches/linux/*.patch`.
- [ ] **Step 4:** Ejecutar → PASS. Commit `feat: manifiesto flatpak con versiones fijadas`.

### Task 3: Prueba de humo criptográfica

**Files:** Create `tests/smoke_gpg.py`, `tests/test_smoke_gpg.py`

**Interfaces:** Produces `run_cycle(gpg: list[str], workdir: Path) -> None` (lanza `SmokeError`); CLI `smoke_gpg.py --gpg "<comando>" [--workdir DIR]`, código de salida 0 o 1.

Ciclo, con `--homedir`, `--batch`, `--pinentry-mode loopback`: crear clave con contraseña → exportar e importar en un segundo homedir → cifrar y firmar el archivo `prueba ñ.txt` → descifrar y verificar → comparar bytes → descifrar con contraseña incorrecta (borrando antes la caché con `gpgconf --kill gpg-agent`) debe fallar sin salida con contenido → matar los agentes al terminar.

- [ ] **Step 1:** Pruebas con un ejecutor falso inyectado: `test_nonzero_exit_raises_smoke_error`; `test_wrong_passphrase_success_is_failure`; `test_never_uses_default_homedir` (todo comando lleva `--homedir` dentro de `workdir`).
- [ ] **Step 2:** FAIL → implementar → PASS.
- [ ] **Step 3:** Si hay un `gpg` local, ejecutar el CLI y anotar el resultado; si no, queda para CI.
- [ ] **Step 4:** Commit `test: prueba de humo de GnuPG`.

### Task 4: CI de Linux

**Files:** Create `.github/workflows/linux.yml`, `linux/fetch_upstream.sh`

**Interfaces:** Consumes Tareas 1–3. Produces `fetch_upstream.sh <destino>` (clona `https://github.com/KDE/kleopatra`, hace checkout de `KLEOPATRA_COMMIT` y comprueba `git rev-parse HEAD`); artefacto `kleopatra-linux-x86_64.flatpak`.

- [ ] **Step 1:** Workflow en `ubuntu-24.04`, en `push` y `workflow_dispatch`: pruebas unitarias → instalar `flatpak flatpak-builder` → remoto flathub → fuente en `build/kleopatra`, parches copiados a `build/` → generar `build/manifest.json` → `flatpak-builder --user --install-deps-from=flathub --repo=build/repo build/out build/manifest.json` → `flatpak build-bundle` → instalar el paquete.
- [ ] **Step 2:** Comprobaciones: `flatpak run org.kde.kleopatra --version` bajo `xvfb-run` sale con 0; copiar `smoke_gpg.py` a un directorio temporal compartido y ejecutarlo con el Python y `gpg` del sandbox (`flatpak run --filesystem=<dir> --command=python3`). Subir artefacto e incluir `versions.env`.
- [ ] **Step 3:** Revisar sintaxis con `actionlint` si está disponible. Commit `ci: compilar flatpak`.

La verificación real ocurre en la Tarea 7.

### Task 5: pinentry y gpg-agent en Flatpak

Requiere el paquete de la Tarea 4 compilado y un Linux real o máquina virtual.

**Files:** Create `docs/diagnostico-linux.md`; según resultado, modificar `linux/make_manifest.py` y su prueba.

- [ ] **Step 1:** Reproducir en dos estados (con agente del sistema activo y tras `gpgconf --kill all`): crear clave desde la interfaz y firmar. Registrar `gpgconf --list-dirs`, `gpg --version` y `command -v pinentry pinentry-qt` dentro del sandbox, y los errores textuales.
- [ ] **Step 2:** Elegir según la evidencia:
  - Falta pinentry en el sandbox → añadir módulo `pinentry` con interfaz Qt, desde gnupg.org con sha256 verificada contra su firma publicada.
  - Falla solo sin agente del sistema → el montaje `xdg-run/gnupg:ro` impide crear el socket; cambiarlo a `xdg-run/gnupg:create`.
  - El agente del sistema no puede abrir la ventana → documentar la causa exacta y proponer la corrección antes de aplicarla.
  - No se reproduce → no cambiar nada.
- [ ] **Step 3:** Por cada cambio, primero una prueba en `test_make_manifest.py` que lo exija; FAIL → implementar → PASS.
- [ ] **Step 4:** Repetir ambos estados y anotar resultados. Commit `fix: pinentry en flatpak`.

### Task 6: macOS con Craft y lista de comprobación

**Files:** Create `macos/build.sh`, `macos/craft-blueprints/` (copiado del overlay en `MAC_OVERLAY_COMMIT`), `macos/ORIGEN.md`, `.github/workflows/macos.yml`, `docs/instalacion.md`, `docs/pruebas.md`

**Interfaces:** Consumes Tareas 1 y 3. Produces `build.sh <craft_root>`; artefactos `kleopatra-macos-arm64.dmg` y `kleopatra-macos-x86_64.dmg`.

- [ ] **Step 1:** Leer en línea `packaging/macos/` y `src/macos/` del overlay. Traer solo lo necesario; las partes que modifican Kleopatra van a `patches/macos/`. En `ORIGEN.md` anotar commit, autoría, licencia y cada URL y suma de GnuPG, libgcrypt, libassuan y pinentry-qt; toda URL debe ser de gnupg.org. Detenerse y avisar si alguna receta hace algo distinto de compilar y empaquetar.
- [ ] **Step 2:** `build.sh` (`set -euo pipefail`): bajar `CraftBootstrap.py` de `CRAFT_COMMIT`, verificar sha256, ejecutar `--prefix <craft_root>`, cargar `craftenv.sh`, fijar las recetas en `BLUEPRINTS_COMMIT`, registrar el overlay en `[Blueprints] Locations` de `etc/CraftSettings.ini`, compilar `kde/pim/kleopatra` en `v26.08.3` con `ENABLE_AKONADISUPPORT=OFF`, y `craft --package`. Comprobar con `craft --help` las opciones para ejecución sin preguntas antes de fijarlas.
- [ ] **Step 3:** Workflow con matriz `macos-15` y `macos-15-intel`, caché de las descargas de Craft, límite 350 minutos. Comprobaciones: montar el `.dmg`; existen `gpg`, `gpg-agent`, `gpgsm`, `dirmngr`, `pinentry-qt`; `codesign --verify --deep` pasa con firma ad hoc; `Kleopatra --version` sale con 0; `smoke_gpg.py` pasa con el `gpg` empaquetado; `otool -L` no apunta a rutas de `<craft_root>` ni de Homebrew.
- [ ] **Step 4:** `docs/instalacion.md`: autorizar la app sin notarizar y cómo desinstalar. `docs/pruebas.md`: los 7 objetivos del diseño con pasos y resultado esperado, más: suma de `gpg-agent.conf` igual antes y después; repetir con otro GnuPG instalado; tarjeta inteligente "no verificada" si no hay. Pedir procesador y versión de macOS.
- [ ] **Step 5:** Commit `ci: compilar dmg de macOS`.

### Task 7: Primera compilación y pruebas reales

Requiere que el usuario suba el repositorio a GitHub (público para usar Actions gratis).

- [ ] **Step 1:** Ejecutar ambos workflows. Corregir cada fallo desde su registro (superpowers:systematic-debugging), un commit por causa.
- [ ] **Step 2:** Si Craft supera el tiempo o el disco en alguna arquitectura, informar con el registro y acordar alternativa.
- [ ] **Step 3:** Pasar `docs/pruebas.md` en Linux (incluida la Tarea 5) y en el Mac de la persona conocida.
- [ ] **Step 4:** Registrar resultados por sistema y arquitectura en README, marcando lo no probado. Commit `docs: resultados de pruebas`.
