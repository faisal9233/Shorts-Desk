"""Builds the Everyday Why topic list (places of the world) and its episodes.

  python scripts/build-why-places.py

Topics: every populated place in Natural Earth (public domain), Pakistan first with Lahore at #1,
then the world's capitals and big cities, then the rest by population. Each topic is "City, Country";
the country is its playlist.

Episodes: every src/lib/why/places/<name>.json with a "place" that matches a topic ("Lahore, Pakistan").
A topic gets a video only once its script is written, with sources. Photos are not stored here: the laptop
downloads freely licensed ones from Wikimedia Commons when it renders, and credits each one.
"""
import glob, json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_populated_places_simple.geojson"
OUT_TOPICS = os.path.join(ROOT, "src", "lib", "why", "topics.json")
OUT_EPISODES = os.path.join(ROOT, "src", "lib", "why", "episodes.json")
PLACES = os.path.join(ROOT, "src", "lib", "why", "places")
FIRST = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Peshawar", "Multan", "Faisalabad", "Quetta", "Hyderabad", "Gujranwala", "Sialkot", "Bahawalpur"]
WPM = 125


def load():
    cache = os.environ.get("NE_PLACES")
    if cache and os.path.exists(cache):
        with open(cache, encoding="utf-8") as fh: return json.load(fh)
    with urllib.request.urlopen(URL, timeout=120) as r: return json.loads(r.read())


def topics():
    rows, seen = [], set()
    for f in load()["features"]:
        p = f["properties"]
        name, country = (p.get("nameascii") or p.get("name") or "").strip(), (p.get("adm0name") or "").strip()
        if not name or not country or (name, country) in seen: continue
        seen.add((name, country))
        rows.append({"name": name, "country": country, "pop": p.get("pop_max") or 0,
                     "capital": bool(p.get("adm0cap")), "world": bool(p.get("worldcity") or p.get("megacity")),
                     "lat": round(p["latitude"], 3), "lon": round(p["longitude"], 3)})
    pk = [r for r in rows if r["country"] == "Pakistan"]
    first = [next(r for r in pk if r["name"] == n) for n in FIRST if any(r["name"] == n for r in pk)]
    rest_pk = sorted((r for r in pk if r not in first), key=lambda r: -r["pop"])
    world = [r for r in rows if r["country"] != "Pakistan"]
    big = sorted((r for r in world if r["capital"] or r["world"]), key=lambda r: -r["pop"])
    other = sorted((r for r in world if not (r["capital"] or r["world"])), key=lambda r: -r["pop"])
    ordered = first + rest_pk[:20] + big + rest_pk[20:] + other
    return [{"no": i + 1, "title": f"{r['name']}, {r['country']}", "category": r["country"], "lat": r["lat"], "lon": r["lon"]} for i, r in enumerate(ordered)]


def main():
    listing = topics()
    by_title = {t["title"]: t for t in listing}
    episodes = {}
    for path in sorted(glob.glob(os.path.join(PLACES, "*.json"))):
        with open(path, encoding="utf-8") as fh: ep = json.load(fh)
        topic = by_title.get(ep.get("place", ""))
        if not topic: raise SystemExit(f"{os.path.basename(path)}: place {ep.get('place')!r} is not in the topic list")
        if len(ep.get("sources", [])) < 2: raise SystemExit(f"{os.path.basename(path)}: at least two sources are needed")
        lines = [l for c in ep["chapters"] for s in c["scenes"] for l in s["lines"]]
        if any(not l.get("ur") or not l.get("hi") for l in lines): raise SystemExit(f"{os.path.basename(path)}: every line needs ur and hi")
        ep["no"] = topic["no"]
        ep["category"] = topic["category"]
        ep["words"] = sum(len(l["ur"].split()) for l in lines)
        ep["minutes"] = round(ep["words"] / WPM, 1)
        episodes[str(topic["no"])] = ep
    with open(OUT_TOPICS, "w", encoding="utf-8") as fh: json.dump(listing, fh, ensure_ascii=False, separators=(",", ":"))
    with open(OUT_EPISODES, "w", encoding="utf-8") as fh: json.dump(episodes, fh, ensure_ascii=False, indent=1)
    print(f"{len(listing)} places, {len(episodes)} written episodes")


if __name__ == "__main__":
    main()
