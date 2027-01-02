"""Makes one Dunya Ki Sair video on the laptop and reports each step to the desk.

    python -m shorts_worker.why_studio.run --job data/why-studio/<run>/job.json

The desk address and WORKER_TOKEN come from the environment (the worker passes them in).
The token is only sent to the desk, never printed.
"""
import argparse, importlib, json, os, subprocess, sys, time, traceback, urllib.request

PACKAGES = {"numpy": "numpy", "PIL": "pillow", "scipy": "scipy", "kokoro_onnx": "kokoro-onnx"}
API = "/api/why/worker"


def ensure_packages(log=print):
    missing = []
    for module, package in PACKAGES.items():
        try: importlib.import_module(module)
        except ImportError: missing.append(package)
    if not missing: return
    log("Installing " + ", ".join(missing) + " (one time).")
    subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", *missing], check=True)
    import site
    for folder in [site.getusersitepackages(), *getattr(site, "getsitepackages", lambda: [])()]:
        if os.path.isdir(folder) and folder not in sys.path: site.addsitedir(folder)
    importlib.invalidate_caches()
    still = []
    for module, package in PACKAGES.items():
        try: importlib.import_module(module)
        except ImportError: still.append(package)
    if still: raise RuntimeError("Installed, but Python still cannot load " + ", ".join(still) + ". It will try again in a few minutes.")


# Pillow's Windows wheels carry raqm but not FriBiDi (LGPL), which raqm needs to join Urdu letters. This is the
# conda-forge build of FriBiDi 1.0.10 for 64-bit Windows; its fribidi-0.dll is kept in data/bin and put on PATH.
FRIBIDI_URL = "https://conda.anaconda.org/conda-forge/win-64/fribidi-1.0.10-h8d14728_0.tar.bz2"
FRIBIDI_SHA256 = "e0323e6d7b6047042970812ee810c6b1e1a11a3af4025db26d0965ae5d206104"
FRIBIDI_DLL = "fribidi-0.dll"


def ensure_fribidi(root, log=print):
    """On Windows, makes sure fribidi-0.dll is on PATH before Pillow loads its text layout. Must run before PIL.ImageFont."""
    if os.name != "nt": return
    folder = os.path.join(root, "data", "bin")
    dll = os.path.join(folder, FRIBIDI_DLL)
    if not os.path.isfile(dll):
        import hashlib, io, tarfile
        log("Downloading the Urdu letter-joining library (FriBiDi, one time, about 100 KB).")
        req = urllib.request.Request(FRIBIDI_URL, headers={"User-Agent": "ShortsDesk/1.0"})
        with urllib.request.urlopen(req, timeout=120) as resp: data = resp.read()
        if hashlib.sha256(data).hexdigest() != FRIBIDI_SHA256:
            raise RuntimeError("The FriBiDi download did not match its checksum, so it was not used. It will try again later.")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as tar:
            member = tar.getmember("Library/bin/" + FRIBIDI_DLL)
            blob = tar.extractfile(member).read()
        os.makedirs(folder, exist_ok=True)
        with open(dll + ".part", "wb") as fh: fh.write(blob)
        os.replace(dll + ".part", dll)
    if folder.lower() not in os.environ.get("PATH", "").lower().split(os.pathsep):
        os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"): os.add_dll_directory(folder)


def check_text_layout():
    """Urdu captions need Pillow's complex text layout (raqm); without it the letters would not join."""
    from PIL import features
    if not features.check("raqm"):
        extra = " The FriBiDi library is in data\\bin; a Visual C++ runtime update may be needed." if os.name == "nt" else ""
        raise RuntimeError("Pillow on this laptop cannot join Urdu letters (raqm is missing). Run: py -3 -m pip install --user --upgrade pillow." + extra)


class Reporter:
    def __init__(self, run_id):
        self.run_id = run_id
        self.url = (os.environ.get("SHORTS_DESK_URL") or "").rstrip("/")
        self.token = os.environ.get("WORKER_TOKEN") or ""
        self.last = {}

    def send(self, agent, status, message, **extra):
        print(f"[{agent}] {status}: {message}", flush=True)
        if not self.url or not self.token: return
        body = json.dumps({"runId": self.run_id, "agent": agent, "status": status, "message": message[:1900], **extra}).encode()
        req = urllib.request.Request(f"{self.url}{API}/report", data=body, method="POST",
                                     headers={"authorization": f"Bearer {self.token}", "content-type": "application/json"})
        try: urllib.request.urlopen(req, timeout=30).read()
        except Exception as error: print(f"The desk did not take the report: {type(error).__name__}", flush=True)

    def progress(self, agent, pct, message):
        now = time.time(); last = self.last.get(agent, 0)
        if pct >= 100 or now - last > 90:
            self.last[agent] = now; self.send(agent, "active", message)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--root", default=os.environ.get("SHORTS_DESK_ROOT") or os.getcwd())
    args = ap.parse_args(argv)
    job = json.load(open(args.job, encoding="utf-8"))
    work = os.path.dirname(os.path.abspath(args.job))
    rep = Reporter(job["runId"])
    status_file = os.path.join(work, "status.json")

    def finish(state, **extra):
        json.dump({"state": state, "at": time.time(), **extra}, open(status_file, "w"))

    try:
        if not job.get("episode", {}).get("chapters"): raise RuntimeError("The job has no written script.")
        rep.send("voice", "active", "Python started on the laptop. Getting the Urdu voice ready.")
        tell = lambda message: rep.send("voice", "active", message)
        ensure_fribidi(args.root, log=tell)
        ensure_packages(log=lambda message: tell(message + " The first time this can take 5-10 minutes."))
        check_text_layout()
        from .episode import WhyEpisode, quality_check, with_closing
        with_closing(job["episode"], job.get("next"))
        from . import aiclips
        ep = WhyEpisode(job, work, os.path.join(args.root, "data", "voices", "kokoro"), progress=lambda stage, pct, msg: rep.progress(stage, pct, msg))
        ep.narrate()
        # The voice sets each line's length; a long line gets more AI clips, so the picture changes every few seconds.
        durations = aiclips.line_durations(ep.scenes)
        ai_shots = aiclips.shots(job["episode"], durations)
        if ai_shots:
            aiclips.attach(job["episode"], work, durations)
            ep.layout()
        credits = ep.prepare_photos()
        if any(s["kind"] == "photo" for s in ep.scenes):
            rep.send("voice", "active", f"Downloaded {len(credits)} freely licensed photos from Wikimedia Commons.")
        from . import music
        music_credits = music.prepare(ep.ep, int(job.get("topic", {}).get("no") or job["episode"].get("no") or 0), os.path.join(args.root, "data", "music"))
        ep.mix_audio()
        rep.send("voice", "done", f"Recorded the Urdu narration (voice Alpha). The video is {ep.total / 60:.1f} minutes.")
        if ai_shots:
            rep.send("animation", "active", f"Making {len(ai_shots)} AI video clips on this laptop. This takes many hours; the kids video always goes first.")
            made = aiclips.make_clips(job["episode"], work, os.path.join(args.root, "data", "models", "why"), job["episode"].get("place") or str(job["episode"].get("no", "")),
                                      progress=lambda pct, msg: rep.progress("animation", min(pct, 99), msg), log=lambda msg: rep.send("animation", "active", msg),
                                      durations=durations)
            rep.send("animation", "active", f"All {made['clips']} AI clips are ready" + (f" ({made['redone']} made again for a clearer face)." if made["redone"] else "."))
        rep.send("animation", "active", "Drawing the pictures, maps and the Urdu captions.")
        thumb = ep.thumbnail(os.path.join(work, "thumbnail.png"))
        video = ep.render(os.path.join(work, "video.mp4"))
        rep.send("animation", "done", f"Rendered the 1920x1080 video ({ep.total / 60:.1f} minutes).")
        rep.send("quality", "active", "Checking length, sound level and picture.")
        from .episode import CITY_MIN_SECONDS, MIN_SECONDS
        qc = quality_check(video, min_seconds=CITY_MIN_SECONDS if ep.city else MIN_SECONDS)
        if not qc["ok"]:
            rep.send("quality", "failed", " ".join(qc["problems"]))
            finish("failed", reason=" ".join(qc["problems"]))
            return 1
        passed = f"Passed: {qc['seconds'] / 60:.1f} minutes, {qc['lufs']} LUFS, 1920x1080."
        extra = {"chapters": ep.chapters()}
        try:
            extra["short"] = ep.make_short(video, os.path.join(work, "short.mp4"))
            start, end = ep.short_window()
            passed += f" A {end - start:.0f}-second Short is ready too."
        except Exception as error:
            print(f"The Short was not made: {type(error).__name__}: {error}", flush=True)
        lines = [f"{c['title'].replace('File:', '')}: {c['artist']}, {c['licence']}, {c['page']}" for c in credits]
        lines = [line[:300] for line in lines] + [line[:300] for line in music_credits]
        rep.send("quality", "done", passed, video={"file": os.path.basename(video), "seconds": qc["seconds"]}, **({"credits": lines} if lines else {}))
        for spare in ("mix.m4a",):
            try: os.remove(os.path.join(work, spare))
            except OSError: pass
        finish("done", video=video, thumbnail=thumb, seconds=qc["seconds"], **extra)
        return 0
    except Exception as error:
        traceback.print_exc()
        reason = f"{type(error).__name__}: {error}"[:600]
        stage = "voice" if not os.path.exists(os.path.join(work, "mix.m4a")) else ("animation" if not os.path.exists(os.path.join(work, "video.mp4")) else "quality")
        rep.send(stage, "failed", reason)
        finish("failed", reason=reason)
        return 1


if __name__ == "__main__":
    sys.exit(main())
