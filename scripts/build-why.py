"""Builds src/lib/why/episodes.json from the written Everyday Why scripts in content/why/*.txt.

Format, one episode per block:

  #1
  title: Aasmaan Neela Kyun Hai? | آسمان نیلا کیوں ہے؟     (the YouTube title)
  title_ur: آسمان نیلا کیوں ہے؟                             (shown on screen)
  category: Light and Color                                 (the playlist)
  thumb_ur: سورج کی روشنی سفید... تو آسمان نیلا کیوں؟       (thumbnail words)
  source: NASA Space Place, Why is the sky blue? | https://spaceplace.nasa.gov/blue-sky/   (at least two)
  == Chapter name in Urdu                                   (a YouTube chapter)
  [visual: arguments]                                       (the picture for the narration below it)
  ur: Urdu sentences...                                     (captions, in Urdu script)
  hi: the same sentences in Devanagari...                   (what the voice reads)

The "ur:" and "hi:" lines must hold the same number of sentences, so each caption matches its voice line.
Visuals: title, sky: day|sunset|night|hazy, question: text, spectrum, wave: a | b, layers: a | b | c,
scatter, compare: left | right, fact: text, flow: a | b | c, steps: a | b | c, icon: name, cycle: a | b | c,
bars: label=value, ..., quiz: text, end.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "why")
OUT = os.path.join(ROOT, "src", "lib", "why", "episodes.json")
KINDS = {"title", "sky", "question", "spectrum", "wave", "layers", "scatter", "compare", "fact", "flow", "steps", "icon", "cycle", "bars", "quiz", "end"}
WPM = 140
UR_END = re.compile(r"(?<=[۔؟!?])\s+")
HI_END = re.compile(r"(?<=[।?!])\s+")


def parse_visual(raw):
    m = re.match(r"^\[(\w+)(?::\s*(.*))?\]$", raw.strip())
    if not m: raise ValueError(f"not a visual: {raw}")
    kind, arg = m.group(1).lower(), (m.group(2) or "").strip()
    if kind not in KINDS: raise ValueError(f"unknown visual '{kind}'")
    parts = [p.strip() for p in arg.split("|")] if "|" in arg else ([arg] if arg else [])
    return {"kind": kind, "args": parts}


def sentences(text, splitter):
    return [part.strip() for part in splitter.split(text.strip()) if part.strip()]


def parse(text, path):
    episodes = {}
    for block in re.split(r"(?m)^#(?=\d)", text):
        block = block.strip()
        if not block or block.startswith("//"): continue
        head, *rows = block.split("\n")
        no = int(head.strip())
        ep = {"no": no, "title": "", "title_ur": "", "category": "", "thumb_ur": "", "sources": [], "chapters": []}
        visual = None
        urdu = None
        for raw in rows:
            line = raw.strip()
            if not line or line.startswith("//"): continue
            key = re.match(r"^(title|title_ur|category|thumb_ur|source):\s*(.+)$", line)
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
                if urdu is not None: raise ValueError(f"#{no}: a ur: line without its hi: line")
                visual = parse_visual(line)
                if visual["kind"] == "end": ep["chapters"][-1]["scenes"].append({"visual": visual, "lines": []}); visual = None
            elif line.startswith("ur:"):
                if not visual: raise ValueError(f"#{no}: narration without a visual: {line[:60]}")
                urdu = line[3:].strip()
            elif line.startswith("hi:"):
                if urdu is None: raise ValueError(f"#{no}: a hi: line without its ur: line")
                ur, hi = sentences(urdu, UR_END), sentences(line[3:], HI_END)
                if len(ur) != len(hi):
                    raise ValueError(f"#{no}: {len(ur)} Urdu sentences but {len(hi)} Devanagari sentences near: {ur[0][:40]}")
                ep["chapters"][-1]["scenes"].append({"visual": visual, "lines": [{"ur": a, "hi": b} for a, b in zip(ur, hi)]})
                visual = None; urdu = None
            else:
                raise ValueError(f"#{no}: a line must start with ur:, hi:, [ or ==: {line[:60]}")
        words = sum(len(l["ur"].split()) for c in ep["chapters"] for s in c["scenes"] for l in s["lines"])
        ep["words"] = words
        ep["minutes"] = round(words / WPM, 1)
        problems = []
        if not ep["title"] or not ep["title_ur"]: problems.append("no title or title_ur")
        if len(ep["title"]) > 100: problems.append("the title is longer than 100 characters")
        if len(ep["sources"]) < 2: problems.append("fewer than two sources")
        if words < 1100: problems.append(f"only {words} words (needs 1100+ for 8 minutes)")
        if len(ep["chapters"]) < 4: problems.append("fewer than four chapters")
        if problems: raise ValueError(f"{os.path.basename(path)} #{no}: " + "; ".join(problems))
        episodes[str(no)] = ep
    return episodes


TOPICS_OUT = os.path.join(os.path.dirname(OUT), "topics.json")


def read_topics():
    """content/why/topics-*.txt: "## Category" lines, then one English question per line. Numbered in file order."""
    topics, seen, category, twice = [], set(), None, []
    for name in sorted(n for n in os.listdir(SRC) if re.match(r"^topics-\d+\.txt$", n)):
        for raw in open(os.path.join(SRC, name), encoding="utf-8"):
            line = raw.strip()
            if not line or line.startswith("//"): continue
            if line.startswith("## "): category = line[3:].strip(); continue
            if not category: raise ValueError(f"{name}: a topic before the first ## category")
            key = re.sub(r"[^a-z0-9]+", " ", line.lower()).strip()
            if key in seen: twice.append(line); continue
            seen.add(key)
            topics.append({"no": len(topics) + 1, "title": line, "category": category})
    if twice: raise ValueError("These topics are listed twice: " + " | ".join(twice))
    return topics


def main():
    topics = read_topics()
    episodes = {}
    for name in sorted(os.listdir(SRC)):
        if re.match(r"^\d{4}-\d{4}\.txt$", name):
            path = os.path.join(SRC, name)
            for no, ep in parse(open(path, encoding="utf-8").read(), path).items():
                if no in episodes: raise ValueError(f"#{no} is written twice")
                episodes[no] = ep
    for no, ep in episodes.items():
        if int(no) > len(topics): raise ValueError(f"#{no} has a script but no topic in topics-*.txt")
        topic = topics[int(no) - 1]
        if ep["category"] != topic["category"]: raise ValueError(f"#{no}: the script says {ep['category']} but the topic list says {topic['category']}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(topics, open(TOPICS_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(topics)} Everyday Why topics in {len({t['category'] for t in topics})} categories")
    json.dump(episodes, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(episodes)} Everyday Why scripts written, {min((e['minutes'] for e in episodes.values()), default=0)}-{max((e['minutes'] for e in episodes.values()), default=0)} minutes")


if __name__ == "__main__":
    sys.exit(main())
