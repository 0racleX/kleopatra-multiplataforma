# Diseño: Kleopatra para macOS y Linux

Fecha: 2026-11-30. Estado: pendiente de aprobación.

## Intención

Tener las funciones de Kleopatra funcionando bien en macOS y Linux, además de Windows, donde ya funciona. El motivo y los usuarios finales no se han precisado.

## Objetivos

En macOS y Linux, sin usar la terminal:

1. Instalar y abrir la aplicación; la autocomprobación pasa.
2. Crear un par de claves OpenPGP.
3. Importar y exportar certificados y claves.
4. Cifrar, descifrar, firmar y verificar archivos, carpetas y portapapeles.
5. Certificar y revocar; administrar subclaves, identidades y grupos.
6. Pedir la contraseña con una ventana gráfica (pinentry).
7. S/MIME: importar un `.p12` y usarlo.

Las tarjetas inteligentes se prueban solo si hay una tarjeta disponible; si no, se declaran como no verificadas.

## Fuera de alcance

- Reescribir la aplicación o cambiar su interfaz.
- Cambios en Windows (se sigue usando Gpg4win).
- Móviles.
- Integración con el explorador de archivos (Finder, Dolphin, etc.) y con clientes de correo.
- Exportación WKD y demás funciones que dependen de Akonadi.
- Publicar en Flathub o en la App Store.

## Anti-objetivos

- Modificar código criptográfico.
- Declarar que algo funciona sin haberlo probado en un sistema real.
- Divergir del original tanto que no se puedan incorporar sus actualizaciones.

## Restricciones

- No se descarga el código de Kleopatra en el equipo del usuario.
- El usuario trabaja en Windows y no tiene Mac; una persona conocida sí. Su procesador (Apple Silicon o Intel) y versión de macOS están por confirmar.
- El usuario subirá el proyecto a GitHub más adelante. Hasta entonces nada se compila ni se verifica.
- Licencia GPL: lo que se distribuya debe ir con su código fuente y sus avisos de licencia.

## Enfoques

| Enfoque | A favor | En contra |
|---|---|---|
| Fork completo en GitHub | Cambios directos en el código | Obliga a mantener todo el historial y fusionar actualizaciones |
| **Repositorio de empaquetado (elegido)** | Solo recetas, parches y flujos de CI; GitHub descarga el original al compilar | Los parches pueden romperse al subir de versión |
| Partir de un port de Mac no oficial | Adelanta trabajo en macOS | Depende de un tercero; no cubre Linux |

El usuario eligió adaptar y reempaquetar el original. La forma concreta (repositorio de empaquetado) es una propuesta mía, porque cumple la restricción de no descargar el código.

## Diseño

```
anubis/
  versions.env            versiones fijadas de Kleopatra y dependencias
  patches/                correcciones sobre el original, una por archivo
  macos/                  receta de KDE Craft, pinentry-mac, creación del .dmg
  linux/                  manifiesto Flatpak
  .github/workflows/      macos.yml, linux.yml
  tests/                  prueba de humo y lista de comprobación manual
  docs/                   instalación y pruebas
```

- **Versión base:** la última versión estable publicada, fijada por etiqueta o commit, no `master`. Todas las dependencias también fijadas, con suma de verificación en las descargas.
- **macOS:** compilación con KDE Craft; `.dmg` para Apple Silicon e Intel con GnuPG y pinentry-mac incluidos. La app usa `~/.gnupg` existente sin sobrescribir su configuración. Los ports no oficiales se consultan como referencia; no se reutilizan sus binarios.
- **Linux:** Flatpak basado en `.flatpak-manifest.json` del original. Hay que reproducir primero y luego corregir los fallos reportados de pinentry y de gpg-agent del sistema.
- **Errores:** si falta GnuPG, pinentry o el agente, la autocomprobación debe indicarlo; la compilación falla si una descarga no coincide con su suma.

## Pruebas

- **Automáticas (CI):** compila, el paquete contiene sus dependencias, la app arranca, y un ciclo con claves desechables en un directorio temporal (crear, cifrar, descifrar, firmar, verificar) usando el GnuPG empaquetado. Esto no prueba la interfaz.
- **Manuales:** los 7 objetivos, en el Mac de la persona conocida y en un Linux real o máquina virtual. Siempre con claves de prueba.
- **Terminado** significa que la lista manual pasa en ambos sistemas.

## Firma y distribución

La primera versión de Mac va sin notarizar (firma ad hoc): quien pruebe tendrá que autorizarla en Ajustes del Sistema. La notarización requiere el Apple Developer Program (99 USD al año) y se decide después de las pruebas.

## A decidir durante la implementación

Nombres de archivos y scripts, versiones exactas, y si Craft permite compilar ambas arquitecturas en las máquinas gratuitas de GitHub.

## Riesgos

- Sin repositorio en GitHub no se puede verificar ninguna compilación.
- Las compilaciones con Craft pueden superar los límites de tiempo de CI y necesitar caché.
- Las pruebas en Mac dependen de la disponibilidad de un tercero y cubren solo su arquitectura.
