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
    Invoke-WebRequest $url -OutFile "$env:TEMP\ffmpeg.zip"
    Expand-Archive "$env:TEMP\ffmpeg.zip" -DestinationPath "$env:TEMP\listenbench-ffmpeg" -Force
    Copy-Item (Get-ChildItem "$env:TEMP\listenbench-ffmpeg" -Recurse -Filter ffmpeg.exe | Select-Object -First 1).FullName packaging/windows/bin/ffmpeg.exe
    Copy-Item (Get-ChildItem "$env:TEMP\listenbench-ffmpeg" -Recurse -Filter ffprobe.exe | Select-Object -First 1).FullName packaging/windows/bin/ffprobe.exe
}

py -3 -m venv packaging/windows/.venv
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m pip install --upgrade pip }
# The upstream lockfile includes this optional backport, which has no published
# Windows wheel. This app does not directly use it; install the remaining pins.
# Create a Windows-only copy of the pinned lockfile without that unavailable pin.
$WindowsRequirements = Join-Path $env:TEMP "listenbench-requirements-windows.txt"
$FilteredRequirements = Get-Content requirements.txt | Where-Object {
    $_ -notmatch '^backports-zstd==' -and $_ -notmatch '^onnxruntime=='
}
Set-Content -Path $WindowsRequirements -Value $FilteredRequirements -Encoding utf8
# Install the wheel-only Windows ONNX runtime supported by Python 3.12.
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m pip install --only-binary=:all: -r $WindowsRequirements -r packaging/windows/requirements.txt onnxruntime==1.26.1 }
Invoke-Checked { & packaging/windows/.venv/Scripts/python.exe -m PyInstaller --clean --noconfirm packaging/windows/ListenBench.spec }
if (-not (Test-Path "dist/ListenBench/ListenBench.exe")) {
    throw "PyInstaller completed without producing ListenBench.exe"
}
Write-Host "Built dist/ListenBench/ListenBench.exe"
