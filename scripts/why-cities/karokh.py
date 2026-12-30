from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ہرات کے پہاڑ", "mystery", [
  ("ہرات کی وادی سے شمال کی طرف، پہاڑوں کے دامن میں چھوٹے دیہات۔", "हेरात की वादी से उत्तर की तरफ़, पहाड़ों के दामन में छोटे देहात।", "mud brick villages at the foot of dry mountains, morning", 0, S),
  ("آج ہم چلیں گے کرخ کی سیر پر۔", "आज हम चलेंगे करुख़ की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کرخ صوبہ ہرات کا ایک ضلع اور قصبہ ہے، ہرات شہر کے شمال مشرق میں۔", "करुख़ सूबा हेरात का एक ज़िला और क़स्बा है, हेरात शहर के उत्तर पूर्व में।", "MAP", 0, {}),
  ("یہ ایک چھوٹا قصبہ ہے، اور اس کے بارے میں ذرائع میں بہت کم معلومات ہیں۔", "यह एक छोटा क़स्बा है, और इसके बारे में ज़राए में बहुत कम मालूमात हैं।", "village lane, people seen from behind", 1, {"hit": True}),
 ]),
 ("دیہاتی زندگی", "upbeat", [
  ("یہاں کے لوگ زیادہ تر کھیتی باڑی اور مویشی پالنے سے روزی کماتے ہیں۔", "यहाँ के लोग ज़्यादातर खेती बाड़ी और मवेशी पालने से रोज़ी कमाते हैं।", "sheep grazing on a hillside, shepherd seen from far behind", 1, {"hit": True}),
  ("ہرات کی سیر ہم پہلے کر چکے ہیں، جو یہاں سے زیادہ دور نہیں۔", "हेरात की सैर हम पहले कर चुके हैं, जो यहाँ से ज़्यादा दूर नहीं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ کرخ", "emotional", [
  ("پہاڑ، دیہات، اور ہرات کی ہوا۔", "पहाड़, देहात, और हेरात की हवा।", "hills at sunset", 0, {}),
  ("یہ تھا کرخ۔", "यह था करुख़।", "village at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Karukh District (Herat Province)", "https://en.wikipedia.org/wiki/Karukh_District"),
 ("Wikipedia, Herat Province (agriculture and livestock)", "https://en.wikipedia.org/wiki/Herat_Province"),
]

build({"title": "Karokh ki Sair: Herat ke Pahaar | کرخ کی سیر: ہرات کے پہاڑ",
       "title_ur": "کرخ کی سیر: ہرات کے پہاڑ", "thumb_ur": "کرخ", "place": "Karokh, Afghanistan"},
      ['34.49,62.59', 'کرخ', 'AFG', 'ہرات@34.35,62.20', 'قلعہ نو@34.98,63.13', 'چغچران@34.52,65.25'],
      chapters, sources, 'karokh.json')
