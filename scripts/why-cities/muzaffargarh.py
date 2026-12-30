from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو دریاؤں کے بیچ", "mystery", [
  ("نقشے پر دیکھیں تو ایک لمبی سی زمین ہے، جس کے ایک طرف دریائے چناب بہتا ہے اور دوسری طرف دریائے سندھ۔", "नक़्शे पर देखें तो एक लंबी सी ज़मीन है, जिसके एक तरफ़ दरियाए चनाब बहता है और दूसरी तरफ़ दरियाए सिंध।", "MAP", 0, S),
  ("اسی زمین پر، چناب کے کنارے، سترہ سو چورانوے میں ایک نواب نے ایک قلعہ بنوایا۔", "इसी ज़मीन पर, चनाब के किनारे, सत्रह सौ चौरानवे में एक नवाब ने एक क़िला बनवाया।", "old mud brick fort walls beside a river, painting style", 0, {"stamp": "1794", "hit": True}),
  ("اور اس قلعے کے اندر ایک شہر نے جنم لیا۔", "और इस क़िले के अंदर एक शहर ने जन्म लिया।", "narrow old town lanes inside fort walls, warm light", 0, {}),
  ("آج ہم چلیں گے مظفرگڑھ کی سیر پر۔", "आज हम चलेंगे मुज़फ़्फ़रगढ़ की सैर पर।", "aerial view of a city near a wide river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مظفرگڑھ جنوبی پنجاب میں ضلع مظفرگڑھ کا صدر مقام ہے، ملتان کے بالکل مغرب میں۔", "मुज़फ़्फ़रगढ़ दक्षिणी पंजाब में ज़िला मुज़फ़्फ़रगढ़ का सदर मक़ाम है, मुल्तान के बिल्कुल मग़रिब में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ چھتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख छत्तीस हज़ार थी।", "busy city bazaar with shops and rickshaws, people seen from far", 1, {"stamp": "235,541", "hit": True}),
  ("ضلع کے مشرق میں چناب کے پار ملتان اور خانیوال ہیں، اور مغرب میں سندھ کے پار ڈیرہ غازی خان اور راجن پور۔", "ज़िले के पूरब में चनाब के पार मुल्तान और ख़ानेवाल हैं, और मग़रिब में सिंध के पार डेरा ग़ाज़ी ख़ान और राजनपुर।", "MAP", 0, {}),
  ("یعنی یہ ضلع دو بڑے دریاؤں کے بیچ ایک لمبی پٹی ہے۔", "यानी यह ज़िला दो बड़े दरियाओं के बीच एक लंबी पट्टी है।", "two rivers seen from high above with farmland between", 0, {"label": "چناب ↔ سندھ"}),
 ]),
 ("مظفر کا قلعہ", "epic", [
  ("شہر کو ملتان کے گورنر نواب مظفر خان نے بسایا۔", "शहर को मुल्तान के गवर्नर नवाब मुज़फ़्फ़र ख़ान ने बसाया।", "nawab on horseback seen from far with soldiers, painting style", 0, {}),
  ("مظفرگڑھ کا مطلب ہے، مظفر کا قلعہ۔ پرانا شہر اسی قلعے کی دیواروں کے اندر بسا تھا۔", "मुज़फ़्फ़रगढ़ का मतलब है, मुज़फ़्फ़र का क़िला। पुराना शहर इसी क़िले की दीवारों के अंदर बसा था।", "old fort gate with heavy wooden doors, close up", 0, {"label": "مظفر + گڑھ = قلعہ", "hit": True}),
  ("نواب مظفر خان کے خاندانی نام پر ذرائع میں فرق ہے، کچھ سدوزئی لکھتے ہیں اور کچھ خیشگی۔", "नवाब मुज़फ़्फ़र ख़ान के ख़ानदानी नाम पर ज़राए में फ़र्क़ है, कुछ सदोज़ई लिखते हैं और कुछ ख़ेशगी।", "old persian manuscript page, close up", 0, {}),
  ("اٹھارہ سو اٹھارہ میں سکھ فوج نے ملتان کا محاصرہ کیا۔ نواب مظفر خان اپنے شہر کا دفاع کرتے ہوئے مارے گئے۔", "अठारह सौ अठारह में सिख फ़ौज ने मुल्तान का मुहासरा किया। नवाब मुज़फ़्फ़र ख़ान अपने शहर का दिफ़ा करते हुए मारे गए।", "old fort under siege with smoke, painting style, no gore", 0, {"stamp": "1818"}),
 ]),
 ("بجلی اور تیل", "modern", [
  ("آج مظفرگڑھ کا ضلع پاکستان کی توانائی کے لیے بہت اہم ہے۔", "आज मुज़फ़्फ़रगढ़ का ज़िला पाकिस्तान की तवानाई के लिए बहुत अहम है।", "power plant chimneys at sunset", 0, {"hit": True}),
  ("یہاں کوٹ ادو میں ایک بڑا بجلی گھر ہے، اور مظفرگڑھ میں بھی ایک تھرمل پاور سٹیشن ہے۔", "यहाँ कोट अद्दू में एक बड़ा बिजली घर है, और मुज़फ़्फ़रगढ़ में भी एक थर्मल पावर स्टेशन है।", "thermal power station with cooling towers, daylight", 0, {}),
  ("اور قریب ہی پاک عرب ریفائنری ہے، جہاں خام تیل صاف کیا جاتا ہے۔", "और क़रीब ही पाक अरब रिफ़ाइनरी है, जहाँ ख़ाम तेल साफ़ किया जाता है।", "oil refinery towers and pipes, evening lights", 0, {"label": "PARCO"}),
  ("اور زمین زرخیز ہے، کیونکہ دونوں دریاؤں کا پانی اسے سیراب کرتا ہے۔", "और ज़मीन ज़रख़ेज़ है, क्योंकि दोनों दरियाओं का पानी इसे सैराब करता है।", "green fields along a canal, aerial", 0, {}),
 ]),
 ("سیلاب", "sad", [
  ("دو دریاؤں کے بیچ ہونا نعمت بھی ہے اور خطرہ بھی۔", "दो दरियाओं के बीच होना नेमत भी है और ख़तरा भी।", "river overflowing into fields, grey sky", 0, {}),
  ("دو ہزار دس کے بڑے سیلاب میں مظفرگڑھ ضلع سب سے زیادہ متاثر ہونے والے علاقوں میں سے تھا۔", "दो हज़ार दस के बड़े सैलाब में मुज़फ़्फ़रगढ़ ज़िला सबसे ज़्यादा मुतास्सिर होने वाले इलाक़ों में से था।", "flooded village with water up to rooftops, aerial", 0, {"stamp": "2010", "hit": True}),
  ("پنجاب میں سب سے زیادہ متاثرہ گاؤں، تین سو تئیس، اسی ضلع میں تھے۔ مظفرگڑھ اور کوٹ ادو کی تحصیلیں پانی میں ڈوب گئیں۔", "पंजाब में सबसे ज़्यादा मुतास्सिरा गाँव, तीन सौ तेईस, इसी ज़िले में थे। मुज़फ़्फ़रगढ़ और कोट अद्दू की तहसीलें पानी में डूब गईं।", "MAP", 0, {"stamp": "323 villages"}),
  ("ایک ذریعے کے مطابق ضلع میں سات لاکھ سے زیادہ لوگوں کو گھر چھوڑنے پڑے، مگر انہوں نے پھر سے اپنے گاؤں بسائے۔", "एक ज़रिये के मुताबिक़ ज़िले में सात लाख से ज़्यादा लोगों को घर छोड़ने पड़े, मगर उन्होंने फिर से अपने गाँव बसाए।", "villagers seen from far rebuilding mud houses after a flood", 1, {}),
 ]),
 ("خدا حافظ مظفرگڑھ", "emotional", [
  ("ایک شہر جو ایک نواب کے قلعے میں پیدا ہوا، اور دو دریاؤں کے بیچ آج بھی ملک کو بجلی اور تیل دیتا ہے۔", "एक शहर जो एक नवाब के क़िले में पैदा हुआ, और दो दरियाओं के बीच आज भी मुल्क को बिजली और तेल देता है।", "river at sunset with a city in the distance", 0, {}),
  ("یہ تھا مظفرگڑھ۔", "यह था मुज़फ़्फ़रगढ़।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "river road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Muzaffargarh (1794; Fort of Muzaffar; 2023: 235,541; Chenab)", "https://en.wikipedia.org/wiki/Muzaffargarh"),
 ("Wikipedia, Muzaffargarh District (Chenab and Indus borders)", "https://en.wikipedia.org/wiki/Muzaffargarh_District"),
 ("Wikipedia, Muzaffar Khan Sadozai (1818 siege of Multan)", "https://en.wikipedia.org/wiki/Muzaffar_Khan_Sadozai"),
 ("District Government Muzaffargarh, District history", "https://muzaffargarh.punjab.gov.pk/district_history"),
 ("Wikipedia, Kot Addu Power Plant", "https://en.wikipedia.org/wiki/Kot_Addu_Power_Plant"),
 ("Wikipedia, Pak-Arab Refinery", "https://en.wikipedia.org/wiki/Pak-Arab_Refinery"),
 ("Wikipedia, 2010 Pakistan floods", "https://en.wikipedia.org/wiki/2010_Pakistan_floods"),
 ("Dawn, Muzaffargarh town gives a haunted look (2010)", "https://www.dawn.com/news/857604"),
 ("PreventionWeb, Impacts of flood on livelihoods: southern Punjab (323 villages)", "https://www.preventionweb.net/go/72593"),
]

build({"title": "Muzaffargarh ki Sair: Do Daryaon ke Beech | مظفرگڑھ کی سیر: دو دریاؤں کے بیچ",
       "title_ur": "مظفرگڑھ کی سیر: دو دریاؤں کے بیچ", "thumb_ur": "مظفرگڑھ: مظفر کا قلعہ", "place": "Muzaffargarh, Pakistan"},
      ['30.07,71.19', 'مظفرگڑھ', 'PAK', 'ملتان@30.20,71.47', 'کوٹ ادو@30.47,70.97', 'ڈیرہ غازی خان@30.05,70.63'],
      chapters, sources, 'muzaffargarh.json')
