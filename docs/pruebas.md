# Lista de comprobación manual

Datos: sistema y versión ______ · procesador ______ · paquete (fecha) ______

Usa claves de prueba. Si tienes claves reales, haz antes una copia de `~/.gnupg`.

Antes de abrir la app, si existe `~/.gnupg/gpg-agent.conf`, anota su suma: `shasum -a 256 ~/.gnupg/gpg-agent.conf` (Linux: `sha256sum`).

| # | Pasos | Resultado esperado | ¿Pasa? |
|---|---|---|---|
| 1 | Instalar, abrir y ejecutar la autocomprobación | Abre y todas las comprobaciones pasan; si algo falta, lo nombra | |
| 2 | Crear un par de claves OpenPGP | Pide contraseña en una ventana y la clave aparece en la lista | |
| 3 | Exportar la clave pública y la secreta, borrarla e importarlas | La clave vuelve con su identidad | |
| 4 | Cifrar y firmar un archivo `prueba ñ.txt`, una carpeta y el portapapeles; descifrar y verificar | Contenido idéntico y firma válida | |
| 5 | Crear una segunda clave y certificarla; revocar la certificación; añadir subclave, identidad y grupo | Cada cambio se refleja en la lista | |
| 6 | Firmar tras reiniciar; probar una contraseña incorrecta; pulsar Cancelar | Aparece la ventana; error claro; no queda archivo de salida | |
| 7 | Importar un `.p12` de prueba y firmar con él (S/MIME) | Se importa y firma | |
| 8 | Repetir la suma de `gpg-agent.conf` | Idéntica | |
| 9 | Mac con otro GnuPG instalado (Homebrew o GPG Suite): repetir 2 y 4 | Funciona; anota cualquier aviso sobre la versión del agente | |
| 10 | Tarjeta inteligente, solo si tienes una | Si no, anotar "no verificada" | |

Al fallar algo, anota el paso, el texto exacto del error y una captura.
