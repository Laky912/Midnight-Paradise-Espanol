param(
    [string]$GameDirectory
)

$ErrorActionPreference = "Stop"
$Builder = Join-Path $PSScriptRoot "build_translation.py"

if (-not (Test-Path -LiteralPath $Builder -PathType Leaf)) {
    throw "No se encontró build_translation.py junto a este archivo."
}

if ([string]::IsNullOrWhiteSpace($GameDirectory)) {
    $GameDirectory = Read-Host "Pega la ruta de la carpeta principal de Midnight Paradise"
}

if (-not (Test-Path -LiteralPath $GameDirectory -PathType Container)) {
    throw "La carpeta indicada no existe: $GameDirectory"
}

$PyLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($PyLauncher) {
    & $PyLauncher.Source -3 $Builder --game-directory $GameDirectory
    exit $LASTEXITCODE
}

$Python = Get-Command python -ErrorAction Stop
& $Python.Source $Builder --game-directory $GameDirectory
exit $LASTEXITCODE
