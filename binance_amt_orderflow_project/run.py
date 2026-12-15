#!/usr/bin/env python3
"""One-command launcher for BINANCE AMT ORDERFLOW PRO (DEMO ONLY).

    python run.py            # set up on first run, then start backend + dashboard
    python run.py --setup    # only install/build
    python run.py --test     # run the backend test-suite
    python run.py --dev      # dashboard in Next.js dev mode (hot reload)

Uses only the standard library. Creates ``.venv`` with the backend dependencies,
installs and builds the dashboard with npm, reads optional settings from ``.env``
(never committed) and starts:

    backend   http://127.0.0.1:8000   (FastAPI, local only)
    dashboard http://127.0.0.1:3000   (Next.js; proxies /api to the backend)

Ctrl+C stops both.
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VENV = ROOT / ".venv"
IS_WIN = os.name == "nt"
VENV_PY = VENV / ("Scripts/python.exe" if IS_WIN else "bin/python")
NPM = "npm.cmd" if IS_WIN else "npm"


def say(msg: str) -> None:
    print(f"[bamt] {msg}", flush=True)


def load_dotenv(path: Path) -> dict[str, str]:
    """Minimal KEY=VALUE parser for .env (comments and blank lines ignored)."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def run(cmd: list[str], cwd: Path, env: dict | None = None) -> None:
    say(" ".join(cmd))
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def check_tools() -> None:
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11+ is required.")
    if shutil.which(NPM) is None:
        sys.exit("Node.js 20+ with npm is required for the dashboard (https://nodejs.org).")


def setup(force: bool = False) -> None:
    check_tools()
    if force or not VENV_PY.exists():
        say("Creating Python virtual environment in .venv")
        run([sys.executable, "-m", "venv", str(VENV)], ROOT)
    stamp = VENV / ".bamt-req"
    req = (BACKEND / "requirements-dev.txt").read_text() + (BACKEND / "requirements.txt").read_text()
    if force or not stamp.exists() or stamp.read_text() != req:
        run([str(VENV_PY), "-m", "pip", "install", "--upgrade", "pip"], ROOT)
        run([str(VENV_PY), "-m", "pip", "install", "-r", str(BACKEND / "requirements-dev.txt")], ROOT)
        stamp.write_text(req)
    if force or not (FRONTEND / "node_modules").exists():
        run([NPM, "ci" if (FRONTEND / "package-lock.json").exists() else "install"], FRONTEND)
    if force or not (FRONTEND / ".next" / "BUILD_ID").exists():
        run([NPM, "run", "build"], FRONTEND)


def wait_http(url: str, timeout: float = 60, proc: subprocess.Popen | None = None) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        if proc is not None and proc.poll() is not None:
            return False  # the server process already exited; its error is printed above
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status < 500:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def spawn(cmd: list[str], cwd: Path, env: dict) -> subprocess.Popen:
    """Start a child in its own process group so the whole tree (npm -> next) can be stopped."""
    if IS_WIN:
        return subprocess.Popen(cmd, cwd=cwd, env=env, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    return subprocess.Popen(cmd, cwd=cwd, env=env, start_new_session=True)


def stop_tree(p: subprocess.Popen) -> None:
    if p.poll() is not None:
        return
    try:
        if IS_WIN:
            subprocess.call(["taskkill", "/T", "/F", "/PID", str(p.pid)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.killpg(p.pid, signal.SIGTERM)
        p.wait(10)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        if not IS_WIN:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def _raise_interrupt(signum, frame):  # SIGTERM -> same clean shutdown as Ctrl+C
    raise KeyboardInterrupt


def start(dev: bool) -> None:
    signal.signal(signal.SIGTERM, _raise_interrupt)
    env = {**os.environ, **load_dotenv(ROOT / ".env")}
    if env.get("DEMO_ONLY", "true").lower() not in ("1", "true", "yes", "on"):
        sys.exit("DEMO_ONLY must be true. This application only supports the Binance demo environment.")
    port = env.get("BAMT_PORT", "8000")
    env["BAMT_API_PORT"] = port
    env["PYTHONPATH"] = str(BACKEND)
    procs: list[subprocess.Popen] = []
    try:
        say(f"Starting backend on http://127.0.0.1:{port}")
        procs.append(spawn([str(VENV_PY), "-m", "bamt.main"], BACKEND, env))
        if not wait_http(f"http://127.0.0.1:{port}/api/health", 60, procs[0]):
            raise SystemExit("Backend did not become healthy; see the messages above.")
        say("Starting dashboard on http://127.0.0.1:3000")
        procs.append(spawn([NPM, "run", "dev" if dev else "start"], FRONTEND, env))
        wait_http("http://127.0.0.1:3000", 90)
        say("Ready: open http://127.0.0.1:3000  (DEMO TRADING ONLY). Press Ctrl+C to stop.")
        while all(p.poll() is None for p in procs):
            time.sleep(1)
        say("A process exited; shutting down.")
    except KeyboardInterrupt:
        say("Stopping...")
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        for p in reversed(procs):
            stop_tree(p)


def serve_container() -> None:
    """Container entry point (Dockerfile CMD). Dependencies are already installed and built.

    The backend stays on 127.0.0.1; only the dashboard listens publicly on $PORT and proxies
    /api to the backend. If either process exits, the other is stopped and the container exits
    non-zero so the host restarts it.
    """
    signal.signal(signal.SIGTERM, _raise_interrupt)
    env = dict(os.environ)
    if env.get("DEMO_ONLY", "true").lower() not in ("1", "true", "yes", "on"):
        sys.exit("DEMO_ONLY must be true.")
    env["BAMT_HOST"] = "127.0.0.1"
    env["BAMT_PORT"] = "8000"  # baked into the dashboard's /api rewrite at build time
    env["PYTHONPATH"] = str(BACKEND)
    web_env = {k: v for k, v in env.items() if not k.startswith(("BAMT_ADMIN", "BAMT_MASTER"))}
    web_env.update({"HOSTNAME": "0.0.0.0", "PORT": env.get("PORT", "10000")})
    procs: list[subprocess.Popen] = []
    code = 1
    try:
        procs.append(spawn([sys.executable, "-m", "bamt.main"], BACKEND, env))
        if not wait_http("http://127.0.0.1:8000/api/health", 90, procs[0]):
            raise SystemExit("Backend did not become healthy.")
        procs.append(spawn(["node", "server.js"], ROOT / "web", web_env))
        say(f"Serving dashboard on port {web_env['PORT']} (DEMO TRADING ONLY)")
        while all(p.poll() is None for p in procs):
            time.sleep(1)
        say("A process exited; stopping the container.")
    except KeyboardInterrupt:
        say("Stopping...")
        code = 0
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        for p in reversed(procs):
            stop_tree(p)
    sys.exit(code)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--setup", action="store_true", help="install dependencies and build, then exit")
    ap.add_argument("--reinstall", action="store_true", help="force reinstall and rebuild")
    ap.add_argument("--test", action="store_true", help="run the backend test-suite")
    ap.add_argument("--dev", action="store_true", help="run the dashboard in dev mode")
    ap.add_argument("--container", action="store_true", help="(Docker) serve the prebuilt app; no setup")
    a = ap.parse_args()
    if a.container:
        serve_container()
        return
    setup(force=a.reinstall)
    if a.test:
        sys.exit(subprocess.call([str(VENV_PY), "-m", "pytest", "-q"], cwd=BACKEND))
    if a.setup:
        say("Setup complete.")
        return
    start(a.dev)


if __name__ == "__main__":
    main()
