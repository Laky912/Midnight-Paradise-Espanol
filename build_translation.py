#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create one Spanish Ren'Py patch from the user's local Midnight Paradise files.

Reads only local RPA/RPYC scripts; original game archives are never copied to the
patch. Texts are machine-translated through Google's public web translation endpoint.
"""

from __future__ import annotations
import argparse, collections, hashlib, io, json, pickle, re, sys, time
import urllib.parse, urllib.request, zipfile, zlib
from pathlib import Path

LANG = "spanish"
ENDPOINT = "https://translate.googleapis.com/translate_a/single"
BATCH_LIMIT = 3000
DUMMIES = {}

class Dummy:
    def __new__(cls, *args, **kwargs):
        return object.__new__(cls)
    def __setstate__(self, state):
        self._state = state

class SafeDict(dict):
    def __setstate__(self, state):
        if isinstance(state, dict):
            self.update(state)

class PyExpr(str):
    def __new__(cls, *args, **kwargs):
        return str.__new__(cls, args[0] if args and isinstance(args[0], str) else "")
    def __setstate__(self, state):
        self._state = state

def dummy(module, name):
    key = (module, name)
    if key not in DUMMIES:
        if module == "renpy.ast" and name == "PyExpr":
            DUMMIES[key] = PyExpr
        elif module == "renpy.revertable" and name == "RevertableDict":
            DUMMIES[key] = SafeDict
        else:
            DUMMIES[key] = type(name, (Dummy,), {"__module__": module})
    return DUMMIES[key]

class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module in ("builtins", "__builtin__"):
            allowed = {"list": list, "set": set, "dict": dict, "tuple": tuple,
                       "str": str, "bytes": bytes, "int": int, "long": int,
                       "unicode": str, "object": object, "bool": bool, "float": float}
            if name in allowed:
                return allowed[name]
            raise pickle.UnpicklingError("Bloqueado: " + module + "." + name)
        if module == "collections":
            if name == "defaultdict":
                return collections.defaultdict
            if name == "OrderedDict":
                return collections.OrderedDict
            raise pickle.UnpicklingError("Bloqueado: collections." + name)
        if module.startswith("renpy."):
            return dummy(module, name)
        raise pickle.UnpicklingError("Global pickle bloqueado: " + module + "." + name)

def safe_load(data):
    return SafeUnpickler(io.BytesIO(data)).load()

def parse_rpa(path):
    result = {}
    with path.open("rb") as f:
        header = f.readline().decode("ascii", "replace").strip()
        if not header.startswith("RPA-3.0 "):
            return result
        parts = header.split()
        offset, key = int(parts[1], 16), int(parts[2], 16)
        f.seek(offset)
        index = safe_load(zlib.decompress(f.read()))
        for name, chunks in index.items():
            name = str(name).replace("\\", "/").lstrip("/")
            low = name.lower()
            if not low.startswith("scripts/") or not low.endswith(".rpyc") or low.startswith("scripts/tl/"):
                continue
            pieces = []
            for chunk in chunks:
                pos, size = int(chunk[0]) ^ key, int(chunk[1]) ^ key
                prefix = chunk[2] if len(chunk) > 2 else b""
                f.seek(pos)
                data = f.read(size)
                if len(data) != size:
                    raise ValueError("Archivo truncado: " + name)
                pieces.append(prefix + data)
            result[name] = b"".join(pieces)
    return result

def decode_rpyc(data, label):
    last = None
    for offset in range(min(128, len(data))):
        try:
            decoded = zlib.decompress(data[offset:])
            if decoded.startswith(b"\x80"):
                return safe_load(decoded)
        except Exception as exc:
            last = exc
    raise ValueError(f"No se pudo leer {label}: {last}")

def st(node):
    state = getattr(node, "_state", None)
    if isinstance(state, tuple) and len(state) > 1 and isinstance(state[1], dict):
        return state[1]
    return {}

def is_node(value):
    if isinstance(value, (str, bytes, int, float, bool, type(None))):
        return False
    state = getattr(value, "_state", None)
    return isinstance(state, tuple) and len(state) > 1 and isinstance(state[1], dict)

SKIP = {"next", "name", "filename", "linenumber", "statement_start", "py", "code",
        "parsed", "parameters", "arguments", "attributes", "temporary_attributes",
        "with_", "who", "what", "identifier", "language", "alternate", "rollback",
        "translatable", "translation_relevant", "init_priority", "hide", "store",
        "expr", "condition", "layer", "atl", "imspec", "label", "global_label",
        "paired", "explicit_identifier", "interact", "who_fast"}

def iter_says(root):
    context = [None, None]  # active label and alternate label
    seen = set()
    def walk(value):
        if isinstance(value, (str, bytes, int, float, bool, type(None))):
            return
        if isinstance(value, dict):
            for child in value.values():
                yield from walk(child)
            return
        if isinstance(value, (list, tuple, set)):
            for child in value:
                yield from walk(child)
            return
        if not is_node(value) or id(value) in seen:
            return
        seen.add(id(value))
        name, state = type(value).__name__, st(value)
        if name == "Say":
            yield context[0], context[1], state
            return
        if name == "Label":
            if not state.get("hide", False):
                label = state.get("name")
                if isinstance(label, str):
                    if label.startswith("_"):
                        context[1] = label
                    else:
                        context[0], context[1] = label, None
            yield from walk(state.get("block", []))
            return
        for key, child in state.items():
            if key not in SKIP:
                yield from walk(child)
    yield from walk(root)

def quote_rpy(text):
    text = text.replace("\\", "\\\\").replace("\n", "\\n").replace('"', '\\"')
    text = re.sub(r"(?<= ) ", r"\\ ", text)
    return '"' + text + '"'

def say_code(say):
    parts = []
    who = say.get("who")
    if who:
        if not isinstance(who, str):
            return None
        parts.append(who)
    attrs = say.get("attributes")
    if attrs is not None:
        if not all(isinstance(x, str) for x in attrs):
            return None
        parts.extend(attrs)
    temp = say.get("temporary_attributes")
    if temp:
        if not all(isinstance(x, str) for x in temp):
            return None
        parts += ["@"] + list(temp)
    text = say.get("what")
    if not isinstance(text, str):
        return None
    parts.append(quote_rpy(text))
    if not say.get("interact", True):
        parts.append("nointeract")
    if say.get("explicit_identifier") and say.get("identifier"):
        parts += ["id", str(say["identifier"])]
    if say.get("arguments") is not None:
        return None
    transition = say.get("with_")
    if transition:
        if not isinstance(transition, str):
            return None
        parts += ["with", transition]
    return " ".join(parts)

def translation_units(filename, payload):
    tree = decode_rpyc(payload, filename)
    if not isinstance(tree, tuple) or len(tree) < 2:
        return []
    used, output = set(), []
    for label, alternate, say in iter_says(tree[1]):
        if not label:
            continue
        code = say_code(say)
        if code is None:
            continue
        digest = hashlib.md5((code + "\r\n").encode("utf-8")).hexdigest()[:8]
        def unique(prefix):
            base = prefix.replace(".", "_") + "_" + digest
            candidate, serial = base, 0
            while candidate in used:
                serial += 1
                candidate = f"{base}_{serial}"
            used.add(candidate)
            return candidate
        identifier = unique(label)
        if alternate is not None:
            unique(alternate)
        output.append({"id": identifier, "source": say["what"], "say": say})
    return output

def collect_scripts(folder):
    scripts = {}
    archives = sorted(folder.glob("*.rpa"), key=lambda p: (p.stat().st_size, p.name.lower()))
    for archive in archives:
        try:
            found = parse_rpa(archive)
            scripts.update(found)
            print(f"[RPA] {archive.name}: {len(found)} scripts")
        except Exception as exc:
            print(f"[AVISO] {archive.name}: {exc}")
    loose = folder / "scripts"
    if loose.is_dir():
        for file in loose.rglob("*.rpyc"):
            if "tl" not in file.parts:
                scripts["scripts/" + file.relative_to(loose).as_posix()] = file.read_bytes()
    if not scripts:
        raise FileNotFoundError("No encontré scripts .rpyc en RPA 3.0 ni en game/scripts.")
    return scripts

def menu_strings(scripts):
    found = set()
    for filename, payload in scripts.items():
        try:
            tree = decode_rpyc(payload, filename)
        except Exception:
            continue
        seen = set()
        def walk(value):
            if isinstance(value, (str, bytes, int, float, bool, type(None))):
                return
            if isinstance(value, dict):
                for child in value.values():
                    yield from walk(child)
                return
            if isinstance(value, (list, tuple, set)):
                for child in value:
                    yield from walk(child)
                return
            if not is_node(value) or id(value) in seen:
                return
            seen.add(id(value))
            state = st(value)
            if type(value).__name__ == "Menu":
                for item in state.get("items") or []:
                    if isinstance(item, (list, tuple)) and item and isinstance(item[0], str) and item[0].strip():
                        found.add(item[0])
            for key, child in state.items():
                if key != "next":
                    yield from walk(child)
        list(walk(tree))
    return sorted(found)

def resolve_game_folder(path):
    path = path.expanduser().resolve()
    if (path / "game").is_dir():
        return path / "game"
    if list(path.glob("*.rpa")) or (path / "scripts").is_dir():
        return path
    raise FileNotFoundError("Selecciona la carpeta del juego o su subcarpeta game.")

TAG_RE = re.compile(r"\{[^{}]*\}|\[[^\[\]]+\]|%\([^)]+\)[a-zA-Z]")

def protect(text):
    mapping = {}
    def repl(match):
        token = f"QZQMPPH{len(mapping):05d}QXZ"
        mapping[token] = match.group(0)
        return token
    return TAG_RE.sub(repl, text), mapping

def restore(text, mapping):
    for token, value in mapping.items():
        text = text.replace(token, value)
    return text

def google_translate(text):
    query = urllib.parse.urlencode([
        ("client", "gtx"), ("sl", "en"), ("tl", "es"), ("dt", "t"), ("q", text)
    ])
    request = urllib.request.Request(
        ENDPOINT + "?" + query,
        headers={"User-Agent": "Mozilla/5.0 MidnightParadiseSpanishPatch/1.0"},
    )
    with urllib.request.urlopen(request, timeout=40) as response:
        data = json.loads(response.read().decode("utf-8"))
    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        raise RuntimeError("Respuesta inesperada de Google Translate.")
    return "".join(part[0] for part in data[0] if isinstance(part, list) and part and isinstance(part[0], str))

def translate_batch(items):
    protected, maps = [], []
    for item in items:
        text, mapping = protect(item)
        protected.append(text)
        maps.append(mapping)
    starts = [f"QZQMPSTART{i:05d}QXZ" for i in range(len(items))]
    ends = [f"QZQMPEND{i:05d}QXZ" for i in range(len(items))]
    request_text = "\n".join(f"{starts[i]} {protected[i]} {ends[i]}" for i in range(len(items)))
    result = google_translate(request_text)
    if all(marker in result for marker in starts + ends):
        output = []
        for i in range(len(items)):
            start = result.find(starts[i])
            end = result.find(ends[i], start + len(starts[i]))
            if start < 0 or end < 0:
                break
            output.append(restore(result[start + len(starts[i]):end].strip(), maps[i]))
        if len(output) == len(items):
            return output
    output = []
    for text, mapping in zip(protected, maps):
        output.append(restore(google_translate(text), mapping))
        time.sleep(0.2)
    return output

def translate_all(texts, cache_path):
    unique = sorted({x for x in texts if isinstance(x, str) and x.strip()})
    cache = {}
    if cache_path.exists():
        try:
            loaded = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cache = {str(k): str(v) for k, v in loaded.items()}
        except Exception:
            print("[AVISO] No pude leer la caché previa.")
    pending = [x for x in unique if x not in cache]
    print(f"[TRADUCCIÓN] {len(unique)} textos únicos; {len(pending)} pendientes.")
    batch, size, done = [], 0, 0
    def flush():
        nonlocal batch, size, done
        if not batch:
            return
        for attempt in range(6):
            try:
                values = translate_batch(batch)
                if len(values) != len(batch):
                    raise RuntimeError("Cantidad de traducciones incorrecta.")
                cache.update(zip(batch, values))
                done += len(batch)
                break
            except Exception as exc:
                if attempt == 5:
                    cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
                    raise RuntimeError(f"Fallo del servicio de traducción: {exc}") from exc
                wait = min(60, 2 ** (attempt + 1))
                print(f"[AVISO] Servicio ocupado; reintento en {wait}s.")
                time.sleep(wait)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        print(f"[TRADUCCIÓN] {done}/{len(pending)} textos nuevos guardados.")
        batch, size = [], 0
        time.sleep(0.15)
    for item in pending:
        if len(item) > 2200:
            flush()
            text, mapping = protect(item)
            cache[item] = restore(google_translate(text), mapping)
            done += 1
            continue
        needed = len(item) + 40
        if batch and size + needed > BATCH_LIMIT:
            flush()
        batch.append(item)
        size += needed
    flush()
    cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return {x: cache.get(x, x) for x in unique}

def render_say(say, translated):
    parts = []
    if say.get("who"):
        parts.append(str(say["who"]))
    if say.get("attributes"):
        parts.extend(say["attributes"])
    if say.get("temporary_attributes"):
        parts.extend(["@"] + list(say["temporary_attributes"]))
    parts.append(quote_rpy(translated))
    if not say.get("interact", True):
        parts.append("nointeract")
    if say.get("with_"):
        parts.extend(["with", str(say["with_"])])
    return " ".join(parts)

def write_patch(output, scripts, translations, menus):
    game = output / "game"
    language = game / "tl" / LANG
    language.mkdir(parents=True, exist_ok=True)
    (game / "00_idioma_espanol.rpy").write_text(
        'init -1599 python:\n    config.language = "spanish"\n', encoding="utf-8"
    )
    written = 0
    for filename, payload in sorted(scripts.items()):
        units = translation_units(filename, payload)
        if not units:
            continue
        destination = language / Path(filename).with_suffix(".rpy")
        destination.parent.mkdir(parents=True, exist_ok=True)
        lines = ["# Traducción generada para Midnight Paradise.", ""]
        for unit in units:
            target = translations.get(unit["source"])
            if target is None:
                continue
            lines += [f"translate spanish {unit['id']}:", "    " + render_say(unit["say"], target), ""]
            written += 1
        destination.write_text("\n".join(lines), encoding="utf-8")
    ui = {
        "Save": "Guardar", "Load": "Cargar", "Settings": "Ajustes",
        "Gallery": "Galería", "Main Menu": "Menú principal", "About": "Acerca de",
        "Help": "Ayuda", "Quit": "Salir", "Continue": "Continuar", "Back": "Atrás",
        "Return": "Volver", "Yes": "Sí", "No": "No", "Cancel": "Cancelar",
        "Confirm": "Confirmar", "History": "Historial", "Skip": "Omitir",
        "Auto": "Automático", "Preferences": "Preferencias", "Window": "Ventana",
        "Fullscreen": "Pantalla completa", "Music": "Música", "Sound": "Sonido",
        "Volume": "Volumen", "Text Speed": "Velocidad del texto",
        "Unseen Text": "Texto no visto", "After Choices": "Después de las elecciones",
        "Transitions": "Transiciones",
    }
    if menus:
        lines = ["translate spanish strings:", ""]
        for source in menus:
            if source in ui:
                continue
            target = translations.get(source)
            if target is not None:
                lines += [f"    old {quote_rpy(source)}", f"    new {quote_rpy(target)}", ""]
        (language / "menus.rpy").write_text("\n".join(lines), encoding="utf-8")

    ui = {
        "Save": "Guardar", "Load": "Cargar", "Settings": "Ajustes",
        "Gallery": "Galería", "Main Menu": "Menú principal", "About": "Acerca de",
        "Help": "Ayuda", "Quit": "Salir", "Continue": "Continuar", "Back": "Atrás",
        "Return": "Volver", "Yes": "Sí", "No": "No", "Cancel": "Cancelar",
        "Confirm": "Confirmar", "History": "Historial", "Skip": "Omitir",
        "Auto": "Automático", "Preferences": "Preferencias", "Window": "Ventana",
        "Fullscreen": "Pantalla completa", "Music": "Música", "Sound": "Sonido",
        "Volume": "Volumen", "Text Speed": "Velocidad del texto",
        "Unseen Text": "Texto no visto", "After Choices": "Después de las elecciones",
        "Transitions": "Transiciones",
    }
    lines = ["translate spanish strings:", ""]
    for source, target in ui.items():
        lines += [f"    old {quote_rpy(source)}", f"    new {quote_rpy(target)}", ""]
    (language / "interfaz.rpy").write_text("\n".join(lines), encoding="utf-8")
    return written

def make_installer(output):
    text = r"""param(
    [Parameter(Mandatory = $true)]
    [string]$GameDirectory
)
$ErrorActionPreference = "Stop"
$SourceGame = Join-Path $PSScriptRoot "game"
$TargetGame = Join-Path $GameDirectory "game"
if (-not (Test-Path -LiteralPath $SourceGame -PathType Container)) { throw "No se encontró game en el parche." }
if (-not (Test-Path -LiteralPath $TargetGame -PathType Container)) { throw "No se encontró game en la ruta del juego." }
$BackupRoot = Join-Path $GameDirectory ("backup_espanol_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
$Files = Get-ChildItem -LiteralPath $SourceGame -File -Recurse
foreach ($File in $Files) {
    $Relative = $File.FullName.Substring($SourceGame.Length).TrimStart([char[]]"\/")
    $Destination = Join-Path $TargetGame $Relative
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Destination) | Out-Null
    if (Test-Path -LiteralPath $Destination -PathType Leaf) {
        $BackupPath = Join-Path $BackupRoot $Relative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $BackupPath) | Out-Null
        Copy-Item -LiteralPath $Destination -Destination $BackupPath -Force
    }
    Copy-Item -LiteralPath $File.FullName -Destination $Destination -Force
}
Write-Host "Parche instalado. Archivos copiados: $($Files.Count)" -ForegroundColor Green
Write-Host "No se modificaron archivos RPA ni partidas guardadas."
if (Test-Path -LiteralPath $BackupRoot) { Write-Host "Respaldo: $BackupRoot" }
"""
    (output / "install.ps1").write_text(text, encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description="Crear un único ZIP de traducción para Midnight Paradise.")
    parser.add_argument("--game-directory", required=True, help="Carpeta del juego o subcarpeta game.")
    parser.add_argument("--output", default=None, help="Carpeta de salida opcional.")
    parser.add_argument("--dry-run", action="store_true", help="Cuenta scripts, diálogos y menús sin traducir.")
    args = parser.parse_args()

    game_folder = Path(args.game_directory).expanduser().resolve()
    if (game_folder / "game").is_dir():
        game_folder = game_folder / "game"
    elif not list(game_folder.glob("*.rpa")) and not (game_folder / "scripts").is_dir():
        raise FileNotFoundError("Selecciona la carpeta raíz del juego o su subcarpeta game.")

    print("[JUEGO]", game_folder)
    scripts = collect_scripts(game_folder)
    print(f"[SCRIPTS] {len(scripts)} archivos.")
    units_by_file = {}
    texts = []
    for filename, payload in sorted(scripts.items()):
        try:
            units = translation_units(filename, payload)
        except Exception as exc:
            print(f"[AVISO] {filename}: {exc}")
            continue
        units_by_file[filename] = units
        texts.extend(unit["source"] for unit in units)
    menus = menu_strings(scripts)
    texts.extend(menus)
    dialogue_count = sum(len(value) for value in units_by_file.values())
    print(f"[DIÁLOGOS] {dialogue_count}; [MENÚS] {len(menus)}.")
    if args.dry_run:
        print("[DRY-RUN] No se tradujo ni se creó ningún archivo.")
        return 0

    output = Path(args.output).expanduser().resolve() if args.output else game_folder.parent / "Midnight_Paradise_Espanol"
    output.mkdir(parents=True, exist_ok=True)
    translations = translate_all(texts, output / "translation_cache.json")
    written = write_patch(output, scripts, translations, menus)
    make_installer(output)
    readme = """MIDNIGHT PARADISE — PARCHE DE ESPAÑOL

Este parche se generó desde los scripts de tu instalación local.
La traducción inicial es automática; puede requerir revisión de contexto.

INSTALACIÓN:
1. Cierra el juego.
2. Descomprime este ZIP.
3. Abre PowerShell en esta carpeta y ejecuta:
   .\\install.ps1 -GameDirectory "C:\\Ruta\\A\\Midnight Paradise"

El instalador hace una copia de seguridad de los archivos que reemplace.
No modifica archivos RPA ni partidas guardadas.

Los textos se envían a Google Translate para generar la traducción.
Proyecto no oficial, no afiliado a Lewdlab. No incluye archivos originales del juego.
"""
    (output / "LEEME.txt").write_text(readme, encoding="utf-8")
    zip_path = output.parent / "Midnight_Paradise_Espanol.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as archive:
        for file in output.rglob("*"):
            if file.is_file() and file.name != "translation_cache.json":
                archive.write(file, file.relative_to(output))
    print(f"[OK] Traducciones escritas: {written}")
    print(f"[ZIP] {zip_path}")
    print("[CACHE] La caché queda fuera del ZIP para permitir reanudar.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nInterrumpido; la caché permite reanudar.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as exc:
        print("[ERROR]", exc, file=sys.stderr)
        raise SystemExit(1)
