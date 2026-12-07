# Downloads the official mGBA 0.10.5 Windows build into emu\ (used for testing and bundled in the release).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root 'emu'; New-Item -ItemType Directory -Force $dir | Out-Null
$archive = Join-Path $dir 'mgba.7z'
Invoke-WebRequest 'https://github.com/mgba-emu/mgba/releases/download/0.10.5/mGBA-0.10.5-win64.7z' -OutFile $archive
& 'C:\Program Files\7-Zip\7z.exe' x -y "-o$dir" $archive | Out-Null
Write-Host "mGBA extracted to $dir"
