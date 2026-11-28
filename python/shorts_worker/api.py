"""Optional local listener. It renders files. It has no upload route."""

from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

from shorts_worker.render import render_short

app = FastAPI(title="Shorts worker", docs_url=None, redoc_url=None)


class Scene(BaseModel):
    kicker: str = ""
    heading: str = ""
    body: str = ""
    narration: str = ""


class Spec(BaseModel):
    title: str
    disclosure: str = ""
    scenes: list[Scene] = Field(default_factory=list)
    outDir: str


@app.get("/health")
def health() -> dict:
    return {"ok": True, "uploads": False, "paidApis": False}


@app.post("/render")
def render(spec: Spec) -> dict:
    out = Path(spec.outDir)
    if not str(out.resolve()).startswith(str(Path("data").resolve())):
        return {"ok": False, "error": "The worker only writes under data/.", "tools": []}
    try:
        return render_short(spec.model_dump(), out)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "tools": ["ffmpeg", "espeak-ng"]}
