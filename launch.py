"""Start CCR in the background, wait for readiness, and open its browser UI."""
import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

from start import ROOT, available

URL = 'http://127.0.0.1:8766'


def main():
    if not available(URL + '/api/status'):
        # Find Python executable
        python = sys.executable
        if not python:
            for cand in [ROOT / '.venv/Scripts/python.exe', ROOT / '.venv/bin/python']:
                if cand.exists():
                    python = str(cand)
                    break
        if not python:
            raise SystemExit('Python environment is missing. Please ensure Python is installed.')

        logs = ROOT / 'artifacts'
        logs.mkdir(exist_ok=True)
        with (logs / 'launcher.log').open('ab') as log:
            process = subprocess.Popen(
                [str(python), '-u', str(ROOT / 'start.py')], cwd=ROOT,
                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        print('Starting CCR and its local models…', flush=True)
        deadline = time.monotonic() + 180
        while not available(URL + '/api/status'):
            if process.poll() is not None:
                raise SystemExit(f'CCR failed to start. See {logs / "launcher.log"}')
            if time.monotonic() >= deadline:
                raise SystemExit(f'CCR is still starting. See {logs / "launcher.log"} and try again shortly.')
            time.sleep(.5)
    print(f'Opening {URL}', flush=True)
    if not webbrowser.open(URL):
        raise SystemExit(f'Could not open a browser. Open {URL} manually.')


if __name__ == '__main__':
    main()
