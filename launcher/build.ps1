# Builds PacMan-Collection-HE.exe with the C# compiler that ships with Windows (.NET Framework 4).
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$out = Join-Path $here 'bin\PacMan-Collection-HE.exe'
New-Item -ItemType Directory -Force (Join-Path $here 'bin') | Out-Null
& $csc /nologo /target:winexe /optimize+ /codepage:65001 "/win32icon:$here\icon.ico" "/out:$out" `
    /r:System.Windows.Forms.dll /r:System.Drawing.dll "$here\Launcher.cs"
if ($LASTEXITCODE -ne 0) { throw "csc failed" }
Write-Host "built $out"
