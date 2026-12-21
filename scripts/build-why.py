"""Builds src/lib/why/episodes.json from the written Everyday Why scripts in content/why/*.txt.

Format, one episode per block:

  #1
  title: Why Does the Sky Look Blue?
  category: Light and Color
  thumb: Sunlight is WHITE... so why is the sky BLUE?      (thumbnail words; CAPS words are highlighted)
  source: NASA Space Place, Why is the sky blue? | https://spaceplace.nasa.gov/blue-sky/   (at least two)
  == Chapter name                                        (a YouTube chapter)
  [visual: arguments]                                    (the picture for the narration below it)
  Narration paragraph...                                 (spoken by the narrator, shown as captions)

Visuals: title, sky: day|sunset|night|hazy, question: text, spectrum, wave: a | b, layers: a | b | c,
scatter, compare: left | right, fact: text, flow: a | b | c, steps: a | b | c, icon: name, cycle: a | b | c,
bars: label=value, ..., quiz: text, end.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "why")
OUT = os.path.join(ROOT, "src", "lib", "why", "episodes.json")
KINDS = {"title", "sky", "question", "spectrum", "wave", "layers", "scatter", "compare", "fact", "flow", "steps", "icon", "cycle", "bars", "quiz", "end"}
WPM = 150


def parse_visual(raw):
    m = re.match(r"^\[(\w+)(?::\s*(.*))?\]$", raw.strip())
    if not m: raise ValueError(f"not a visual: {raw}")
    kind, arg = m.group(1).lower(), (m.group(2) or "").strip()
    if kind not in KINDS: raise ValueError(f"unknown visual '{kind}'")
    parts = [p.strip() for p in arg.split("|")] if "|" in arg else ([arg] if arg else [])
    return {"kind": kind, "args": parts}


def parse(text, path):
    episodes = {}
    for block in re.split(r"(?m)^#(?=\d)", text):
        block = block.strip()
        if not block or block.startswith("//"): continue
        head, *rows = block.split("\n")
        no = int(head.strip())
        ep = {"no": no, "title": "", "category": "", "thumb": "", "sources": [], "chapters": []}
        visual = None
        for raw in rows:
            line = raw.strip()
            if not line or line.startswith("//"): continue
            key = re.match(r"^(title|category|thumb|source):\s*(.+)$", line)
            if key and not ep["chapters"]:
                k, v = key.groups()
                if k == "source":
                    name, _, url = v.partition("|")
                    if not url.strip().startswith("https://"): raise ValueError(f"#{no}: a source needs an https link")
                    ep["sources"].append({"name": name.strip(), "url": url.strip()})
                else: ep[k] = v.strip()
            elif line.startswith("=="):
                ep["chapters"].append({"name": line[2:].strip(), "scenes": []})
            elif line.startswith("["):
                if not ep["chapters"]: raise ValueError(f"#{no}: a visual before the first chapter")
                visual = parse_visual(line)
                if visual["kind"] == "end": ep["chapters"][-1]["scenes"].append({"visual": visual, "text": ""}); visual = None
            else:
                if not visual: raise ValueError(f"#{no}: narration without a visual: {line[:60]}")
                ep["chapters"][-1]["scenes"].append({"visual": visual, "text": line}); visual = None
        words = sum(len(s["text"].split()) for c in ep["chapters"] for s in c["scenes"])
        ep["words"] = words
        ep["minutes"] = round(words / WPM, 1)
        problems = []
        if not ep["title"]: problems.append("no title")
        if len(ep["sources"]) < 2: problems.append("fewer than two sources")
        if words < 1150: problems.append(f"only {words} words (needs 1150+ for 8 minutes)")
        if len(ep["chapters"]) < 4: problems.append("fewer than four chapters")
        if problems: raise ValueError(f"{os.path.basename(path)} #{no}: " + "; ".join(problems))
        episodes[str(no)] = ep
    return episodes


def main():
    episodes = {}
    for name in sorted(os.listdir(SRC)):
        if name.endswith(".txt"):
            path = os.path.join(SRC, name)
            for no, ep in parse(open(path, encoding="utf-8").read(), path).items():
                if no in episodes: raise ValueError(f"#{no} is written twice")
                episodes[no] = ep
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(episodes, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(episodes)} Everyday Why scripts written, {min((e['minutes'] for e in episodes.values()), default=0)}-{max((e['minutes'] for e in episodes.values()), default=0)} minutes")


if __name__ == "__main__":
    sys.exit(main())
