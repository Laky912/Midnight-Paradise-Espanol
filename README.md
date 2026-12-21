# Midnight Paradise — Español

Proyecto comunitario de localización al español para la versión de PC de Midnight Paradise (Ren'Py).

## Estado actual

**Traducción parcial. No es todavía una traducción completa del juego.**

El parche incluido en este repositorio traduce:

- La interfaz general de Ren'Py y los ajustes disponibles en el lote.
- Elementos del teléfono, mensajes, contactos y fondos de pantalla.
- El calendario, los días de la semana y los meses.
- Las **709 opciones de menú y decisiones** extraídas del archivo RPA disponible.

Los menús están divididos en nueve archivos `.rpy` dentro de `game/tl/spanish/`.

### Contenido pendiente

Se pudo inspeccionar un archivo `scripts(1).rpa`: contiene **165 guiones compilados y 57.609 líneas de diálogo**. Esas líneas de historia todavía no están traducidas en este parche. No se debe interpretar el conteo como texto ya traducido.

No se ha podido verificar aquí un segundo RPA, así que no se mantienen los conteos anteriores de 173 guiones y 57.950 diálogos. Tampoco se incluyen archivos originales del juego en este repositorio.

## Instalar el parche parcial

1. Descarga el repositorio con **Code → Download ZIP**.
2. Cierra Midnight Paradise.
3. Descomprime el ZIP.
4. Copia la carpeta `game` del parche dentro de la carpeta principal del juego y acepta combinar carpetas.
5. Inicia el juego. El archivo `game/00_idioma_espanol.rpy` activa el idioma español.

También puedes ejecutar `install.ps1` desde PowerShell para copiar los archivos y guardar una copia de seguridad de los archivos que se reemplacen:

```powershell
.\install.ps1 -GameDirectory "C:\Ruta\A\Midnight Paradise"
```

## Generador experimental

El repositorio conserva `build_translation.py` como herramienta experimental para extraer diálogos de los RPA/RPYC de una instalación local y generar archivos de localización. Requiere Python 3.9 o superior y conexión a Internet para enviar fragmentos de texto al servicio web de Google Translate. No forma parte del proceso automático de GitHub Actions ni se ha validado como generador de una traducción final completa.

## Limitaciones

- La historia y los diálogos narrativos siguen pendientes.
- El texto incrustado en imágenes o vídeos no se traduce.
- Las opciones y etiquetas traducidas deben probarse en contexto; algunas frases pueden requerir ajustes según la escena.
- Este proyecto no incluye recursos originales ni archivos RPA del juego.

Proyecto no oficial, hecho por fans. No está afiliado ni respaldado por Lewdlab. Midnight Paradise y sus recursos pertenecen a sus respectivos titulares.
