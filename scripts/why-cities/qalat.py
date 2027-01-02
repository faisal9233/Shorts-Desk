from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑی پر قلعہ", "mystery", [
  ("ایک اونچے ٹیلے پر مٹی کا پرانا قلعہ، اور نیچے کابل قندھار شاہراہ۔", "एक ऊँचे टीले पर मिट्टी का पुराना क़िला, और नीचे काबुल कंधार शाहराह।", "old mud fortress on a high mound above a highway, morning", 0, S),
  ("آج ہم چلیں گے قلات کی سیر پر۔", "आज हम चलेंगे क़लात की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("قلات افغانستان کے جنوب میں صوبہ زابل کا صدر مقام ہے، قندھار اور غزنی کے بیچ۔", "क़लात अफ़ग़ानिस्तान के दक्षिण में सूबा ज़ाबुल का सदर मक़ाम है, कंधार और ग़ज़नी के बीच।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("قلعے کا شہر", "epic", [
  ("قلات کا مطلب ہی قلعہ ہے، اور شہر کے اوپر ایک پرانا قلعہ کھڑا ہے۔", "क़लात का मतलब ही क़िला है, और शहर के ऊपर एक पुराना क़िला खड़ा है।", "massive mud brick fort walls, wide shot", 0, {"label": "Qalat fortress", "hit": True}),
  ("یہ صدیوں سے کابل اور قندھار کے بیچ راستے کی نگرانی کرتا رہا ہے۔", "यह सदियों से काबुल और कंधार के बीच रास्ते की निगरानी करता रहा है।", "MAP", 0, {}),
 ]),
 ("خدا حافظ قلات", "emotional", [
  ("ٹیلے پر قلعہ، اور نیچے جاتی سڑک۔", "टीले पर क़िला, और नीचे जाती सड़क।", "hills at sunset", 0, {}),
  ("یہ تھا قلات۔", "यह था क़लात।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Qalat, Zabul (Zabul capital; fortress; highway)", "https://en.wikipedia.org/wiki/Qalat,_Zabul"),
 ("Wikipedia, Zabul Province", "https://en.wikipedia.org/wiki/Zabul_Province"),
]

build({"title": "Qalat ki Sair: Pahaari par Qila | قلات کی سیر: پہاڑی پر قلعہ",
       "title_ur": "قلات کی سیر: پہاڑی پر قلعہ", "thumb_ur": "قلات", "place": "Qalat, Afghanistan"},
      ['32.11,66.90', 'قلات', 'AFG', 'قندھار@31.61,65.70', 'غزنی@33.55,68.42', 'کابل@34.53,69.17'],
      chapters, sources, 'qalat.json')
