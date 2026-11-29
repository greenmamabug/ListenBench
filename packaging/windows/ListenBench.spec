# PyInstaller build definition for the Windows standalone bundle.
from pathlib import Path
from PyInstaller.building import build_main
from PyInstaller.utils.hooks import collect_all

playwright_data, playwright_binaries, playwright_imports = collect_all('playwright')

root = Path(SPECPATH).parents[1]
# Do not import application packages during analysis: imports start the app,
# acquire runtime locks and launch background services in the hook subprocess.
hidden = list(playwright_imports)
for source in (root / "src").rglob("*.py"):
    parts = list(source.relative_to(root / "src").with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    if parts:
        hidden.append(".".join(parts))

# PyInstaller's Windows DLL discovery imports every collected package again.
# Local Python packages have no native DLL directories and must not be started
# during packaging (they acquire service locks and start background threads).
local_roots = {source.stem for source in (root / 'src').iterdir()}
original_binary_scan = build_main.find_binary_dependencies

def scan_external_dlls(binaries, import_packages, symlink_suppression_patterns):
    external = [name for name in import_packages if name.split(".")[0] not in local_roots]
    return original_binary_scan(binaries, external, symlink_suppression_patterns)

build_main.find_binary_dependencies = scan_external_dlls

a = Analysis(
    [str(root / "packaging" / "windows" / "launcher.py")],
    pathex=[str(root / "src"), str(root / "packaging/windows/compat")],
    binaries=playwright_binaries + [
        (str(root / "packaging" / "windows" / "bin" / "ffmpeg.exe"), "bin"),
        (str(root / "packaging" / "windows" / "bin" / "ffprobe.exe"), "bin"),
    ],
    datas=playwright_data + [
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
