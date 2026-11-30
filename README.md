# Kleopatra para macOS y Linux

Recetas para compilar [Kleopatra](https://github.com/KDE/kleopatra) v26.08.3 como `.dmg` (macOS) y Flatpak (Linux).
Este repositorio no contiene el código de Kleopatra: GitHub Actions lo descarga al compilar, en las versiones de `versions.env`.
No es un proyecto oficial de KDE ni de GnuPG.

> **Estado (30 de noviembre de 2026): experimental.** La compilación de macOS todavía falla y no hay ningún paquete probado.
> El estado actual está en la pestaña **Actions**. No uses estos paquetes con claves reales.

## Probar en macOS

Necesitas una ejecución de **macOS (dmg)** en verde. Un paquete de una ejecución en rojo no superó las comprobaciones.

### 1. Elegir el paquete

En el Mac, abre el menú Apple > **Acerca de este Mac** y anota el procesador y la versión de macOS.

| Procesador | Artefacto |
|---|---|
| Apple M1 o posterior | `kleopatra-macos-arm64` |
| Intel | `kleopatra-macos-x86_64` |

Se compila en macOS 15, así que en versiones anteriores probablemente no abra.

### 2. Descargar

En **Actions**, abre la ejecución en verde y baja el artefacto desde la sección *Artifacts* (requiere iniciar sesión en GitHub).
Se descarga un `.zip` que contiene el `.dmg`. Quien tiene el repositorio también puede descargarlo y enviárselo a quien vaya a probar.

### 3. Instalar

1. Abre el `.dmg` y arrastra Kleopatra a **Aplicaciones**.
2. Ábrela. macOS la bloqueará porque no está notarizada por Apple.
3. Ve a **Ajustes del Sistema > Privacidad y seguridad** y pulsa **Abrir igualmente**.

Hazlo solo con un paquete compilado desde este repositorio.

### 4. Abrirla con claves de prueba

Para no tocar las claves reales del Mac, cierra Kleopatra y ábrela desde la Terminal con una carpeta de GnuPG separada:

```sh
mkdir -p ~/kleo-prueba && chmod 700 ~/kleo-prueba
GNUPGHOME="$HOME/kleo-prueba" /Applications/kleopatra.app/Contents/MacOS/kleopatra
```

Si el nombre de la app en Aplicaciones es distinto, cambia `kleopatra.app` por ese nombre.
La lista de certificados debe aparecer vacía. Si ves tus claves reales, cierra la app y anótalo como fallo.

### 5. Comprobar

| # | Pasos | Resultado esperado |
|---|---|---|
| 1 | Abrir y ejecutar la autocomprobación | Todo pasa; si algo falta, lo nombra |
| 2 | Crear un par de claves OpenPGP | Pide contraseña en una ventana y la clave aparece en la lista |
| 3 | Exportar la clave pública y la secreta, borrarla e importarlas | La clave vuelve con su identidad |
| 4 | Cifrar y firmar un archivo `prueba ñ.txt`, una carpeta y el portapapeles; descifrar y verificar | Contenido idéntico y firma válida |
| 5 | Certificar una segunda clave, revocar, añadir subclave, identidad y grupo | Cada cambio se refleja en la lista |
| 6 | Escribir una contraseña incorrecta y pulsar Cancelar | Error claro y ningún archivo de salida |
| 7 | Importar un `.p12` de prueba y firmar con él | Se importa y firma |

La lista completa, con las pruebas sobre la configuración existente, está en [docs/pruebas.md](docs/pruebas.md).

### 6. Informar

Envía: procesador, versión de macOS, número de la prueba que falló, texto exacto del error y una captura.

### Desinstalar

Borra la app y la carpeta `~/kleo-prueba`. **No borres `~/.gnupg`**: ahí están las claves reales.

## Probar en Linux

Sirve una máquina virtual con Ubuntu 24.04. Necesitas el artefacto `kleopatra-linux-x86_64`.

```sh
sudo apt update && sudo apt install -y flatpak
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user ./kleopatra-linux-x86_64.flatpak
flatpak run org.kde.kleopatra
```

El Flatpak usa `~/.gnupg` del sistema: prueba en una máquina virtual sin claves reales.
Sigue las pruebas de la tabla anterior. Si falla al pedir la contraseña, usa [docs/diagnostico-linux.md](docs/diagnostico-linux.md).

Para desinstalar: `flatpak uninstall --user org.kde.kleopatra`.

## Windows

No se compila aquí. Usa [Gpg4win](https://www.gpg4win.org/).

## Desarrollo

Pruebas locales (Python 3.11 o posterior, sin dependencias):

```sh
python -m unittest discover -s tests -t .
```

| Carpeta | Contenido |
|---|---|
| `macos/` | Compilación y verificación del `.dmg`; origen del código en [ORIGEN.md](macos/ORIGEN.md) |
| `linux/` | Descarga del original y manifiesto Flatpak |
| `patches/` | Cambios sobre Kleopatra |
| `docs/` | Instalación, pruebas, diseño y plan |

## Licencia

Kleopatra se distribuye bajo GPL. El código tomado de otros proyectos conserva su licencia, indicada en cada archivo o en `macos/ORIGEN.md`.
Cada paquete que se distribuya debe ir con este repositorio, los commits usados y los avisos de licencia.
