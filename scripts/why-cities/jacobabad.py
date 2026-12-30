from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("آگ کا شہر", "mystery", [
  ("جون کی ایک دوپہر۔ سڑکیں خالی ہیں، ہوا جیسے بھٹی سے نکل رہی ہو۔", "जून की एक दोपहर। सड़कें ख़ाली हैं, हवा जैसे भट्टी से निकल रही हो।", "empty sunbaked street with heat haze, harsh midday sun", 0, S),
  ("تھرمامیٹر پچاس ڈگری سے اوپر جا رہا ہے۔", "थर्मामीटर पचास डिग्री से ऊपर जा रहा है।", "thermometer showing over 50 degrees in bright sun, close up", 0, {"stamp": "50°C+", "hit": True}),
  ("یہ دنیا کے سب سے گرم شہروں میں سے ایک ہے۔", "यह दुनिया के सबसे गर्म शहरों में से एक है।", "man seen from far pouring water over his head at a hand pump", 1, {}),
  ("آج ہم چلیں گے جیکب آباد کی سیر پر۔", "आज हम चलेंगे जैकबाबाद की सैर पर।", "aerial view of a flat hot city with heat haze, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جیکب آباد شمالی سندھ میں ضلع جیکب آباد کا صدر مقام ہے، بلوچستان کی سرحد کے قریب۔", "जैकबाबाद उत्तरी सिंध में ज़िला जैकबाबाद का सदर मक़ाम है, बलूचिस्तान की सरहद के क़रीब।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ انیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख उन्नीस हज़ार थी।", "busy city bazaar, people seen from far under shade cloths", 1, {"stamp": "219,315", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً گیارہ لاکھ چوہتر ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन ग्यारह लाख चौहत्तर हज़ार।", "villages among rice fields, aerial", 0, {"stamp": "1,174,097"}),
 ]),
 ("خان گڑھ سے جیکب آباد", "epic", [
  ("اٹھارہ سو سینتالیس میں یہاں خان گڑھ نام کا ایک گاؤں تھا۔", "अठारह सौ सैंतालीस में यहाँ ख़ान गढ़ नाम का एक गाँव था।", "small desert village with mud houses, sepia painting style", 0, {"label": "خان گڑھ", "stamp": "1847"}),
  ("ایسٹ انڈیا کمپنی کے ایک انگریز فوجی افسر نے اسی گاؤں کی جگہ ایک نیا شہر بسایا۔", "ईस्ट इंडिया कंपनी के एक अंग्रेज़ फ़ौजी अफ़सर ने इसी गाँव की जगह एक नया शहर बसाया।", "colonial officer seen from far on horseback in a desert, painting style", 0, {"hit": True}),
  ("شہر کا نام اسی افسر کے نام پر رکھا گیا، اور آج تک وہی نام چلا آ رہا ہے۔", "शहर का नाम इसी अफ़सर के नाम पर रखा गया, और आज तक वही नाम चला आ रहा है।", "old colonial building with arches, afternoon", 0, {}),
  ("کہا جاتا ہے کہ اس نے کہا تھا، میں اس ویرانے کو باغ بناؤں گا اور یہیں مروں گا۔", "कहा जाता है कि उसने कहा था, मैं इस वीराने को बाग़ बनाऊँगा और यहीं मरूँगा।", "barren land turning into a green garden, painting style", 0, {}),
  ("اور اٹھارہ سو اٹھاون میں وہ واقعی یہیں فوت ہوا۔", "और अठारह सौ अट्ठावन में वह वाक़ई यहीं फ़ौत हुआ।", "old colonial cemetery with stone graves, quiet morning", 0, {"stamp": "1858"}),
 ]),
 ("گرمی کی حد", "sad", [
  ("جون میں یہاں درجہ حرارت انچاس سے ترپن ڈگری تک پہنچ جاتا ہے۔", "जून में यहाँ दर्जा ए हरारत उनचास से तिरपन डिग्री तक पहुँच जाता है।", "sun blazing over a dusty city, heat haze", 0, {"stamp": "49–53°C", "hit": True}),
  ("اور مسئلہ صرف گرمی نہیں۔ نمی کے ساتھ مل کر یہ گرمی انسانی جسم کی برداشت کی حد کو چھونے لگتی ہے۔", "और मसला सिर्फ़ गर्मी नहीं। नमी के साथ मिल कर यह गर्मी इंसानी जिस्म की बर्दाश्त की हद को छूने लगती है।", "sweating workers seen from far resting in shade", 1, {}),
  ("سائنسدان اسے ویٹ بلب درجہ حرارت کہتے ہیں۔ اس کی ایک خاص حد کے بعد جسم پسینے سے خود کو ٹھنڈا نہیں کر پاتا۔", "साइंसदान इसे वेट बल्ब दर्जा ए हरारत कहते हैं। इसकी एक ख़ास हद के बाद जिस्म पसीने से ख़ुद को ठंडा नहीं कर पाता।", "simple diagram of a thermometer with a wet cloth bulb, illustration", 0, {"label": "Wet-bulb"}),
  ("جیکب آباد ان چند جگہوں میں سے ہے جہاں یہ خطرناک حد کئی بار پار ہو چکی ہے۔", "जैकबाबाद उन चंद जगहों में से है जहाँ यह ख़तरनाक हद कई बार पार हो चुकी है।", "MAP", 0, {}),
  ("بجلی کی کمی اور پانی کی قلت اس گرمی کو اور بھی مشکل بنا دیتی ہے۔", "बिजली की कमी और पानी की क़िल्लत इस गर्मी को और भी मुश्किल बना देती है।", "people seen from far filling water containers at a tap", 1, {}),
 ]),
 ("زندگی چلتی رہتی ہے", "warm", [
  ("پھر بھی یہاں کے لوگ ہمت نہیں ہارتے۔ وہ صبح سویرے اور شام کو کام کرتے ہیں، اور دوپہر سائے میں گزارتے ہیں۔", "फिर भी यहाँ के लोग हिम्मत नहीं हारते। वह सुबह सवेरे और शाम को काम करते हैं, और दोपहर साए में गुज़ारते हैं।", "busy market at early morning with soft light, people seen from far", 1, {}),
  ("سڑکوں پر ٹھنڈے پانی اور شربت کی سبیلیں لگتی ہیں۔", "सड़कों पर ठंडे पानी और शरबत की सबीलें लगती हैं।", "roadside stall serving cold drinks from clay pots", 0, {"hit": True}),
  ("اور آس پاس کے کھیتوں میں چاول اور گندم اگائی جاتی ہے۔", "और आस पास के खेतों में चावल और गेहूँ उगाई जाती है।", "green paddy field under a hot sky", 0, {}),
 ]),
 ("خدا حافظ جیکب آباد", "emotional", [
  ("ایک شہر جو ایک ویران گاؤں کی جگہ بسا، اور آج دنیا کو بتاتا ہے کہ بڑھتی گرمی کا مطلب کیا ہے۔", "एक शहर जो एक वीरान गाँव की जगह बसा, और आज दुनिया को बताता है कि बढ़ती गर्मी का मतलब क्या है।", "red sunset over a flat hot city", 0, {}),
  ("یہ تھا جیکب آباد۔", "यह था जैकबाबाद।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road at dawn through flat fields, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jacobabad (Khangarh 1847; 2023: 219,315; heat)", "https://en.wikipedia.org/wiki/Jacobabad"),
 ("Wikipedia, Jacobabad District (2023: 1,174,097)", "https://en.wikipedia.org/wiki/Jacobabad_District"),
 ("Dawn, Sizzling heat and water-logging of Jacobabad", "https://dawn.com/news/1608621"),
 ("Inside Climate News, One of the hottest cities on the planet (wet-bulb)", "https://insideclimatenews.org/?p=63134"),
 ("FIBIS Wiki, Jacobabad (founder 1847; died 1858)", "https://wiki.fibis.org/w/Jacobabad"),
]

build({"title": "Jacobabad ki Sair: Garmi ki Hadd | جیکب آباد کی سیر: گرمی کی حد",
       "title_ur": "جیکب آباد کی سیر: گرمی کی حد", "thumb_ur": "جیکب آباد: 50°C+", "place": "Jacobabad, Pakistan"},
      ['28.28,68.44', 'جیکب آباد', 'PAK', 'شکارپور@27.96,68.64', 'سکھر@27.71,68.86', 'سبی@29.54,67.88'],
      chapters, sources, 'jacobabad.json')
