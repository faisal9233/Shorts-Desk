"""Real photographs for documentary scenes, from Wikimedia Commons (or Openverse when Commons does not
answer), with their credits.

Only freely licensed files are used (public domain, CC0, CC BY, CC BY-SA), and every photo carries its
author and licence, shown on screen and listed for the video description. Files are cached on disk, so a
restart does not download them again. If the internet is unavailable the scene falls back to a drawing.
"""
import hashlib, html, json, os, re, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "ShortsDeskDocumentary/1.0 (educational documentary renderer)"
OK_LICENCES = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? [0-9.]+|cc by(-sa)?)", re.I)


def _get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < tries - 1:
                time.sleep(5 * (i + 1)); continue
            raise
    raise RuntimeError("unreachable")


def _clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text or ""))).strip()


def search(query, limit=20, width=2560):
    """Candidate photos for a query, best first: free licence, landscape, large."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6", "gsrsearch": f"{query} filetype:bitmap",
              "gsrlimit": str(limit), "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": str(width)}
    data = json.loads(_get(API + "?" + urllib.parse.urlencode(params)))
    out = []
    for page in data.get("query", {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        licence = _clean(meta.get("LicenseShortName", {}).get("value", ""))
        if not OK_LICENCES.match(licence) or info.get("mime") not in ("image/jpeg", "image/png"): continue
        w, h = info.get("width", 0), info.get("height", 0)
        if w < 1600 or w < h * 1.2: continue
        out.append({"title": page["title"], "index": page.get("index", 99), "url": info.get("thumburl") or info["url"], "page": info.get("descriptionurl", ""),
                    "artist": _clean(meta.get("Artist", {}).get("value", ""))[:80] or "Unknown", "licence": licence})
    return sorted(out, key=lambda c: c["index"])


OPENVERSE = "https://api.openverse.org/v1/images/"
OV_LICENCES = {"by": "CC BY", "by-sa": "CC BY-SA", "cc0": "CC0", "pdm": "Public domain"}


def search_openverse(query, limit=20):
    """The second source: Openverse (Creative Commons photos, many from Flickr), same licence rules."""
    params = {"q": query, "license": ",".join(OV_LICENCES), "page_size": str(limit), "aspect_ratio": "wide", "size": "large", "mature": "false"}
    data = json.loads(_get(OPENVERSE + "?" + urllib.parse.urlencode(params)))
    out = []
    for i, r in enumerate(data.get("results", [])):
        w, h = r.get("width") or 0, r.get("height") or 0
        if (w and w < 1600) or (w and h and w < h * 1.2): continue
        licence = f"{OV_LICENCES.get(r.get('license', ''), r.get('license', '').upper())} {r.get('license_version') or ''}".strip()
        out.append({"title": r.get("title") or "Photo", "index": i, "url": r["url"], "page": r.get("foreign_landing_url") or r.get("url"),
                    "artist": _clean(r.get("creator") or "")[:80] or "Unknown", "licence": licence, "source": r.get("source") or "openverse"})
    return out


def fetch(query, folder, pick=0, log=print):
    """Downloads the pick-th photo for a query (or a 'File:...' title); returns (path, credit) or (None, None)."""
    os.makedirs(folder, exist_ok=True)
    key = hashlib.sha1(f"{query}|{pick}".encode()).hexdigest()[:16]
    path, info = os.path.join(folder, key + ".jpg"), os.path.join(folder, key + ".json")
    if os.path.exists(path) and os.path.exists(info):
        with open(info, encoding="utf-8") as fh: return path, json.load(fh)
    try:
        found = []
        try:
            found = search(query.replace("File:", "") if query.startswith("File:") else query)
        except Exception as e:
            log(f"Wikimedia Commons did not answer ({e}); trying Openverse.")
        if not found:
            found = search_openverse(query)
        if not found: log(f"No free photo found for: {query}"); return None, None
        choice = found[min(pick, len(found) - 1)]
        data = _get(choice["url"])
        with open(path, "wb") as fh: fh.write(data)
        with open(info, "w", encoding="utf-8") as fh: json.dump(choice, fh, ensure_ascii=False)
        return path, choice
    except Exception as e:  # offline or refused: the scene falls back to a drawing
        log(f"Could not download a photo for {query}: {e}")
        return None, None


def credit_line(credit):
    where = {"flickr": "Flickr", "wikimedia": "Wikimedia Commons"}.get(credit.get("source", "wikimedia"), credit.get("source", "Wikimedia Commons").title())
    return f"Photo: {credit['artist']} / {credit['licence']} / {where}"
