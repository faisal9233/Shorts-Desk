"""Builds the Everyday Why topic list (places of the world) and its episodes.

  python scripts/build-why-places.py

Topics: every populated place in Natural Earth (public domain), plus EXTRA places it lacks. Pakistan comes first
(Pakpattan #1, Lahore #2, Karachi #3, ...), then every other Pakistani town of 15,000 people or more from
scripts/why-pakistan-more.json (GeoNames, CC BY 4.0, via the geonamescache package), largest first,
then every city of Asia, then Europe, Africa, North America, South America and Oceania. Inside each continent the
capitals and world cities come first, then the rest by population. Each topic is "City, Country"; the country is
its playlist. scripts/why-continents.json gives each Natural Earth country its continent.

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
CONTINENTS = os.path.join(ROOT, "scripts", "why-continents.json")
ORDER = ["Asia", "Europe", "Africa", "North America", "South America", "Oceania"]
FIRST = ["Pakpattan", "Lahore", "Karachi", "Islamabad", "Rawalpindi", "Peshawar", "Multan", "Faisalabad", "Quetta", "Hyderabad", "Gujranwala", "Sialkot", "Bahawalpur"]
WPM = 125
# Places Natural Earth does not list. Population: 2023 census, Pakistan Bureau of Statistics.
# The name a topic is shown under (title, description, tags); its place in the order does not change.
# House rule: no prophet's name in any video, title or tag, so D.I. Khan keeps its turn under the short name
# that people there use too. The others fix Natural Earth's spelling.
SHOWN = {("Dera Ismail Khan", "Pakistan"): "D.I. Khan", ("Sialkote", "Pakistan"): "Sialkot",
         ("Sheikhu Pura", "Pakistan"): "Sheikhupura", ("Mirput Khas", "Pakistan"): "Mirpur Khas",
         # Short names for now, until the owner says how these towns are to be called.
         ("Tando Muhammad Khan", "Pakistan"): "T.M. Khan", ("Kot Ghulam Muhammad", "Pakistan"): "Kot G.M.",
         ("Usta Muhammad", "Pakistan"): "Usta M.", ("Ahmadpur East", "Pakistan"): "A.P. East",
         ("Ahmadpur Sial", "Pakistan"): "A.P. Sial", ("Tando Adam", "Pakistan"): "Tando A.",
         ("Lala Musa", "Pakistan"): "Lala M.", ("Harunabad", "Pakistan"): "H. Abad", ("Mustafabad", "Pakistan"): "M. Abad",
         ("Daud Khel", "Pakistan"): "D. Khel", ("Jacobabad", "Pakistan"): "J. Abad",
         # Amdavad is the city's own everyday name; Ahilyanagar is the official name since October 2024.
         ("Ahmedabad", "India"): "Amdavad", ("Ahmednagar", "India"): "Ahilyanagar", ("Al Ahmadi", "Kuwait"): "Al A."}
MORE_PK = os.path.join(ROOT, "scripts", "why-pakistan-more.json")
EXTRA = [{"name": "Pakpattan", "country": "Pakistan", "pop": 221280, "capital": False, "world": False, "lat": 30.344, "lon": 73.387}]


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
    rows += [dict(r) for r in EXTRA if (r["name"], r["country"]) not in seen]
    pk = [r for r in rows if r["country"] == "Pakistan"]
    first = [next(r for r in pk if r["name"] == n) for n in FIRST if any(r["name"] == n for r in pk)]
    rest_pk = sorted((r for r in pk if r not in first), key=lambda r: -r["pop"])
    with open(CONTINENTS, encoding="utf-8") as fh: continent = json.load(fh)
    with open(MORE_PK, encoding="utf-8") as fh: more = json.load(fh)
    have = {r["name"] for r in pk}
    more_pk = [{"name": r["name"], "country": "Pakistan", "pop": r["pop"], "lat": r["lat"], "lon": r["lon"]}
               for r in sorted(more, key=lambda r: -r["pop"]) if r["name"] not in have]
    ordered = first + rest_pk + more_pk
    for name in ORDER:
        part = [r for r in rows if r["country"] != "Pakistan" and continent.get(r["country"]) == name]
        ordered += sorted((r for r in part if r["capital"] or r["world"]), key=lambda r: -r["pop"])
        ordered += sorted((r for r in part if not (r["capital"] or r["world"])), key=lambda r: -r["pop"])
    return [{"no": i + 1, "title": f"{SHOWN.get((r['name'], r['country']), r['name'])}, {r['country']}", "category": r["country"], "lat": r["lat"], "lon": r["lon"]} for i, r in enumerate(ordered)]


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
