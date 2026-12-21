# Midnight Paradise — Español

Proyecto comunitario de traducción para una instalación de PC de Midnight Paradise (Ren'Py).

## Estado real del proyecto

**WIP — traducción parcial; NO es una traducción completa todavía.**

El material disponible hasta ahora permitió preparar una primera localización de interfaz. Los diálogos de historia, eventos, sandbox, escenas nocturnas, Elite y extras todavía necesitan extracción, traducción y pruebas. No se anuncia como completa ninguna entrega que deje textos en inglés.

## Qué contiene este repositorio

- `game/00_idioma_espanol.rpy`: selecciona español al iniciar.
- `game/tl/spanish/00_interfaz.rpy`: primera parte de la interfaz y etiquetas comunes.
- `install.ps1`: instala el parche en una copia local del juego y crea respaldo de los archivos que modifica.
- GitHub Actions: empaqueta el contenido de `game/` en un único ZIP descargable.

## Instalar el parche disponible

1. Cierra el juego.
2. Descarga el ZIP de la última ejecución de GitHub Actions (Artifacts) o de Releases cuando haya una versión publicada.
3. Descomprime el ZIP.
4. Ejecuta PowerShell en la carpeta y usa:

   ```powershell
   .\install.ps1 -GameDirectory "C:\Ruta\A\Midnight Paradise"
   ```

5. Abre el juego. Si una frase no está traducida, seguirá apareciendo en inglés.

El instalador no reemplaza archivos `.rpa` ni borra partidas guardadas.

## Cómo colaborar / aportar archivos

No subas aquí archivos originales del juego, recursos gráficos, vídeos ni archivos `.rpa` completos. Son materiales del juego y no hacen falta para distribuir los archivos de localización. Para continuar la traducción se necesitan los textos extraídos y revisados, no redistribuir el juego.

## Compatibilidad

La localización usa el formato de traducciones de Ren'Py. La compatibilidad debe comprobarse en la versión concreta del juego; este repositorio todavía no ha sido probado con todos los archivos de tu instalación.

## Aviso

Proyecto no oficial, hecho por fans. No está afiliado ni respaldado por Lewdlab. Midnight Paradise y sus recursos pertenecen a sus respectivos titulares.
