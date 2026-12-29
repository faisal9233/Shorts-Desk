"""City script (compact) -> src/lib/why/places/<file>.json. Each line: (ur, hi, prompt or 'MAP', people, extras dict)."""
import json, os
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'lib', 'why', 'places')

CHECKED = "2026-12"  # the month the facts in these scripts were checked against their sources


def build(head, mapargs, chapters, sources, out, checked=CHECKED):
    chs, words = [], 0
    for name, mood, lines in chapters:
        scenes = []
        for row in lines:
            ur, hi, v, p = row[:4]
            x = row[4] if len(row) > 4 else {}
            words += len(ur.split())
            ln = {"ur": ur, "hi": hi, **{k: x[k] for k in ('speed', 'pause', 'hit') if k in x}}
            if v == 'MAP':
                if scenes and scenes[-1]['visual']['kind'] == 'map': scenes[-1]['lines'].append(ln)
                else: scenes.append({"visual": {"kind": "map", "args": mapargs}, "lines": [ln]})
                continue
            sh = {"prompt": v, "people": bool(p)}
            if x.get('b'): sh["prompt2"] = x['b']
            for k in ('label', 'stamp', 'at'):
                if x.get(k): sh[k] = x[k]
            scenes.append({"visual": {"kind": "cine", "args": [json.dumps([sh], ensure_ascii=False)]}, "lines": [ln]})
        chs.append({"name": name, "mood": mood, "scenes": scenes})
    ep = {**head, "style": "documentary", "ai": True, "sources": [{"name": n, "url": u} for n, u in sources], "checked": checked, "chapters": chs}
    json.dump(ep, open(os.path.join(REPO, out), 'w'), ensure_ascii=False, indent=1)
    print(out, 'words', words, 'lines', sum(len(l) for _, _, l in chapters))
