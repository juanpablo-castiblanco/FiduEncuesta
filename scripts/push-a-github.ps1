# Sube la rama main al remoto origin (GitHub).
# Debe ejecutarlo USTED en PowerShell: aqui Git puede pedir usuario y token.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

Write-Host "Directorio: $root" -ForegroundColor Cyan
git remote -v
Write-Host ""
Write-Host "Ejecutando: git push -u origin main" -ForegroundColor Yellow
Write-Host "Si pide contraseña, use un Personal Access Token de GitHub (no la clave de la cuenta)." -ForegroundColor Gray
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nListo. Revise: https://github.com/juanpablo-castiblanco/FiduEncuesta" -ForegroundColor Green
}
