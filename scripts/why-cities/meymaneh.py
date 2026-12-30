from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑوں کے دامن میں", "mystery", [
  ("سبز پہاڑیاں، گندم کے کھیت، اور ایک پرانی ریاست کی یاد۔", "सब्ज़ पहाड़ियाँ, गेहूँ के खेत, और एक पुरानी रियासत की याद।", "rolling green hills with wheat fields, morning", 0, S),
  ("آج ہم چلیں گے میمنہ کی سیر پر۔", "आज हम चलेंगे मैमना की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("میمنہ افغانستان کے شمال مغرب میں صوبہ فاریاب کا صدر مقام ہے۔", "मैमना अफ़ग़ानिस्तान के उत्तर पश्चिम में सूबा फ़ारयाब का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ ترکمانستان کی سرحد سے زیادہ دور نہیں۔", "यह तुर्कमानिस्तान की सरहद से ज़्यादा दूर नहीं।", "MAP", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {}),
 ]),
 ("پرانی ریاست", "epic", [
  ("اٹھارویں اور انیسویں صدی میں میمنہ ایک چھوٹی خود مختار ریاست کا مرکز تھا۔", "अठारहवीं और उन्नीसवीं सदी में मैमना एक छोटी ख़ुद मुख़्तार रियासत का मरकज़ था।", "old mud brick fort walls on a low hill", 0, {"label": "Maimana Khanate", "hit": True}),
  ("انیسویں صدی کے آخر میں یہ افغانستان کا حصہ بن گیا۔", "उन्नीसवीं सदी के आख़िर में यह अफ़ग़ानिस्तान का हिस्सा बन गया।", "old map on parchment, close-up", 0, {}),
 ]),
 ("لوگ اور ہنر", "upbeat", [
  ("یہاں ازبک، ترکمن اور دوسری قومیں مل کر رہتی ہیں۔", "यहाँ उज़्बक, तुर्कमन और दूसरी क़ौमें मिल कर रहती हैं।", "people at a market seen from behind, colourful scarves", 1, {"hit": True}),
  ("آس پاس کے دیہات میں قالین بُنے جاتے ہیں۔", "आस पास के देहात में क़ालीन बुने जाते हैं।", "hands weaving a red carpet on a loom, close-up", 1, {}),
 ]),
 ("خدا حافظ میمنہ", "emotional", [
  ("سبز پہاڑیاں، اور ایک پرانی ریاست کا شہر۔", "सब्ज़ पहाड़ियाँ, और एक पुरानी रियासत का शहर।", "hills at sunset", 0, {}),
  ("یہ تھا میمنہ۔", "यह था मैमना।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Maymana (Faryab capital; near Turkmenistan; people)", "https://en.wikipedia.org/wiki/Maymana"),
 ("Wikipedia, Maimana Khanate (18th-19th century; joined Afghanistan)", "https://en.wikipedia.org/wiki/Maimana_Khanate"),
 ("Wikipedia, Faryab Province (carpet weaving)", "https://en.wikipedia.org/wiki/Faryab_Province"),
]

build({"title": "Maimana ki Sair: Pahaarun ke Daaman mein | میمنہ کی سیر: پہاڑوں کے دامن میں",
       "title_ur": "میمنہ کی سیر: پہاڑوں کے دامن میں", "thumb_ur": "میمنہ", "place": "Meymaneh, Afghanistan"},
      ['35.93,64.77', 'میمنہ', 'AFG', 'شبرغان@36.66,65.74', 'اندخوئی@36.93,65.10', 'مزار شریف@36.70,67.11'],
      chapters, sources, 'meymaneh.json')
