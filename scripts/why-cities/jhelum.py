from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دریا کے کنارے جنگ", "mystery", [
  ("تقریباً تئیس سو پچاس سال پہلے۔ ایک چوڑے دریا کے ایک کنارے پر یونانی فوج کھڑی ہے، اور دوسرے کنارے پر ایک مقامی بادشاہ اپنے ہاتھیوں کے ساتھ۔", "तक़रीबन तेईस सौ पचास साल पहले। एक चौड़े दरिया के एक किनारे पर यूनानी फ़ौज खड़ी है, और दूसरे किनारे पर एक मक़ामी बादशाह अपने हाथियों के साथ।", "ancient army with war elephants facing soldiers across a wide river, painting style", 0, S),
  ("سکندر اور پورس کی یہ جنگ تاریخ کی مشہور ترین جنگوں میں سے ایک ہے۔", "सिकंदर और पोरस की यह जंग तारीख़ की मशहूर तरीन जंगों में से एक है।", "war elephant charging in a battle, dramatic painting, no gore", 0, {"label": "Hydaspes", "hit": True}),
  ("اور جس دریا کے کنارے یہ لڑی گئی، اسی کے نام پر آج ایک شہر ہے۔", "और जिस दरिया के किनारे यह लड़ी गई, उसी के नाम पर आज एक शहर है।", "wide river at sunrise with a city on its bank", 0, {}),
  ("آج ہم چلیں گے جہلم کی سیر پر۔", "आज हम चलेंगे जेहलम की सैर पर।", "aerial view of a city beside a river with hills behind, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جہلم پنجاب میں دریائے جہلم کے کنارے، ضلع جہلم کا صدر مقام ہے۔", "जेहलम पंजाब में दरियाए जेहलम के किनारे, ज़िला जेहलम का सदर मक़ाम है।", "MAP", 0, {}),
  ("ایک ذریعے کے مطابق دو ہزار تئیس میں شہر کی آبادی تقریباً دو لاکھ اکانوے ہزار تھی۔", "एक ज़रिये के मुताबिक़ दो हज़ार तेईस में शहर की आबादी तक़रीबन दो लाख इक्यानवे हज़ार थी।", "busy city street with shops, people seen from far", 1, {"stamp": "~291,022", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً تیرہ لاکھ بیاسی ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन तेरह लाख बयासी हज़ार।", "green hills and villages, aerial", 0, {"stamp": "1,382,308"}),
  ("جہلم کو فوجیوں کا شہر کہا جاتا ہے۔ صدیوں سے یہاں کے بہت سے لوگ فوج میں جاتے رہے ہیں۔", "जेहलम को फ़ौजियों का शहर कहा जाता है। सदियों से यहाँ के बहुत से लोग फ़ौज में जाते रहे हैं।", "soldiers seen from far marching on a parade ground", 1, {"label": "City of Soldiers"}),
 ]),
 ("پورس کی سرزمین", "epic", [
  ("ہائڈاسپیز، یونانیوں نے دریائے جہلم کو یہی نام دیا تھا۔", "हाइडास्पीज़, यूनानियों ने दरियाए जेहलम को यही नाम दिया था।", "old greek map with a river marked, parchment", 0, {"label": "Hydaspes"}),
  ("کہا جاتا ہے کہ یہ جنگ شہر کے قریب دریا کے کنارے ہوئی، مگر ٹھیک جگہ پر ماہرین میں اختلاف ہے۔", "कहा जाता है कि यह जंग शहर के क़रीब दरिया के किनारे हुई, मगर ठीक जगह पर माहिरीन में इख़्तिलाफ़ है।", "river bend with flat land, morning mist", 0, {}),
  ("ایک خیال یہ بھی ہے کہ یہ شہر کبھی پورس کی سلطنت کا دارالحکومت تھا۔", "एक ख़याल यह भी है कि यह शहर कभी पोरस की सल्तनत का दारुल हुकूमत था।", "ancient king's palace on a river, painting style", 0, {"hit": True}),
  ("جنگ کے بعد سکندر نے پورس کی بہادری سے متاثر ہو کر اسے اس کی سلطنت واپس دے دی، ایسا یونانی مورخ لکھتے ہیں۔", "जंग के बाद सिकंदर ने पोरस की बहादुरी से मुतास्सिर हो कर उसे उसकी सल्तनत वापस दे दी, ऐसा यूनानी मुअर्रिख़ लिखते हैं।", "two kings seen from far meeting after a battle, painting style", 0, {}),
 ]),
 ("قلعہ روہتاس", "epic", [
  ("شہر سے تقریباً اٹھارہ کلومیٹر شمال مغرب میں، ایک گھاٹی میں قلعہ روہتاس ہے۔", "शहर से तक़रीबन अठारह किलोमीटर उत्तर पच्छिम में, एक घाटी में क़िला रोहतास है।", "massive stone fort walls winding over hills", 0, {"label": "قلعہ روہتاس", "stamp": "~18 km", "hit": True}),
  ("اسے سولہویں صدی میں شیر شاہ سوری نے بنوایا۔", "इसे सोलहवीं सदी में शेर शाह सूरी ने बनवाया।", "grand fort gate with arches, afternoon light", 0, {}),
  ("یہ پاکستان کے ان چھ مقامات میں سے ہے جو یونیسکو کے عالمی ورثے میں شامل ہیں۔", "यह पाकिस्तान के उन छह मक़ामात में से है जो यूनेस्को के आलमी विरसे में शामिल हैं।", "fort ramparts at sunset with a wide view", 0, {"label": "UNESCO"}),
 ]),
 ("لکڑی اور ڈیم", "warm", [
  ("کبھی کشمیر کے جنگلوں سے لکڑی کے لٹھے دریا میں بہہ کر جہلم آتے تھے، اور یہ پورے پنجاب کی لکڑی کی منڈی تھا۔", "कभी कश्मीर के जंगलों से लकड़ी के लट्ठे दरिया में बह कर जेहलम आते थे, और यह पूरे पंजाब की लकड़ी की मंडी था।", "logs floating down a river, sepia photograph look", 0, {"hit": True}),
  ("پھر انیس سو سڑسٹھ میں شہر سے تقریباً تیس کلومیٹر دور منگلا ڈیم بنا۔", "फिर उन्नीस सौ सड़सठ में शहर से तक़रीबन तीस किलोमीटर दूर मंगला डैम बना।", "huge dam with a reservoir among hills, aerial", 0, {"label": "منگلا ڈیم", "stamp": "1967"}),
  ("ڈیم کے بعد لٹھے دریا میں بہہ کر نہیں آ سکتے تھے، اور لکڑی کی وہ تجارت ختم ہو گئی۔", "डैम के बाद लट्ठे दरिया में बह कर नहीं आ सकते थे, और लकड़ी की वह तिजारत ख़त्म हो गई।", "empty old timber yard by a river", 0, {}),
  ("مگر منگلا ڈیم ملک کو بجلی اور پانی دینے والے سب سے بڑے منصوبوں میں سے ایک بن گیا۔", "मगर मंगला डैम मुल्क को बिजली और पानी देने वाले सबसे बड़े मंसूबों में से एक बन गया।", "power lines stretching from a dam over hills", 0, {}),
 ]),
 ("خدا حافظ جہلم", "emotional", [
  ("ایک شہر جہاں سکندر اور پورس لڑے، جہاں شیر شاہ کا قلعہ ہے، اور جس کے بیٹے آج بھی وطن کی حفاظت کرتے ہیں۔", "एक शहर जहाँ सिकंदर और पोरस लड़े, जहाँ शेर शाह का क़िला है, और जिसके बेटे आज भी वतन की हिफ़ाज़त करते हैं।", "river at sunset with fort silhouette", 0, {}),
  ("یہ تھا جہلم۔", "यह था जेहलम।", "city at dusk on the river, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "river road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jhelum (Hydaspes; Rohtas; Mangla; City of Soldiers; timber)", "https://en.wikipedia.org/wiki/Jhelum"),
 ("Wikipedia, History of Jhelum", "https://en.wikipedia.org/wiki/History_of_Jhelum"),
 ("CityPopulation.de, Jhelum (MC 2023: 291,022)", "https://citypopulation.de/en/pakistan/punjab/jhelum/7120102__jhelum/"),
 ("Wikipedia, Jhelum District (2023: 1,382,308)", "https://en.wikipedia.org/wiki/Jhelum_District"),
 ("Livius, Hydaspes", "https://www.livius.org/battle/hydaspes/"),
 ("Wikipedia, Rohtas Fort", "https://en.wikipedia.org/wiki/Rohtas_Fort"),
 ("Wikipedia, Mangla Dam", "https://en.wikipedia.org/wiki/Mangla_Dam"),
]

build({"title": "Jhelum ki Sair: Sikandar aur Porus | جہلم کی سیر: سکندر اور پورس",
       "title_ur": "جہلم کی سیر: سکندر اور پورس", "thumb_ur": "جہلم: سکندر بمقابلہ پورس", "place": "Jhelum, Pakistan"},
      ['32.93,73.73', 'جہلم', 'PAK', 'قلعہ روہتاس@32.96,73.58', 'منگلا@33.14,73.64', 'گجرات@32.57,74.08'],
      chapters, sources, 'jhelum.json')
