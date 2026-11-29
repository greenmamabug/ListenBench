# ListenBench Windows standalone build

This produces a real Windows x64 bundle with no Docker dependency. The bundle includes the Python app, built frontend, Waitress server, and FFmpeg/FFprobe.

On Windows with Python 3.12, Node 22+, and PowerShell:

```powershell
./packaging/windows/build.ps1
./dist/ListenBench/ListenBench.exe
```

The executable opens `http://127.0.0.1:8765/ui/` automatically and stores application data under `%USERPROFILE%\ListenBench\data` unless `LISTENBENCH_DATA_DIR` is set.

The GitHub Actions workflow builds and smoke-tests the same bundle on `windows-2022`. Windows verification is required before calling a release production-ready.
