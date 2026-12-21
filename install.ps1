param(
    [Parameter(Mandatory = $true)]
    [string]$GameDirectory
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$sourceGame = Join-Path $root "game"
$targetGame = Join-Path $GameDirectory "game"

if (-not (Test-Path -LiteralPath $sourceGame -PathType Container)) {
    throw "No se encontró la carpeta 'game' del parche junto a install.ps1."
}
if (-not (Test-Path -LiteralPath $targetGame -PathType Container)) {
    throw "No se encontró '$targetGame'. Selecciona la carpeta raíz de Midnight Paradise."
}

$files = @(
    "00_idioma_espanol.rpy",
    "tl\spanish\00_interfaz.rpy"
)

$backupRoot = Join-Path $GameDirectory ("backup_espanol_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
$copied = 0

foreach ($relative in $files) {
    $source = Join-Path $sourceGame $relative
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        Write-Warning "No se encontró el archivo del parche: $relative"
        continue
    }

    $destination = Join-Path $targetGame $relative
    $destinationDirectory = Split-Path -Parent $destination
    New-Item -ItemType Directory -Force -Path $destinationDirectory | Out-Null

    if (Test-Path -LiteralPath $destination -PathType Leaf) {
        $backupPath = Join-Path $backupRoot $relative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backupPath) | Out-Null
        Copy-Item -LiteralPath $destination -Destination $backupPath -Force
    }

    Copy-Item -LiteralPath $source -Destination $destination -Force
    Write-Host "Instalado: $relative" -ForegroundColor Green
    $copied++
}

if ($copied -eq 0) {
    throw "No se instaló ningún archivo. Comprueba que descargaste el paquete correcto."
}

Write-Host ""
Write-Host "Instalación terminada. Se copiaron $copied archivo(s)." -ForegroundColor Green
Write-Host "No se modificaron archivos RPA ni partidas guardadas."
if (Test-Path -LiteralPath $backupRoot) {
    Write-Host "Respaldo de archivos anteriores: $backupRoot"
}
Write-Host "Nota: esta versión del proyecto es parcial; los textos aún no traducidos aparecerán en inglés."
