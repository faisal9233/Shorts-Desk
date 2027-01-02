from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ارزگان کی وادی", "mystery", [
  ("اونچے پہاڑوں کے بیچ ایک سبز وادی، اور اس میں ایک چھوٹا شہر۔", "ऊँचे पहाड़ों के बीच एक सब्ज़ वादी, और उसमें एक छोटा शहर।", "small town in a green valley between high mountains, morning", 0, S),
  ("آج ہم چلیں گے ترین کوٹ کی سیر پر۔", "आज हम चलेंगे तरीन कोट की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ترین کوٹ افغانستان کے بیچ جنوب میں صوبہ ارزگان کا صدر مقام ہے۔", "तरीन कोट अफ़ग़ानिस्तान के बीच दक्षिण में सूबा उरुज़गान का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("پہاڑی زندگی", "upbeat", [
  ("ارزگان پہاڑی صوبہ ہے، اور اس کی وادیوں میں دریاؤں کے کنارے کھیتی ہوتی ہے۔", "उरुज़गान पहाड़ी सूबा है, और इसकी वादियों में दरियाओं के किनारे खेती होती है।", "fields along a river in a mountain valley, farmers seen from a distance", 1, {"hit": True}),
  ("یہ قندھار کے شمال میں ہے، جس کی سیر ہم پہلے کر چکے ہیں۔", "यह कंधार के उत्तर में है, जिसकी सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ ترین کوٹ", "emotional", [
  ("پہاڑ، وادی، اور دریا کے کنارے کھیت۔", "पहाड़, वादी, और दरिया के किनारे खेत।", "hills at sunset", 0, {}),
  ("یہ تھا ترین کوٹ۔", "यह था तरीन कोट।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Tarinkot (Uruzgan capital)", "https://en.wikipedia.org/wiki/Tarinkot"),
 ("Wikipedia, Uruzgan Province (mountains; farming)", "https://en.wikipedia.org/wiki/Uruzgan_Province"),
]

build({"title": "Tarin Kot ki Sair: Uruzgan ki Wadi | ترین کوٹ کی سیر: ارزگان کی وادی",
       "title_ur": "ترین کوٹ کی سیر: ارزگان کی وادی", "thumb_ur": "ترین کوٹ", "place": "Tarin Kowt, Afghanistan"},
      ['32.63,65.87', 'ترین کوٹ', 'AFG', 'قندھار@31.61,65.70', 'قلات@32.11,66.90', 'لشکر گاہ@31.58,64.36'],
      chapters, sources, 'tarinkowt.json')
