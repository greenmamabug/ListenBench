# PyInstaller build definition for the Windows standalone bundle.
from pathlib import Path

root = Path(SPECPATH).parents[1]
# Do not import application packages during analysis: imports start the app,
# acquire runtime locks and launch background services in the hook subprocess.
hidden = []
for source in (root / "src").rglob("*.py"):
    parts = list(source.relative_to(root / "src").with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    if parts:
        hidden.append(".".join(parts))

a = Analysis(
    [str(root / "packaging" / "windows" / "launcher.py")],
    pathex=[str(root / "src"), str(root / "packaging/windows/compat")],
    binaries=[
        (str(root / "packaging" / "windows" / "bin" / "ffmpeg.exe"), "bin"),
        (str(root / "packaging" / "windows" / "bin" / "ffprobe.exe"), "bin"),
    ],
    datas=[
        (str(root / "version.py"), "."),
        (str(root / "src"), "src"),
        (str(root / "static"), "static"),
        (str(root / "assets"), "assets"),
        (str(root / "patterns"), "patterns"),
    ],
    hiddenimports=hidden,
    hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[], noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [], exclude_binaries=True,
    name="ListenBench", debug=False, bootloader_ignore_signals=False,
    strip=False, upx=False, console=True,
)
bundle = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="ListenBench")
