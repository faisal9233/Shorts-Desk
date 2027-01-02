"""Fails if a city script names a prophet, or uses a word made from a prophet's name (house rule for every channel).

  python scripts/why-cities/check_names.py
"""
import glob, json, os, re, sys

PLACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "lib", "why", "places")
UR = ["محمد", "احمد", "مصطفی", "مصطفٰی", "رسول", "نبی", "پیغمبر", "آدم", "ادریس", "نوح", "ہود", "صالح", "ابراہیم", "اسماعیل", "اسحاق",
      "یعقوب", "یوسف", "لوط", "شعیب", "ایوب", "ذوالکفل", "موسی", "موسیٰ", "ہارون", "داؤد", "داود", "سلیمان", "سلیمانکی", "الیاس",
      "الیسع", "یونس", "زکریا", "یحیی", "یحییٰ", "عیسی", "عیسیٰ", "عیسوی", "مسیح", "مسیحی", "عزیر"]
LATIN = ["muhammad", "mohammad", "mohammed", "ahmad", "ahmed", "mustafa", "prophet", "adam", "idris", "nuh", "noah", "hud", "salih",
         "ibrahim", "abraham", "ismail", "ishmael", "ishaq", "isaac", "yaqub", "jacob", "yusuf", "joseph", "lut", "lot", "shuaib",
         "ayub", "job", "musa", "moses", "harun", "aaron", "dawood", "dawud", "daud", "david", "suleman", "sulaiman", "solomon", "sulemanki",
         "ilyas", "elijah", "yunus", "jonah", "zakariya", "zakaria", "zachariah", "yahya", "john the baptist", "isa", "jesus", "christ", "bce", "bc", "ad"]
HI = ["मुहम्मद", "मोहम्मद", "अहमद", "मुस्तफ़ा", "रसूल", "नबी", "पैग़म्बर", "आदम", "नूह", "इब्राहीम", "इस्माईल", "याक़ूब", "यूसुफ़",
      "मूसा", "हारून", "दाऊद", "सुलेमान", "सुलैमान", "यूनुस", "ज़करिया", "ज़कारिया", "ईसा", "ईसवी", "मसीह", "अय्यूब"]


def words(text):
    return re.findall(r"[\w\u0600-\u06ff\u0900-\u097f]+", text.lower())


# A town's own name is not a mention of a prophet (owner's rule: the videos never speak about a prophet, but a town
# keeps its real name). These place names are taken out of the text before the check. Add a town here, in every
# spelling its script uses, when its script is written.
PLACE_NAMES = ["dera ismail khan", "ڈیرہ اسماعیل خان", "डेरा इस्माईल ख़ान", "tando adam", "ٹنڈو آدم", "टंडो आदम",
               "tando muhammad khan", "ٹنڈو محمد خان", "टंडो मुहम्मद ख़ान", "usta muhammad", "اوستہ محمد", "उस्ता मुहम्मद",
               "kot ghulam muhammad", "کوٹ غلام محمد", "कोट ग़ुलाम मुहम्मद", "lala musa", "لالہ موسیٰ", "लाला मूसा",
               "ahmadpur east", "ahmedpur east", "ahmadpur sial", "احمد پور شرقیہ", "احمد پور سیال", "अहमदपुर शर्क़िया", "अहमदपुर सियाल",
               "harunabad", "ہارون آباد", "हारूनाबाद", "mustafabad", "مصطفیٰ آباد", "मुस्तफ़ाबाद", "qazi ahmed", "قاضی احمد", "क़ाज़ी अहमद", "darra adam khel", "درہ آدم خیل", "दर्रा आदम ख़ैल", "daud khel", "داؤد خیل", "दाऊद ख़ेल",
               "jacobabad", "جیکب آباد", "जैकबाबाद", "ahmedabad", "احمد آباد", "अहमदाबाद", "al ahmadi", "الاحمدی"]


def hits(text):
    found = []
    for place in PLACE_NAMES:
        text = re.sub(re.escape(place), " ", text, flags=re.IGNORECASE)
    low = text.lower()
    tokens = set(words(text))
    # Whole words only: "مصالحے" (spices) and "موسیقی" (music) are not names.
    for name in UR + HI:
        if name in tokens or any(t.startswith(name) and t[len(name):] in ("کی", "کے", "को", "की", "के") for t in tokens): found.append(name)
    for name in LATIN:
        # Long names also count at the start of a place name: "Ahmadpur", "Harunabad", "Mustafabad".
        if (" " in name and name in low) or name in tokens or (len(name) >= 5 and any(t.startswith(name) for t in tokens)):
            found.append(name)
    return found


bad = 0
for path in sorted(glob.glob(os.path.join(PLACES, "*.json"))):
    ep = json.load(open(path, encoding="utf-8"))
    texts = [ep.get("title", ""), ep.get("title_ur", ""), ep.get("thumb_ur", "")]
    texts += [c["name"] for c in ep["chapters"]]
    texts += [src["name"] for src in ep.get("sources", [])]  # shown in the description; the links themselves stay as they are
    for c in ep["chapters"]:
        for s in c["scenes"]:
            texts += [l["ur"] for l in s["lines"]] + [l["hi"] for l in s["lines"]]
            texts += [a for a in s["visual"].get("args", []) if isinstance(a, str)]
    for t in texts:
        h = hits(t)
        if h:
            bad += 1
            print(f"{os.path.basename(path)}: {h}: {t[:140]}")
print("names found:", bad)
sys.exit(1 if bad else 0)
