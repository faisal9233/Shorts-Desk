from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("انار کا شہر", "mystery", [
  ("سرخ انار، پرانی چٹانوں میں کھدی سیڑھیاں، اور ایک بادشاہ کا نیلا گنبد۔", "सुर्ख़ अनार, पुरानी चट्टानों में खुदी सीढ़ियाँ, और एक बादशाह का नीला गुंबद।", "red pomegranates split open on a wooden table, warm light", 0, S),
  ("یہ شہر کبھی ایک بڑی سلطنت کا دارالحکومت تھا۔", "यह शहर कभी एक बड़ी सल्तनत का दारुल हुकूमत था।", "old desert city at sunrise, dusty haze", 0, {"hit": True}),
  ("آج ہم چلیں گے قندھار کی سیر پر۔", "आज हम चलेंगे कंधार की सैर पर।", "aerial view of a desert city with mountains behind, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("قندھار افغانستان کے جنوب میں ہے، اور ملک کا دوسرا سب سے بڑا شہر ہے۔", "कंधार अफ़ग़ानिस्तान के दक्षिण में है, और मुल्क का दूसरा सबसे बड़ा शहर है।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے، اس لیے ہم کوئی عدد نہیں بتا رہے۔", "आबादी के पक्के अदद नहीं मिलते, इसलिए हम कोई अदद नहीं बता रहे।", "busy bazaar street, people seen from behind", 1, {}),
 ]),
 ("بہت پرانا شہر", "epic", [
  ("کئی مورخین کے مطابق سکندرِ اعظم کے زمانے میں یہاں ایک شہر بسایا گیا تھا۔", "कई मुवर्रिख़ीन के मुताबिक़ सिकंदर-ए-आज़म के ज़माने में यहाँ एक शहर बसाया गया था।", "ancient mud brick ruins on a hill, dusk", 0, {"hit": True}),
  ("پرانے شہر کے پاس ایک چٹان میں چالیس سیڑھیاں کھدی ہیں، جنہیں چہل زینہ کہتے ہیں۔", "पुराने शहर के पास एक चट्टान में चालीस सीढ़ियाँ खुदी हैं, जिन्हें चहल ज़ीना कहते हैं।", "steep steps carved into a rocky cliff", 0, {"label": "Chilzina"}),
  ("سب سے اوپر بادشاہ بابر کی کھدوائی ہوئی ایک تحریر ہے۔", "सबसे ऊपर बादशाह बाबर की खुदवाई हुई एक तहरीर है।", "persian inscription carved in rock, close-up", 0, {}),
 ]),
 ("درانی سلطنت", "emotional", [
  ("سترہ سو سینتالیس میں درانی سلطنت کے بانی نے قندھار کو اپنی سلطنت کا دارالحکومت بنایا۔", "सत्रह सौ सैंतालीस में दुर्रानी सल्तनत के बानी ने कंधार को अपनी सल्तनत का दारुल हुकूमत बनाया।", "old city walls with a gate, golden hour", 0, {"stamp": "1747", "hit": True}),
  ("ان کا مقبرہ آج بھی شہر کے بیچ میں ہے، نیلے گنبد کے ساتھ۔", "उनका मक़बरा आज भी शहर के बीच में है, नीले गुंबद के साथ।", "octagonal mausoleum with a blue tiled dome", 0, {"label": "Durrani mausoleum"}),
  ("بعد میں دارالحکومت کابل منتقل ہو گیا۔", "बाद में दारुल हुकूमत काबुल मुंतक़िल हो गया।", "MAP", 0, {}),
 ]),
 ("باغ اور راستے", "upbeat", [
  ("قندھار کے انار دور دور تک مشہور ہیں۔", "कंधार के अनार दूर दूर तक मशहूर हैं।", "pomegranate orchard, ripe fruit on branches", 0, {"hit": True}),
  ("یہاں سے سڑک سپین بولدک اور چمن کے راستے کوئٹہ تک جاتی ہے، جن کی سیر ہم پہلے کر چکے ہیں۔", "यहाँ से सड़क स्पिन बोल्दक और चमन के रास्ते क्वेटा तक जाती है, जिनकी सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ قندھار", "emotional", [
  ("اناروں کے باغ، پرانی سیڑھیاں، اور ایک سلطنت کی یادیں۔", "अनारों के बाग़, पुरानी सीढ़ियाँ, और एक सल्तनत की यादें।", "desert city at dusk", 0, {}),
  ("یہ تھا قندھار۔", "यह था कंधार।", "city skyline at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Kandahar (second-largest city; founding; Durrani capital 1747; pomegranates)", "https://en.wikipedia.org/wiki/Kandahar"),
 ("Wikipedia, Chilzina (forty steps; Babur's inscription)", "https://en.wikipedia.org/wiki/Chilzina"),
 ("Wikipedia, Durrani Empire (founded 1747; Kandahar its first capital; founder's mausoleum)", "https://en.wikipedia.org/wiki/Durrani_Empire"),
]

build({"title": "Kandahar ki Sair: Anaar ka Shehar | قندھار کی سیر: انار کا شہر",
       "title_ur": "قندھار کی سیر: انار کا شہر", "thumb_ur": "قندھار", "place": "Kandahar, Afghanistan"},
      ['31.61,65.70', 'قندھار', 'AFG', 'کابل@34.53,69.17', 'چمن@30.92,66.45', 'کوئٹہ@30.18,67.00'],
      chapters, sources, 'kandahar.json')
