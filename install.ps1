# Installe Earth Blocks Layout dans les profils QGIS 3 (3.44) et QGIS 4 de l'utilisateur.
# Usage : powershell -ExecutionPolicy Bypass -File install.ps1
$src = Join-Path $PSScriptRoot "earthblockslayout"
foreach ($v in "QGIS3", "QGIS4") {
    $dest = Join-Path $env:APPDATA "QGIS\$v\profiles\default\python\plugins"
    New-Item -ItemType Directory -Force $dest | Out-Null
    $target = Join-Path $dest "earthblockslayout"
    if (Test-Path $target) { Remove-Item $target -Recurse -Force }
    Copy-Item $src $target -Recurse -Exclude "__pycache__"
    Write-Host "Installe dans $target"
}
Write-Host "Redemarrez QGIS puis activez 'Earth Blocks Layout' dans Extensions > Installer/Gerer les extensions."
