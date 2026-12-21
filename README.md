# Midnight Paradise — Español

Proyecto comunitario para crear un parche de español de PC para Midnight Paradise (Ren'Py).

## Estado

**WIP — el parche completo se genera localmente desde los archivos de tu juego.**

He validado el lector de los archivos que se compartieron en esta conversación: los dos RPA principales contienen 173 scripts compilados, con **57.950 unidades de diálogo** y **709 opciones de menú**. El generador de este repositorio reconstruye los identificadores de traducción de Ren'Py y traduce esos textos sin reemplazar los archivos originales del juego.

El repositorio no contiene el juego ni sus archivos RPA. Por eso, GitHub no puede generar la traducción final por sí solo: el proceso debe leer los RPA de tu copia local.

## Generar un único ZIP en Windows

Requisitos: Python 3.9 o superior y conexión a Internet.

1. Descarga este repositorio con **Code → Download ZIP** y descomprímelo.
2. Cierra Midnight Paradise.
3. Abre PowerShell en la carpeta del repositorio.
4. Ejecuta:

   ```powershell
   .\Generar-Espanol.ps1 -GameDirectory "C:\Ruta\A\Midnight Paradise"
   ```

   También puedes ejecutar `Generar-Espanol.ps1` sin parámetros y pegar la ruta cuando la solicite.

5. El generador lee los archivos RPA/RPYC locales, traduce diálogos y menús, y crea:

   `Midnight_Paradise_Espanol.zip`

   El ZIP queda en la carpeta superior a la carpeta `game` del juego, junto a una carpeta de salida `Midnight_Paradise_Espanol`.

La primera traducción puede tardar y el servicio gratuito de traducción puede aplicar límites de uso. El archivo `translation_cache.json` guarda el progreso para poder reanudar si se interrumpe. La caché no se incluye en el ZIP final.

## Instalar el ZIP

1. Descomprime `Midnight_Paradise_Espanol.zip`.
2. Abre PowerShell en la carpeta extraída.
3. Ejecuta:

   ```powershell
   .\install.ps1 -GameDirectory "C:\Ruta\A\Midnight Paradise"
   ```

El instalador copia los archivos de idioma y crea una copia de seguridad de cualquier archivo de traducción que reemplace. No modifica archivos RPA ni partidas guardadas.

## Qué traduce

- Diálogos de los scripts compilados disponibles.
- Opciones de menú extraídas de los scripts.
- Interfaz común, teléfono, calendario y etiquetas que estén presentes en las cadenas procesadas.

Los textos dentro de imágenes o vídeos no se traducen. La traducción automática debe revisarse en contexto; nombres propios, bromas, dobles sentidos y líneas con formato especial pueden necesitar correcciones.

## Verificación sin traducir

Para contar los scripts, diálogos y menús detectados sin enviar texto al servicio externo:

```powershell
py -3 .\build_translation.py --game-directory "C:\Ruta\A\Midnight Paradise" --dry-run
```

## Privacidad y distribución

El generador procesa los RPA localmente y no los sube a GitHub. Para traducir el texto, envía fragmentos de diálogo al servicio web de Google Translate. El ZIP contiene únicamente los archivos de localización e instalador, no recursos originales del juego.

Proyecto no oficial, hecho por fans. No está afiliado ni respaldado por Lewdlab. Midnight Paradise y sus recursos pertenecen a sus respectivos titulares.
