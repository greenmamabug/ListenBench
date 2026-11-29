"""Windows entry point for the standalone ListenBench build."""
from __future__ import annotations

import os
import sys
import threading
import webbrowser
from pathlib import Path


def application_root() -> Path:
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))


def data_root() -> Path:
    root = Path(os.environ.get("LISTENBENCH_DATA_DIR", Path.home() / "ListenBench" / "data"))
    root.mkdir(parents=True, exist_ok=True)
    return root


def main() -> None:
    root = application_root()
    src = root / "src"
    if src.exists():
        sys.path.insert(0, str(src))
    os.environ.setdefault("MINUSPOD_DATA_DIR", str(data_root()))
    os.environ.setdefault("BASE_URL", "http://127.0.0.1:8765")
    os.environ.setdefault("SECRET_KEY", "listenbench-local-development-key")
    os.environ.setdefault("LISTENBENCH_STANDALONE", "1")
    ffmpeg = root / "bin" / "ffmpeg.exe"
    ffprobe = root / "bin" / "ffprobe.exe"
    if ffmpeg.exists():
        os.environ["PATH"] = str(ffmpeg.parent) + os.pathsep + os.environ.get("PATH", "")
    if ffprobe.exists():
        os.environ.setdefault("FFPROBE_BINARY", str(ffprobe))

    from waitress import serve
    from main_app import app

    threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:8765/ui/")).start()
    serve(app, host="127.0.0.1", port=8765, threads=8)


if __name__ == "__main__":
    main()
