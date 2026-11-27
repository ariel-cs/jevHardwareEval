param(
    [string]$JevVersion = $env:JEV_VERSION,
    [string]$Asset = "jev-windows-x86_64.zip"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

if (-not $JevVersion -or $JevVersion -eq "tbd") {
    Write-Error "defina JEV_VERSION com a versão fixada em setup/VERSIONS.md"
    exit 2
}

$Bin = Join-Path $Root "bin"
New-Item -ItemType Directory -Force -Path $Bin | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Root "model") | Out-Null

$Url = "https://github.com/feder-cr/jev/releases/download/$JevVersion/$Asset"
$Zip = Join-Path $env:TEMP $Asset
Write-Host "baixando $Url"
Invoke-WebRequest -Uri $Url -OutFile $Zip

$Checksums = Join-Path $Root "setup/checksums.txt"
$Expected = (Get-Content $Checksums | Where-Object { $_ -match "\s$([regex]::Escape($Asset))$" } |
    ForEach-Object { ($_ -split "\s+")[0] })
if ($Expected) {
    $Actual = (Get-FileHash -Algorithm SHA256 $Zip).Hash.ToLower()
    if ($Actual -ne $Expected.ToLower()) {
        Write-Error "checksum não confere para $Asset"
        exit 3
    }
} else {
    Write-Warning "aviso: $Asset sem checksum em setup/checksums.txt"
}

Expand-Archive -Path $Zip -DestinationPath $Bin -Force
Write-Host "Jev $JevVersion instalado em $Bin"
