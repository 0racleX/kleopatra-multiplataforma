# Origen del código de macOS

Copiado de [sleep/kleopatra-mac](https://github.com/sleep/kleopatra-mac), commit `87a48020f1df4b39edd6475abbf8409763837998`
(fork de KDE/kleopatra, rama `feat/macos`, 13 commits propios; cuenta creada en junio de 2025).

| Aquí | Origen | Licencia |
|---|---|---|
| `macos/craft-blueprints/` | `packaging/macos/craft-blueprints/`, sin cambios | BSD-2-Clause y CC0-1.0, según cada archivo |
| `patches/macos/files/` | `src/macos/`, sin cambios | BSD-3-Clause y CC0-1.0 |
| `patches/macos/use_bundled_gnupg.cpp` | función e `#include` de `src/main.cpp` | GPL-2.0-or-later |
| propiedades del paquete en `macos/apply_changes.py` | `src/CMakeLists.txt` | BSD-3-Clause |

No se tomaron sus iconos, su cambio de estilo, la opción de bloc de notas ni sus instaladores publicados.

## Descargas que añaden las recetas

| Paquete | Archivo en gnupg.org/ftp/gcrypt | SHA-256 | Contraste (2026-11-30) |
|---|---|---|---|
| GnuPG 2.5.24 | `gnupg/gnupg-2.5.24.tar.bz2` | `bf149d01a2b9fcc0e4589b8ae8697d3d5c557ea48ed95a3fa55dd3b1187e6039` | gnupg.org/download/integrity_check.html |
| libgcrypt 1.12.4 | `libgcrypt/libgcrypt-1.12.4.tar.bz2` | `d77f68f48879510e79a2f65977ccc68981781ea0923e5bdffac2a193ea3d660e` | gnupg.org/download/integrity_check.html |
| libassuan 3.0.2 | `libassuan/libassuan-3.0.2.tar.bz2` | `d2931cdad266e633510f9970e1a2f346055e351bb19f9b78912475b8074c36f6` | gnupg.org/download/integrity_check.html |
| pinentry 1.3.2 | `pinentry/pinentry-1.3.2.tar.bz2` | `8e986ed88561b4da6e9efe0c54fa4ca8923035c99264df0b0464497c5fb94e9e` | igual a la receta oficial de KDE (craft-blueprints-kde, d6ec7af); gnupg.org ya lista la 1.3.3 |

## Revisión

Se leyeron los 16 archivos de `packaging/macos/` y `src/macos/`, y sus cambios a los `.cpp`, `.h`, `.rc`, `.kcfg` y `CMakeLists.txt` de `src/`.
No se vieron descargas fuera de gnupg.org y repositorios de KDE, ejecución de órdenes ajenas a la compilación ni código ofuscado.
Es una revisión de lectura: no es una auditoría ni un análisis antivirus, y no cubre Craft, las recetas oficiales ni las bibliotecas.

El port declara compilarse en Apple Silicon sobre la rama de desarrollo; aquí se aplica a v26.08.3 y también a Intel, sin probar.

La caché binaria de Craft (files.kde.org) entrega dependencias ya compiladas por KDE; esas no están fijadas por este repositorio.
