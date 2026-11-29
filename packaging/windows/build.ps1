$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "../..")
Set-Location $Root

if (-not (Test-Path "static/ui/index.html")) {
    Push-Location frontend
    npm ci --no-audit --no-fund
    npm run build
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
& packaging/windows/.venv/Scripts/python.exe -m pip install --upgrade pip
& packaging/windows/.venv/Scripts/python.exe -m pip install -r requirements.txt -r packaging/windows/requirements.txt
& packaging/windows/.venv/Scripts/python.exe -m PyInstaller --clean --noconfirm packaging/windows/ListenBench.spec
Write-Host "Built dist/ListenBench/ListenBench.exe"
