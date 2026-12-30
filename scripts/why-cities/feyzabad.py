from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("نیلے پتھر کی وادی", "mystery", [
  ("گہرا نیلا پتھر، جس پر سونے جیسے ذرے چمکتے ہیں۔", "गहरा नीला पत्थर, जिस पर सोने जैसे ज़र्रे चमकते हैं।", "deep blue lapis lazuli stone with gold flecks, close-up", 0, S),
  ("ہزاروں سال سے یہ پتھر اسی علاقے کے پہاڑوں سے نکل رہا ہے۔", "हज़ारों साल से यह पत्थर इसी इलाक़े के पहाड़ों से निकल रहा है।", "steep rocky mountains above a river, morning", 0, {"hit": True}),
  ("آج ہم چلیں گے فیض آباد کی سیر پر۔", "आज हम चलेंगे फ़ैज़ाबाद की सैर पर।", "aerial view of a town in a narrow mountain valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("فیض آباد افغانستان کے شمال مشرق میں صوبہ بدخشاں کا صدر مقام ہے۔", "फ़ैज़ाबाद अफ़ग़ानिस्तान के उत्तर पूर्व में सूबा बदख़्शाँ का सदर मक़ाम है।", "MAP", 0, {}),
  ("شہر دریائے کوکچہ کے کنارے بسا ہے۔", "शहर दरिया-ए-कोकचा के किनारे बसा है।", "turquoise river through a rocky gorge", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "mountain town street, people seen from behind", 1, {}),
 ]),
 ("لاجورد", "epic", [
  ("کوکچہ کی وادی میں سرِ سنگ کی کانیں ہیں، جہاں سے لاجورد نکلتا ہے۔", "कोकचा की वादी में सर-ए-संग की कानें हैं, जहाँ से लाजवर्द निकलता है।", "mine entrance in a mountainside", 0, {"label": "Sar-e Sang", "hit": True}),
  ("یہی نیلا پتھر قدیم مصر تک پہنچا تھا۔", "यही नीला पत्थर क़दीम मिस्र तक पहुँचा था।", "ancient egyptian jewelry with blue stones, close-up", 0, {}),
 ]),
 ("واخان کا راستہ", "upbeat", [
  ("اسی صوبے سے واخان کی تنگ پٹی مشرق میں چین کی سرحد تک جاتی ہے۔", "इसी सूबे से वाख़ान की तंग पट्टी मशरिक़ में चीन की सरहद तक जाती है।", "MAP", 0, {"label": "Wakhan Corridor", "hit": True}),
  ("اس کے ایک طرف تاجکستان، اور دوسری طرف پاکستان کا گلگت بلتستان ہے۔", "इसके एक तरफ़ ताजिकिस्तान, और दूसरी तरफ़ पाकिस्तान का गिलगित बल्तिस्तान है।", "high snowy valley with a river, wide shot", 0, {}),
 ]),
 ("خدا حافظ فیض آباد", "emotional", [
  ("نیلا دریا، نیلا پتھر، اور اونچے پہاڑ۔", "नीला दरिया, नीला पत्थर, और ऊँचे पहाड़।", "mountain river at sunset", 0, {}),
  ("یہ تھا فیض آباد۔", "यह था फ़ैज़ाबाद।", "mountain town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Fayzabad, Badakhshan (province capital; Kokcha River)", "https://en.wikipedia.org/wiki/Fayzabad,_Badakhshan"),
 ("Wikipedia, Sar-i Sang (lapis lazuli mines; trade to Egypt)", "https://en.wikipedia.org/wiki/Sar-i_Sang"),
 ("Wikipedia, Wakhan Corridor", "https://en.wikipedia.org/wiki/Wakhan_Corridor"),
]

build({"title": "Faizabad ki Sair: Neele Pathar ki Wadi | فیض آباد کی سیر: نیلے پتھر کی وادی",
       "title_ur": "فیض آباد کی سیر: نیلے پتھر کی وادی", "thumb_ur": "فیض آباد", "place": "Feyzabad, Afghanistan"},
      ['37.12,70.58', 'فیض آباد', 'AFG', 'تالقان@36.73,69.54', 'سرِ سنگ@36.21,70.79', 'اشکاشم@36.71,71.57'],
      chapters, sources, 'feyzabad.json')
