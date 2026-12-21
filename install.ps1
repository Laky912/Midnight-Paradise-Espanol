param(
    [Parameter(Mandatory = $true)]
    [string]$GameDirectory
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceGame = Join-Path $Root "game"
$TargetGame = Join-Path $GameDirectory "game"

if (-not (Test-Path -LiteralPath $SourceGame -PathType Container)) {
    throw "No se encontró la carpeta game del parche."
}
if (-not (Test-Path -LiteralPath $TargetGame -PathType Container)) {
    throw "No se encontró la carpeta game dentro de la ruta indicada."
}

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
if (Test-Path -LiteralPath $BackupRoot) {
    Write-Host "Respaldo creado en: $BackupRoot"
}
