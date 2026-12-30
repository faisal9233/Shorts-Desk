"""AI video clips for Dunya Ki Sair, made on the laptop's own CPU (no paid service, no account).

Every "cine" shot in the script carries a prompt instead of a picture:
    {"prompt": "...", "people": true, "prompt2": "... (optional second clip for a long line)", "label"?, "stamp"?, "at"?}

For each shot this module
  1. makes a 16-frame clip with AnimateDiff-Lightning (Apache-2.0) on epiCRealism (CreativeML Open RAIL-M);
     shots with people are made larger (768x432) with a candid documentary prompt, so they look filmed, not posed;
  2. upscales every frame with Real-ESRGAN general-x4v3 (BSD-3) to 1920 wide;
  3. on shots with people, restores the faces with GFPGAN v1.4 (Apache-2.0), blended back softly;
  4. checks every face: a blurred or broken face makes the clip again with a new seed, then with a prompt that keeps
     faces out of the picture (people seen from behind, hands only), so no blurred face reaches the video.

Seeds include the place, so each city gets its own people. Everything is saved per clip: a stopped run
(laptop sleep, or the kids video going first) carries on where it stopped.
"""
import hashlib, importlib, json, os, subprocess, sys, time, urllib.request, zlib

MODEL = "emilianJR/epiCRealism"
MOTION = ("ByteDance/AnimateDiff-Lightning", "animatediff_lightning_4step_diffusers.safetensors")
FRAMES = 16
PEOPLE_SIZE, SCENE_SIZE = (768, 432), (576, 320)
STYLE = ", cinematic documentary footage, realistic, highly detailed, natural motion, 35mm film"
PEOPLE = (", candid documentary footage, unposed, not looking at camera, natural skin with pores and wrinkles, muted natural colours,"
          " soft overcast light, shot on arri alexa, film grain, real people")
NO_FACES = ", seen from behind, faces not visible, wide shot"
FACE_BLEND = 0.85    # how much of the restored face is used (the rest is the original, so it stays natural)
FACE_WEIGHT = 0.5    # GFPGAN fidelity weight: lower keeps the person's own look
MIN_SHARP = 45      # a clip whose frames are softer than this (Laplacian variance at 960 wide) is made again
MIN_FACE = 60        # faces narrower than this (at 1920 wide) are too far away to judge
TRIES = 3            # new seed, then a no-faces prompt

# Weights from the authors' GitHub releases, checked against these hashes before they are ever loaded.
WEIGHTS = {
    "realesr-general-x4v3.pth": ("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth",
                                 "8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292"),
    "GFPGANv1.4.pth": ("https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth",
                       "e2cd4703ab14f4d01fd1383a8a8b266f9a5833dacee8e6a79d3bf21a1b6be5ad"),
    "detection_Resnet50_Final.pth": ("https://github.com/xinntao/facexlib/releases/download/v0.1.0/detection_Resnet50_Final.pth",
                                     "6d1de9c2944f2ccddca5f5e010ea5ae64a39845a86311af6fdf30841b0a5a16d"),
    "parsing_parsenet.pth": ("https://github.com/xinntao/facexlib/releases/download/v0.2.2/parsing_parsenet.pth",
                             "3d558d8d0e42c20224f13cf5a29c79eba2d59913419f945545d8cf7b72920de2"),
}
PACKAGES = {"torch": "torch", "diffusers": "diffusers", "transformers": "transformers", "accelerate": "accelerate",
            "safetensors": "safetensors", "huggingface_hub": "huggingface_hub", "cv2": "opencv-python", "facexlib": "facexlib"}


CUT = 3.5          # a new shot about every 3.5 seconds
MAX_CLIPS = 3      # AI clips per line at most; longer lines also cut between framings of the same clip
# Extra angles for a long line. People are only ever shown from a distance or from behind, so no face fills the frame.
ANGLES = {False: (", wide establishing shot", ", close-up detail shot", ", low angle shot"),
          True: (", wide shot from a distance", ", seen from behind, medium shot", ", hands at work, close-up")}


def clips_for(seconds):
    """How many AI clips a line of this length gets: one per CUT seconds, at most MAX_CLIPS."""
    return 1 if not seconds else max(1, min(MAX_CLIPS, round(seconds / CUT)))


def _line_shots(name, shot, seconds):
    people = bool(shot.get("people"))
    out = [(name, shot["prompt"], people)]
    if shot.get("prompt2"): out.append((name + "b", shot["prompt2"], people))
    angles = iter(ANGLES[people])
    while len(out) < clips_for(seconds):
        out.append((name + "bcd"[len(out) - 1], shot["prompt"] + next(angles), people))
    return out


def shots(ep, durations=None):
    """The cine shots of an episode in order, with their clip names: [(name, prompt, people)].

    durations (seconds of each prompt line, in order) give long lines more than one clip, so the picture changes every few seconds."""
    out, n = [], 0
    for chapter in ep["chapters"]:
        for scene in chapter["scenes"]:
            if scene["visual"]["kind"] != "cine": continue
            shot = json.loads(scene["visual"]["args"][0])[0]
            if "prompt" not in shot: continue
            out.extend(_line_shots(f"L{n:03d}", shot, durations[n] if durations and n < len(durations) else 0))
            n += 1
    return out


def attach(ep, work, durations=None):
    """Points every prompt shot at its clip folders (clips/Lnnn, Lnnnb...; the renderer uses clips_hd/... when it is there)."""
    n = 0
    for chapter in ep["chapters"]:
        for scene in chapter["scenes"]:
            if scene["visual"]["kind"] != "cine": continue
            shot = json.loads(scene["visual"]["args"][0])[0]
            if "prompt" not in shot: continue
            names = [name for name, _, _ in _line_shots(f"L{n:03d}", shot, durations[n] if durations and n < len(durations) else 0)]
            clip = os.path.join(work, "clips", names[0])
            shot.update({"clip": clip, "path": os.path.join(clip, "000.png"), "ai": True})
            shot.pop("clips", None)
            if len(names) > 1: shot["clips"] = [os.path.join(work, "clips", name) for name in names]
            scene["visual"]["args"] = [json.dumps([shot], ensure_ascii=False)]
            n += 1
    return ep


def line_durations(scenes):
    """Seconds of every prompt line, in the order shots() counts them, from a laid-out episode."""
    return [s["t1"] - s["t0"] for s in scenes if s["kind"] == "cine" and s["args"] and '"prompt"' in s["args"][0]]


def seed_for(place, name, attempt=0):
    return zlib.crc32(f"{place.split(',')[0].strip().lower()}-{name}{'' if not attempt else f'-try{attempt}'}".encode()) % 100000


def ensure_packages(log=print):
    missing = []
    for module, package in PACKAGES.items():
        try: importlib.import_module(module)
        except ImportError: missing.append(package)
    if not missing: return
    log("Installing the AI video tools (" + ", ".join(missing) + "), one time, about 2-3 GB.")
    subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", *missing], check=True)
    import site
    for folder in [site.getusersitepackages(), *getattr(site, "getsitepackages", lambda: [])()]:
        if os.path.isdir(folder) and folder not in sys.path: site.addsitedir(folder)
    importlib.invalidate_caches()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""): h.update(block)
    return h.hexdigest()


def weight(folder, name):
    """Downloads a weight file once and refuses it unless its hash matches."""
    url, digest = WEIGHTS[name]
    path = os.path.join(folder, name)
    if os.path.exists(path) and sha256(path) == digest: return path
    os.makedirs(folder, exist_ok=True)
    part = path + ".part"
    with urllib.request.urlopen(url, timeout=300) as r, open(part, "wb") as fh:
        while True:
            block = r.read(1 << 20)
            if not block: break
            fh.write(block)
    if sha256(part) != digest:
        os.remove(part)
        raise RuntimeError(f"{name} did not match its published hash, so it was not used.")
    os.replace(part, path)
    return path


def done(folder, count=FRAMES):
    return os.path.isdir(folder) and len([n for n in os.listdir(folder) if n.endswith((".png", ".jpg"))]) >= count


class Maker:
    """Holds the models; each step loads its model only when it is first needed."""

    def __init__(self, models, threads=None):
        self.models = models
        self.threads = threads or (os.cpu_count() or 4)
        self._pipe = self._sr = self._face = self._det = None

    def torch(self):
        import torch
        torch.set_num_threads(self.threads)
        return torch

    def pipe(self):
        if self._pipe is None:
            torch = self.torch()
            from diffusers import AnimateDiffPipeline, EulerDiscreteScheduler, MotionAdapter
            from huggingface_hub import hf_hub_download
            from safetensors.torch import load_file
            adapter = MotionAdapter()
            adapter.load_state_dict(load_file(hf_hub_download(*MOTION)))
            pipe = AnimateDiffPipeline.from_pretrained(MODEL, motion_adapter=adapter, torch_dtype=torch.float32)
            pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing", beta_schedule="linear")
            pipe.set_progress_bar_config(disable=True)
            pipe.vae.enable_slicing()
            self._pipe = pipe
        return self._pipe

    def generate(self, prompt, people, seed, out):
        torch = self.torch()
        w, h = PEOPLE_SIZE if people else SCENE_SIZE
        result = self.pipe()(prompt=prompt + (PEOPLE if people else STYLE), guidance_scale=1.0, num_inference_steps=4,
                             width=w, height=h, num_frames=FRAMES, generator=torch.manual_seed(seed))
        os.makedirs(out, exist_ok=True)
        for i, frame in enumerate(result.frames[0]): frame.save(os.path.join(out, f"{i:03d}.png"))

    def upscaler(self):
        if self._sr is None:
            torch = self.torch()
            from torch import nn
            import torch.nn.functional as F

            class SRVGGNetCompact(nn.Module):  # Real-ESRGAN's compact network (BSD-3, xinntao)
                def __init__(self, num_feat=64, num_conv=32, upscale=4):
                    super().__init__()
                    self.upscale = upscale
                    body = [nn.Conv2d(3, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
                    for _ in range(num_conv): body += [nn.Conv2d(num_feat, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
                    body += [nn.Conv2d(num_feat, 3 * upscale * upscale, 3, 1, 1)]
                    self.body = nn.ModuleList(body)
                    self.upsampler = nn.PixelShuffle(upscale)

                def forward(self, x):
                    out = x
                    for m in self.body: out = m(out)
                    return self.upsampler(out) + F.interpolate(x, scale_factor=self.upscale, mode="nearest")

            net = SRVGGNetCompact()
            net.load_state_dict(torch.load(weight(self.models, "realesr-general-x4v3.pth"), map_location="cpu", weights_only=True)["params"])
            self._sr = net.eval()
        return self._sr

    def upscale(self, src, dst):
        import numpy as np
        from PIL import Image
        torch, net = self.torch(), self.upscaler()
        os.makedirs(dst, exist_ok=True)
        for name in sorted(n for n in os.listdir(src) if n.endswith(".png")):
            x = torch.from_numpy(np.asarray(Image.open(os.path.join(src, name)).convert("RGB"), np.float32) / 255).permute(2, 0, 1)[None]
            with torch.no_grad(): y = net(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
            im = Image.fromarray((y * 255 + 0.5).astype(np.uint8))
            im.resize((1920, round(1920 * im.height / im.width)), Image.LANCZOS).save(os.path.join(dst, name.replace(".png", ".jpg")), quality=94)

    def faces(self):
        """GFPGAN's network plus facexlib's face finder; the old-style weight files are loaded only after their hash matched."""
        if self._face is None:
            torch = self.torch()
            for name in ("GFPGANv1.4.pth", "detection_Resnet50_Final.pth", "parsing_parsenet.pth"): weight(self.models, name)
            from facexlib.utils.face_restoration_helper import FaceRestoreHelper
            from .gfpgan_arch import GFPGANv1Clean
            net = GFPGANv1Clean(out_size=512, num_style_feat=512, channel_multiplier=2, decoder_load_path=None, fix_decoder=False, num_mlp=8,
                                input_is_latent=True, different_w=True, narrow=1, sft_half=True)
            state = torch.load(os.path.join(self.models, "GFPGANv1.4.pth"), map_location="cpu", weights_only=False)  # hash checked above
            net.load_state_dict(state["params_ema"])
            net.eval()
            old = os.environ.get("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD")
            os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"  # facexlib's own loads of the two files checked above
            try:
                helper = FaceRestoreHelper(1, face_size=512, crop_ratio=(1, 1), det_model="retinaface_resnet50", save_ext="png",
                                           use_parse=True, device=torch.device("cpu"), model_rootpath=self.models)
            finally:
                if old is None: os.environ.pop("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", None)
                else: os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = old
            self._face = (net, helper)
        return self._face

    def restore(self, img):
        """One BGR frame with its faces restored; returns (frame, faces found)."""
        import cv2, numpy as np
        torch = self.torch()
        net, helper = self.faces()
        helper.clean_all()
        helper.read_image(img)
        helper.get_face_landmarks_5(only_center_face=False, eye_dist_threshold=5)
        helper.align_warp_face()
        if not helper.cropped_faces: return img, 0
        for face in helper.cropped_faces:
            x = torch.from_numpy(cv2.cvtColor(face, cv2.COLOR_BGR2RGB).astype(np.float32) / 255).permute(2, 0, 1)[None]
            x = (x - 0.5) / 0.5
            with torch.no_grad(): y = net(x, return_rgb=False, weight=FACE_WEIGHT)[0][0]
            y = ((y.clamp(-1, 1) + 1) / 2).permute(1, 2, 0).numpy()
            helper.add_restored_face(cv2.cvtColor((y * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
        helper.get_inverse_affine(None)
        out = helper.paste_faces_to_input_image(upsample_img=None)
        return cv2.addWeighted(out, FACE_BLEND, img, 1 - FACE_BLEND, 0), len(helper.cropped_faces)

    def restore_folder(self, folder):
        import cv2
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            img = cv2.imread(path)
            out, found = self.restore(img)
            if found: cv2.imwrite(path, out, [cv2.IMWRITE_JPEG_QUALITY, 94])

    def blurry(self, folder):
        """True when the whole picture is soft (out of focus or smeared): checks every 4th frame at 960 wide."""
        import cv2, numpy as np
        values = []
        for name in sorted(n for n in os.listdir(folder) if n.endswith((".png", ".jpg")))[::4]:
            img = cv2.imread(os.path.join(folder, name))
            grey = cv2.cvtColor(cv2.resize(img, (960, round(960 * img.shape[0] / img.shape[1]))), cv2.COLOR_BGR2GRAY)
            values.append(cv2.Laplacian(grey, cv2.CV_64F).var())
        return bool(values) and float(np.median(values)) < MIN_SHARP

    def bad_faces(self, folder):
        """Faces that would look blurred or broken: big enough to see, lit, but with almost no detail. Checks every 4th frame."""
        import cv2, numpy as np
        torch = self.torch()
        _, helper = self.faces()
        bad = 0
        names = sorted(os.listdir(folder))
        for name in names[::4]:
            img = cv2.imread(os.path.join(folder, name))
            small = cv2.resize(img, (960, round(960 * img.shape[0] / img.shape[1])))
            with torch.no_grad(): boxes = helper.face_det.detect_faces(small, 0.9)
            for b in boxes:
                x0, y0, x1, y1 = [int(v * img.shape[1] / 960) for v in b[:4]]
                if x1 - x0 < MIN_FACE: continue
                face = cv2.cvtColor(cv2.resize(img[max(0, y0):y1, max(0, x0):x1], (128, 128)), cv2.COLOR_BGR2GRAY)
                sharp = cv2.Laplacian(face, cv2.CV_64F).var()
                bright, spread = float(face.mean()), float(face.std())
                if sharp < 40 and bright > 50 and sharp / (spread ** 2 + 1) * 100 < 4: bad += 1
        return bad


def make_clips(ep, work, models, place, progress=lambda pct, msg: None, log=print, durations=None):
    """Makes every clip of the episode (resumable). Returns a short report."""
    ensure_packages(log)
    todo = shots(ep, durations)
    maker = Maker(models)
    raw, hd = os.path.join(work, "clips"), os.path.join(work, "clips_hd")
    redone, started = 0, time.time()
    for i, (name, prompt, people) in enumerate(todo):
        src, dst = os.path.join(raw, name), os.path.join(hd, name)
        mark = os.path.join(dst, "ok.json")
        if os.path.exists(mark): continue
        for attempt in range(TRIES):
            text = prompt if attempt < TRIES - 1 else prompt + NO_FACES
            if attempt or not done(src):
                maker.generate(text, people, seed_for(place, name, attempt), src)
            maker.upscale(src, dst)
            if people: maker.restore_folder(dst)
            soft = maker.blurry(dst)
            if not soft and not maker.bad_faces(dst): break
            redone += 1
            log(f"{name}: {'the picture' if soft else 'a face'} came out blurred, making the clip again ({attempt + 2} of {TRIES}).")
        with open(mark, "w") as fh: json.dump({"at": time.time()}, fh)
        took = (time.time() - started) / 60
        progress(round(100 * (i + 1) / len(todo)), f"Made {i + 1} of {len(todo)} AI clips ({took:.0f} min so far).")
    return {"clips": len(todo), "redone": redone}
