# Midnight Paradise — Español

Proyecto comunitario de localización al español para la versión de PC de Midnight Paradise (Ren'Py).

## Estado actual

**Traducción parcial. No es todavía una traducción completa del juego.**

El repositorio contiene actualmente:

- Interfaz de Ren'Py, ajustes y pantallas comunes.
- Teléfono, mensajes, contactos, fondos de pantalla y calendario.
- **709 opciones de menú y decisiones** traducidas.
- Lotes de diálogos narrativos de Celine, Melissa y Natsuko.
- Partes de la historia principal con Kyle, Thorne y Mikey.
- Conversaciones sobre Halo, desapariciones y las consecuencias de una operación con Kyle.
- La infiltración en Harding Tower y la investigación que Connor lleva a cabo junto a Sofia.
- **118 líneas narrativas nuevas en diez tandas** sobre la vigilancia de la alcaldesa Theresa Reed y la conversación de Connor con Natsuko.
- Conversaciones de Ruby y Connor, la investigación del hospital y partes del rescate de Isabel.

Los archivos de localización están en `game/tl/spanish/`. Los nuevos lotes narrativos conservan los identificadores de traducción de Ren'Py para que se correspondan con los guiones extraídos.

### Contenido pendiente y cobertura

Se pudo inspeccionar un archivo `scripts(1).rpa`: contiene **165 guiones compilados y 57.609 unidades de diálogo**. Solo una parte de esas líneas está traducida hasta ahora. La historia completa, las rutas secundarias y muchas conversaciones siguen pendientes.

No se ha podido verificar un segundo RPA, así que no se mantienen los conteos anteriores de 173 guiones y 57.950 diálogos. Tampoco se incluyen archivos originales del juego en este repositorio.

Algunas ramas se han dejado fuera deliberadamente cuando contienen contenido sexual explícito entre familiares o el diálogo explícito de una agresión sexual. El resto de escenas narrativas no relacionadas se sigue traduciendo por lotes.

## Instalar el parche parcial

1. Descarga el ZIP desde la sección de artefactos de la última ejecución correcta de GitHub Actions, o descarga el repositorio con **Code → Download ZIP**.
2. Cierra Midnight Paradise.
3. Descomprime el ZIP.
4. Copia la carpeta `game` del parche dentro de la carpeta principal del juego y acepta combinar carpetas.
5. Inicia el juego. El archivo `game/00_idioma_espanol.rpy` activa el idioma español.

También puedes ejecutar `install.ps1` desde PowerShell para copiar los archivos y guardar una copia de seguridad de los archivos que se reemplacen:

```powershell
.\install.ps1 -GameDirectory "C:\Ruta\A\Midnight Paradise"
```

## Generación del ZIP

GitHub Actions empaqueta los archivos de localización del repositorio y publica un artefacto ZIP. Ese proceso **no extrae ni traduce automáticamente todo el juego**.

El repositorio conserva `build_translation.py` como herramienta experimental para extraer diálogos de archivos RPA/RPYC y generar localizaciones desde una instalación local. Requiere Python 3.9 o superior y conexión a Internet para enviar fragmentos al servicio web de Google Translate. No se ha validado como generador de una traducción completa.

## Limitaciones

- La historia y los diálogos narrativos siguen parcialmente en inglés.
- Algunas ramas se omiten por los límites de contenido indicados arriba.
- El texto incrustado en imágenes o vídeos no se traduce.
- Las traducciones deben probarse en contexto; nombres, bromas y expresiones pueden necesitar correcciones.
- Este proyecto no incluye recursos originales ni archivos RPA del juego.

Proyecto no oficial, hecho por fans. No está afiliado ni respaldado por Lewdlab. Midnight Paradise y sus recursos pertenecen a sus respectivos titulares.
