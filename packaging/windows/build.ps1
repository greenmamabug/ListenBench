$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Invoke-Checked {
    param([Parameter(Mandatory = $true)][scriptblock]$Command)
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE"
    }
}
$Root = Resolve-Path (Join-Path $PSScriptRoot "../..")
Set-Location $Root

if (-not (Test-Path "static/ui/index.html")) {
    Push-Location frontend
    Invoke-Checked { npm ci --no-audit --no-fund }
    Invoke-Checked { npm run build }
    Pop-Location
}

if (-not (Test-Path "packaging/windows/bin/ffmpeg.exe")) {
    New-Item -ItemType Directory -Force packaging/windows/bin | Out-Null
    $url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    Write-Host "Downloading FFmpeg (maximum 3 minutes)"
    Invoke-WebRequest $url -OutFile "$env:TEMP\ffmpeg.zip" -TimeoutSec 180
    Expand-Archive "$env:TEMP\ffmpeg.zip" -DestinationPath "$env:TEMP\listenbench-ffmpeg" -Force
    Copy-Item (Get-ChildItem "$env:TEMP\listenbench-ffmpeg" -Recurse -Filter ffmpeg.exe | Select-Object -First 1).FullName packaging/windows/bin/ffmpeg.exe
    Copy-Item (Get-ChildItem "$env:TEMP\listenbench-ffmpeg" -Recurse -Filter ffprobe.exe | Select-Object -First 1).FullName packaging/windows/bin/ffprobe.exe
}

Invoke-Checked { python -c "import sys; print(sys.executable, sys.version); assert sys.version_info[:2] == (3, 12), 'Build requires Python 3.12'" }
Invoke-Checked { python -m venv packaging/windows/.venv }
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m pip install --upgrade pip }
# Keep every locked version, while allowing pip to resolve Windows-only
# transitive dependencies (such as colorama) absent from the Linux lockfile.
$WindowsRequirements = Join-Path $env:TEMP "listenbench-windows-pins.txt"
Get-Content requirements.txt | Where-Object { $_ -match '^[A-Za-z0-9].*==' } |
    ForEach-Object { $_ -replace '\s*\\$', '' } |
    Set-Content $WindowsRequirements -Encoding utf8
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m pip install -r $WindowsRequirements }
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m pip install -r packaging/windows/requirements.txt }
$env:MINUSPOD_DATA_DIR = Join-Path $env:TEMP "listenbench-build-data"
Write-Host "Packaging executable without importing application packages"
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m PyInstaller --clean --noconfirm packaging/windows/ListenBench.spec }
if (-not (Test-Path "dist/ListenBench/ListenBench.exe")) {
    throw "PyInstaller completed without producing ListenBench.exe"
}
Write-Host "Built dist/ListenBench/ListenBench.exe"
