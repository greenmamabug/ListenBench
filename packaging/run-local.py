"""Run ListenBench locally after installing requirements.txt and waitress."""
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src'))
os.environ.setdefault('MINUSPOD_DATA_DIR', str(Path.home() / 'ListenBench' / 'data'))
os.environ.setdefault('BASE_URL', 'http://127.0.0.1:8765')

if __name__ == '__main__':
    from waitress import serve
    from main_app import app
    print('ListenBench is ready: http://127.0.0.1:8765/ui/', flush=True)
    serve(app, host='127.0.0.1', port=8765, threads=8)
