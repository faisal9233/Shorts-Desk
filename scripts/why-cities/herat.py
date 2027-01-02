from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("میناروں کا شہر", "mystery", [
  ("نیلی ٹائلوں والے مینار، جو صدیوں سے ہوا میں جھکے کھڑے ہیں۔", "नीली टाइलों वाले मीनार, जो सदियों से हवा में झुके खड़े हैं।", "tall old minarets with blue tiles against a pale sky", 0, S),
  ("یہاں کبھی بادشاہ، شاعر اور مصور ایک ہی دربار میں بیٹھتے تھے۔", "यहाँ कभी बादशाह, शायर और मुसव्विर एक ही दरबार में बैठते थे।", "persian miniature painting style courtyard, soft light", 0, {"hit": True}),
  ("آج ہم چلیں گے ہرات کی سیر پر۔", "आज हम चलेंगे हेरात की सैर पर।", "aerial view of an old city with a citadel, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ہرات افغانستان کے مغرب میں، دریائے ہری رود کی وادی میں ہے۔", "हेरात अफ़ग़ानिस्तान के मग़रिब में, दरिया-ए-हरी रूद की वादी में है।", "MAP", 0, {}),
  ("یہ ملک کے بڑے شہروں میں سے ایک ہے۔ آبادی کے پکے اعداد نہیں ملتے۔", "यह मुल्क के बड़े शहरों में से एक है। आबादी के पक्के अदद नहीं मिलते।", "busy old street, people seen from behind", 1, {"hit": True}),
 ]),
 ("تیموری دور", "epic", [
  ("پندرہویں صدی میں ہرات تیموری سلطنت کا دارالحکومت بنا۔", "पंद्रहवीं सदी में हेरात तैमूरी सल्तनत का दारुल हुकूमत बना।", "grand timurid architecture with turquoise domes", 0, {"stamp": "15th century", "hit": True}),
  ("ملکہ گوہر شاد نے یہاں ایک بڑا مدرسہ اور مسجد بنوائی۔ آج اس کے چند مینار ہی باقی ہیں۔", "मलिका गौहर शाद ने यहाँ एक बड़ा मदरसा और मस्जिद बनवाई। आज इसके चंद मीनार ही बाक़ी हैं।", "lonely tilted minarets in an open field", 0, {"label": "Musalla Complex"}),
  ("شاعر جامی اور مصور بہزاد، دونوں اسی دور میں ہرات میں رہے۔", "शायर जामी और मुसव्विर बहज़ाद, दोनों इसी दौर में हेरात में रहे।", "old manuscript pages with miniature paintings, close-up", 0, {}),
 ]),
 ("قلعہ اور مسجد", "suspense", [
  ("شہر کے بیچ میں ایک بڑا قلعہ ہے، جس کی کئی بار مرمت ہوئی۔", "शहर के बीच में एक बड़ा क़िला है, जिसकी कई बार मरम्मत हुई।", "massive mud brick citadel with round towers", 0, {"label": "Herat Citadel", "hit": True}),
  ("اور ہرات کی جامع مسجد اپنی رنگین ٹائلوں کے لیے مشہور ہے۔", "और हेरात की जामा मस्जिद अपनी रंगीन टाइलों के लिए मशहूर है।", "courtyard with intricate blue and white tile work", 0, {"label": "Friday Mosque of Herat"}),
 ]),
 ("ہنر کا شہر", "upbeat", [
  ("ہرات اپنے نیلے شیشے اور قالینوں کے لیے بھی جانا جاتا ہے۔", "हेरात अपने नीले शीशे और क़ालीनों के लिए भी जाना जाता है।", "hand blown blue glass on a shelf, close-up", 0, {"hit": True}),
  ("یہ ایران کی سرحد کے قریب ہے، اور صدیوں سے تجارتی راستوں پر رہا ہے۔", "यह ईरान की सरहद के क़रीब है, और सदियों से तिजारती रास्तों पर रहा है।", "MAP", 0, {}),
 ]),
 ("خدا حافظ ہرات", "emotional", [
  ("جھکے ہوئے مینار، پرانا قلعہ، اور شاعروں کی یادیں۔", "झुके हुए मीनार, पुराना क़िला, और शायरों की यादें।", "minarets at dusk", 0, {}),
  ("یہ تھا ہرات۔", "यह था हेरात।", "old city at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Herat (Hari River; Timurid capital; Jami and Behzad; glass and carpets)", "https://en.wikipedia.org/wiki/Herat"),
 ("Wikipedia, Musalla Complex (Gawhar Shad; surviving minarets)", "https://en.wikipedia.org/wiki/Musalla_Complex"),
 ("Wikipedia, Citadel of Herat", "https://en.wikipedia.org/wiki/Citadel_of_Herat"),
 ("Wikipedia, Great Mosque of Herat", "https://en.wikipedia.org/wiki/Great_Mosque_of_Herat"),
]

build({"title": "Herat ki Sair: Meenaron ka Shehar | ہرات کی سیر: میناروں کا شہر",
       "title_ur": "ہرات کی سیر: میناروں کا شہر", "thumb_ur": "ہرات", "place": "Herat, Afghanistan"},
      ['34.35,62.20', 'ہرات', 'AFG', 'کابل@34.53,69.17', 'اسلام قلعہ@34.66,61.07', 'قندھار@31.61,65.70'],
      chapters, sources, 'herat.json')
