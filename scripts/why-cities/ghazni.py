from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو مینار", "mystery", [
  ("ایک کھلے میدان میں اینٹوں کے دو پرانے مینار، جن پر باریک نقش بنے ہیں۔", "एक खुले मैदान में ईंटों के दो पुराने मीनार, जिन पर बारीक नक़्श बने हैं।", "two ancient star shaped brick minarets in an open plain", 0, S),
  ("یہ شہر کبھی ایک بڑی سلطنت کا دارالحکومت تھا۔", "यह शहर कभी एक बड़ी सल्तनत का दारुल हुकूमत था।", "old citadel walls on a hill, morning", 0, {"hit": True}),
  ("آج ہم چلیں گے غزنی کی سیر پر۔", "आज हम चलेंगे ग़ज़नी की सैर पर।", "aerial view of a highland town with an old citadel, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("غزنی کابل اور قندھار کے بیچ، اونچے میدان پر، صوبہ غزنی کا صدر مقام ہے۔", "ग़ज़नी काबुल और कंधार के बीच, ऊँचे मैदान पर, सूबा ग़ज़नी का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ سمندر سے دو ہزار میٹر سے زیادہ اونچا ہے۔", "यह समंदर से दो हज़ार मीटर से ज़्यादा ऊँचा है।", "high plateau with snowy mountains in the distance", 0, {"stamp": "2,000+ m", "hit": True}),
 ]),
 ("غزنوی دور", "epic", [
  ("دسویں اور گیارہویں صدی میں یہ غزنوی سلطنت کا دارالحکومت تھا۔", "दसवीं और ग्यारहवीं सदी में यह ग़ज़नवी सल्तनत का दारुल हुकूमत था।", "grand old fortress walls in golden light", 0, {"stamp": "10th–11th century", "hit": True}),
  ("اس زمانے میں یہاں عالم، شاعر اور معمار جمع تھے۔", "उस ज़माने में यहाँ आलिम, शायर और मेमार जमा थे।", "old manuscripts and astronomical instruments on a table", 0, {}),
  ("آج اس دور کی سب سے بڑی نشانی یہ دو مینار ہیں۔", "आज उस दौर की सबसे बड़ी निशानी यह दो मीनार हैं।", "ornate brick minaret, close-up of patterns", 0, {"label": "Minarets of Ghazni"}),
 ]),
 ("شاعر سنائی", "emotional", [
  ("فارسی کے مشہور صوفی شاعر حکیم سنائی کا مقبرہ غزنی میں ہے۔", "फ़ारसी के मशहूर सूफ़ी शायर हकीम सनाई का मक़बरा ग़ज़नी में है।", "small tomb with a turquoise dome in a garden", 0, {"label": "Sanai", "hit": True}),
  ("دو ہزار تیرہ میں غزنی کو اسلامی ثقافت کا دارالحکومت چنا گیا۔", "दो हज़ार तेरह में ग़ज़नी को इस्लामी सक़ाफ़त का दारुल हुकूमत चुना गया।", "old town rooftops with domes", 0, {"stamp": "2013"}),
 ]),
 ("خدا حافظ غزنی", "emotional", [
  ("اونچا میدان، دو پرانے مینار، اور ایک سلطنت کی یاد۔", "ऊँचा मैदान, दो पुराने मीनार, और एक सल्तनत की याद।", "minarets at sunset", 0, {}),
  ("یہ تھا غزنی۔", "यह था ग़ज़नी।", "highland town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Ghazni (Ghaznavid capital; elevation; 2013 capital of Islamic culture; Sanai)", "https://en.wikipedia.org/wiki/Ghazni"),
 ("Wikipedia, Minarets of Ghazni", "https://en.wikipedia.org/wiki/Minarets_of_Ghazni"),
 ("Wikipedia, Sanai (buried in Ghazni)", "https://en.wikipedia.org/wiki/Sanai"),
]

build({"title": "Ghazni ki Sair: Do Meenar | غزنی کی سیر: دو مینار",
       "title_ur": "غزنی کی سیر: دو مینار", "thumb_ur": "غزنی", "place": "Ghazni, Afghanistan"},
      ['33.55,68.42', 'غزنی', 'AFG', 'کابل@34.53,69.17', 'قندھار@31.61,65.70', 'گردیز@33.60,69.22'],
      chapters, sources, 'ghazni.json')
