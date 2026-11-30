# Diagnóstico de pinentry y gpg-agent en Flatpak

Estado: **pendiente**. Necesita el paquete compilado y un Linux real o máquina virtual.

Repetir dos veces: con el gpg-agent del sistema activo, y tras `gpgconf --kill all`.
En cada una: crear una clave desde la interfaz, firmar un archivo y registrar:

```sh
flatpak run --command=sh org.kde.kleopatra -c 'gpgconf --list-dirs; gpg --version; command -v pinentry pinentry-qt'
```

| Estado | Salida | Errores textuales |
|---|---|---|
| Agente del sistema activo | | |
| Sin agente | | |

Según la evidencia:

- Falta pinentry en el sandbox: añadir el módulo `pinentry` (Qt) desde gnupg.org con sha256 verificada.
- Falla solo sin agente: cambiar `xdg-run/gnupg:ro` por `xdg-run/gnupg:create`.
- El agente del sistema no abre la ventana: documentar la causa antes de cambiar nada.
- No se reproduce: no cambiar nada.
