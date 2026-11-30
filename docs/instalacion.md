# Instalación

Los paquetes salen de la pestaña **Actions** de GitHub, en la sección *Artifacts* de cada compilación.
Usa solo claves de prueba hasta completar `pruebas.md`.

## macOS

1. Elige `arm64` (Apple Silicon) o `x86_64` (Intel): menú Apple > Acerca de este Mac. Anota también la versión de macOS.
2. Abre el `.dmg` y arrastra Kleopatra a Aplicaciones.
3. La app no está notarizada. Tras el primer bloqueo, autorízala en **Ajustes del Sistema > Privacidad y seguridad > Abrir igualmente**.

Para desinstalar, borra la app. Tus claves siguen en `~/.gnupg`: **no borres esa carpeta** si tienes claves.

## Linux

```sh
flatpak install --user ./kleopatra-linux-x86_64.flatpak
flatpak run org.kde.kleopatra
```

Para desinstalar: `flatpak uninstall --user org.kde.kleopatra`.
