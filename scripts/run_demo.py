"""Start the built SOLARPACT website and open it after the real API responds."""
from pathlib import Path
import subprocess
import sys
import socket
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8000"


def main():
    if not (ROOT / "web" / "dist" / "index.html").is_file():
        raise SystemExit("Build the frontend first: cd web && npm install && npm run build")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind(("127.0.0.1", 8000))
        except OSError:
            raise SystemExit("Port 8000 is already in use. Stop the previous SOLARPACT server, then retry.")
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=ROOT,
    )
    try:
        for _ in range(60):
            if process.poll() is not None:
                raise SystemExit("Python API stopped. Check the terminal output.")
            try:
                with urllib.request.urlopen(URL + "/api/health", timeout=1) as r:
                    if r.status == 200:
                        print(f"\nSOLARPACT demo is ready: {URL}\nPress Ctrl+C to stop.")
                        webbrowser.open(URL)
                        break
            except OSError:
                time.sleep(1)
        else:
            raise SystemExit("API did not become ready. Check the terminal output.")
        process.wait()
    except KeyboardInterrupt:
        print("\nStopping SOLARPACT...")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    main()
