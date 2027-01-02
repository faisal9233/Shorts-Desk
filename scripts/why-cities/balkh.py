from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("شہروں کی ماں", "mystery", [
  ("مٹی کی اونچی دیواریں، جو اب ٹیلے بن چکی ہیں۔", "मिट्टी की ऊँची दीवारें, जो अब टीले बन चुकी हैं।", "huge eroded mud city walls under a pale sky", 0, S),
  ("عرب اس شہر کو ام البلاد کہتے تھے، یعنی شہروں کی ماں۔", "अरब इस शहर को उम्मुल बिलाद कहते थे, यानी शहरों की माँ।", "ancient ruined gateway in mud walls, wide shot", 0, {"hit": True}),
  ("آج ہم چلیں گے بلخ کی سیر پر۔", "आज हम चलेंगे बल्ख़ की सैर पर।", "aerial view of a small town beside vast ancient ruins, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بلخ افغانستان کے شمال میں، مزار شریف سے تھوڑا مغرب میں ہے۔", "बल्ख़ अफ़ग़ानिस्तान के उत्तर में, मज़ार-ए-शरीफ़ से थोड़ा मग़रिब में है।", "MAP", 0, {}),
  ("آج یہ ایک چھوٹا قصبہ ہے، مگر کبھی یہ دنیا کے بڑے شہروں میں تھا۔", "आज यह एक छोटा क़स्बा है, मगर कभी यह दुनिया के बड़े शहरों में था।", "quiet town street with trees, people seen from behind", 1, {"hit": True}),
 ]),
 ("باختر", "epic", [
  ("قدیم زمانے میں یہ باختر کہلاتا تھا، اور ایک بڑی سلطنت کا دارالحکومت تھا۔", "क़दीम ज़माने में यह बाख़्तर कहलाता था, और एक बड़ी सल्तनत का दारुल हुकूमत था।", "ancient citadel ruins at dawn, mist", 0, {"label": "Bactra", "hit": True}),
  ("یونانی بھی یہاں آئے، اور بدھ مت کی خانقاہیں بھی یہاں بنیں۔", "यूनानी भी यहाँ आए, और बुद्ध मत की ख़ानक़ाहें भी यहाँ बनीं।", "weathered greek style column base in ruins, close-up", 0, {}),
 ]),
 ("نو گنبد", "suspense", [
  ("یہاں نو گنبد مسجد ہے، جو افغانستان کی سب سے پرانی مسجدوں میں سے ایک مانی جاتی ہے۔", "यहाँ नौ गुंबद मस्जिद है, जो अफ़ग़ानिस्तान की सबसे पुरानी मस्जिदों में से एक मानी जाती है।", "ancient brick columns with carved stucco decoration", 0, {"label": "Noh Gonbad", "hit": True}),
  ("اس کی دیواروں پر بارہ سو سال پرانے نقش آج بھی نظر آتے ہیں۔", "इसकी दीवारों पर बारह सौ साल पुराने नक़्श आज भी नज़र आते हैं।", "carved floral stucco patterns, close-up", 0, {}),
  ("شہر کے بیچ میں ایک سبز گنبد والی پرانی عمارت بھی ہے۔", "शहर के बीच में एक सब्ज़ गुंबद वाली पुरानी इमारत भी है।", "fluted green tiled dome over an old building", 0, {}),
 ]),
 ("شاعر کا شہر", "emotional", [
  ("روایت کے مطابق مشہور شاعر مولانا رومی بلخ میں پیدا ہوئے۔", "रिवायत के मुताबिक़ मशहूर शायर मौलाना रूमी बल्ख़ में पैदा हुए।", "old persian poetry manuscript by candlelight", 0, {"hit": True}),
  ("اسی لیے انہیں کبھی کبھی بلخی بھی کہا جاتا ہے۔", "इसी लिए उन्हें कभी कभी बल्ख़ी भी कहा जाता है।", "ink calligraphy on paper, close-up", 0, {}),
 ]),
 ("خدا حافظ بلخ", "emotional", [
  ("مٹی کی دیواریں، اور ہزاروں سال کی کہانیاں۔", "मिट्टी की दीवारें, और हज़ारों साल की कहानियाँ।", "ancient walls at sunset", 0, {}),
  ("یہ تھا بلخ۔", "यह था बल्ख़।", "ruins at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Balkh (Bactra; 'mother of cities'; history; Rumi)", "https://en.wikipedia.org/wiki/Balkh"),
 ("Wikipedia, Noh Gonbad Mosque (9th century)", "https://en.wikipedia.org/wiki/Noh_Gonbad_Mosque"),
 ("Wikipedia, Rumi (born in Balkh or Wakhsh)", "https://en.wikipedia.org/wiki/Rumi"),
]

build({"title": "Balkh ki Sair: Shehron ki Maa | بلخ کی سیر: شہروں کی ماں",
       "title_ur": "بلخ کی سیر: شہروں کی ماں", "thumb_ur": "بلخ", "place": "Balkh, Afghanistan"},
      ['36.76,66.90', 'بلخ', 'AFG', 'مزار شریف@36.70,67.11', 'شبرغان@36.66,65.74', 'کابل@34.53,69.17'],
      chapters, sources, 'balkh.json')
