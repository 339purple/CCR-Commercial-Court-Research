"""Start the local answer service and CCR. No global install or API key required."""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = os.environ.get('CCR_LLM_MODEL', 'qwen3:8b')


def available(url):
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            return json.load(response)
    except (OSError, ValueError):
        return None


def main():
    if available('http://127.0.0.1:8766/api/status'):
        print('CCR is already running: http://127.0.0.1:8766')
        return

    # Check if Ollama is already running at 11434
    tags = available('http://127.0.0.1:11434/api/tags')
    if not tags:
        # Try to find ollama executable
        ollama_bin = shutil.which('ollama')
        if not ollama_bin:
            candidates = [
                ROOT / '.runtime/ollama/bin/ollama',
                Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs/Ollama/ollama.exe',
                Path('/usr/local/bin/ollama'),
                Path('/usr/bin/ollama'),
            ]
            for c in candidates:
                if Path(c).exists():
                    ollama_bin = str(c)
                    break

        if ollama_bin:
            print(f'Starting Ollama from {ollama_bin}…', flush=True)
            (ROOT / 'artifacts').mkdir(exist_ok=True)
            with (ROOT / 'artifacts/ollama.log').open('ab') as log:
                kwargs = {}
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
                else:
                    kwargs['start_new_session'] = True
                subprocess.Popen([ollama_bin, 'serve'], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **kwargs)
            
            deadline = time.monotonic() + 20
            while not available('http://127.0.0.1:11434/api/tags'):
                if time.monotonic() > deadline:
                    print('Warning: Ollama did not start within 20s. Proceeding in extractive mode.', flush=True)
                    break
                time.sleep(0.5)
        else:
            print('Note: Ollama executable not found. Running in extractive mode unless Ollama is started externally.', flush=True)

    os.environ.setdefault('CCR_LLM_MODEL', MODEL)
    from server import main as serve
    serve()


if __name__ == '__main__':
    main()
