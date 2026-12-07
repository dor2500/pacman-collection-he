# Full build: Hebrew ROM -> IPS patch -> launcher -> dist folder + release zip.
# usage: .\build.ps1 -Rom "C:\path\Pac-Man Collection (USA).gba"
param([Parameter(Mandatory = $true)][string]$Rom)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path emu\mGBA-0.10.5-win64\mGBA.exe)) { & .\tools\get_mgba.ps1 }
if (-not (Test-Path data\mania_font.bin)) { python tools\dump_mania_font.py $Rom }
New-Item -ItemType Directory -Force out, patch | Out-Null
python tools\build.py $Rom out\pacman-collection-he.gba
python tools\make_ips.py $Rom out\pacman-collection-he.gba patch\pacman-collection-he.ips
& .\launcher\build.ps1
python tools\package.py --with-rom out\pacman-collection-he.gba
