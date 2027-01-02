from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("تھر کا دل", "mystery", [
  ("ریت کے ٹیلے، مور، اور دور تک پھیلا تھر کا صحرا۔", "रेत के टीले, मोर, और दूर तक फैला थर का सहरा।", "peacock on a sand dune in a desert, morning", 0, S),
  ("اور اس صحرا کے بیچ ایک شہر، جو اپنے میل جول کے لیے مشہور ہے۔", "और इस सहरा के बीच एक शहर, जो अपने मेल जोल के लिए मशहूर है।", "small desert town with colorful houses", 0, {"hit": True}),
  ("آج ہم چلیں گے مٹھی کی سیر پر۔", "आज हम चलेंगे मिट्ठी की सैर पर।", "aerial view of a town among sand dunes, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مٹھی سندھ کے ضلع تھرپارکر کا صدر مقام ہے۔", "मिट्ठी सिंध के ज़िले थरपारकर का सदर मक़ाम है।", "MAP", 0, {}),
  ("ایک خبر رساں ادارے کے مطابق یہاں تقریباً ساٹھ ہزار لوگ رہتے ہیں۔", "एक ख़बर रसाँ इदारे के मुताबिक़ यहाँ तक़रीबन साठ हज़ार लोग रहते हैं।", "busy desert town bazaar, people seen from far", 1, {"stamp": "~60,000", "hit": True}),
  ("دو ہزار سترہ کی مردم شماری میں پورے ضلع تھرپارکر کی آبادی تقریباً ساڑھے سولہ لاکھ تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में पूरे ज़िले थरपारकर की आबादी तक़रीबन साढ़े सोलह लाख थी।", "scattered desert villages, aerial", 0, {"stamp": "2017: 1.647 million"}),
  ("یاد رہے، عمرکوٹ اور میرپور خاص کی سیر ہم پہلے کر چکے ہیں۔ تھر کا دروازہ وہی علاقہ ہے۔", "याद रहे, उमरकोट और मीरपुर ख़ास की सैर हम पहले कर चुके हैं। थर का दरवाज़ा वही इलाक़ा है।", "MAP", 0, {}),
 ]),
 ("میل جول کا شہر", "warm", [
  ("مٹھی میں ہندو اور مسلمان بہت عرصے سے ساتھ رہتے آئے ہیں۔", "मिट्ठी में हिंदू और मुसलमान बहुत अरसे से साथ रहते आए हैं।", "street with a temple and a mosque side by side", 0, {"hit": True}),
  ("اخباروں کی رپورٹوں کے مطابق رمضان میں یہاں کے ہندو گھرانے روزہ داروں کے لیے افطار کا کھانا بناتے ہیں۔", "अख़बारों की रिपोर्टों के मुताबिक़ रमज़ान में यहाँ के हिंदू घराने रोज़ादारों के लिए इफ़्तार का खाना बनाते हैं।", "people seen from far sharing food on mats at dusk", 1, {}),
  ("اور شہر کے بیچ دو صوفی درگاہوں پر سب مل کر لنگر کا انتظام کرتے ہیں۔", "और शहर के बीच दो सूफ़ी दरगाहों पर सब मिल कर लंगर का इंतज़ाम करते हैं।", "big cooking pots at a shrine courtyard", 0, {}),
 ]),
 ("گڈی بھٹ", "upbeat", [
  ("شہر کے پاس ایک اونچا ریتلا ٹیلہ ہے، گڈی بھٹ۔ یہاں سے پورا مٹھی نظر آتا ہے۔", "शहर के पास एक ऊँचा रेतीला टीला है, गड्डी भट। यहाँ से पूरा मिट्ठी नज़र आता है।", "view from a high dune over a desert town at sunset", 0, {"label": "Gaddi Bhit", "hit": True}),
  ("شام کو لوگ یہاں سیر اور ٹھنڈی ہوا کے لیے آتے ہیں۔", "शाम को लोग यहाँ सैर और ठंडी हवा के लिए आते हैं।", "people seen from far sitting on a dune at dusk", 1, {}),
 ]),
 ("خدا حافظ مٹھی", "emotional", [
  ("صحرا کے بیچ ایک شہر، جہاں ساتھ رہنا ہی سب سے بڑی دولت ہے۔", "सहरा के बीच एक शहर, जहाँ साथ रहना ही सबसे बड़ी दौलत है।", "desert at sunset with lights in a town", 0, {}),
  ("یہ تھا مٹھی۔", "यह था मिट्ठी।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Arab News (AFP), Pakistan's Mithi, an oasis of Muslim-Hindu tolerance (~60,000)", "https://www.arabnews.pk/node/1384881/pakistan"),
 ("The News, The harmony of Mithi (2017 district census)", "https://thenews.com.pk/tns/detail/566464-harmony-mithi"),
 ("Dawn, Ramazan brings Hindus and Muslims closer in Thar (two shrines)", "https://www.dawn.com/news/1980716"),
 ("Wikipedia, Mithi (Gaddi Bhit)", "https://en.wikipedia.org/wiki/Mithi"),
]

build({"title": "Mithi ki Sair: Thar ka Dil | مٹھی کی سیر: تھر کا دل",
       "title_ur": "مٹھی کی سیر: تھر کا دل", "thumb_ur": "مٹھی", "place": "Mithi, Pakistan"},
      ['24.74,69.80', 'مٹھی', 'PAK', 'عمرکوٹ@25.36,69.74', 'میرپور خاص@25.53,69.01', 'اسلام کوٹ@24.70,70.18'],
      chapters, sources, 'mithi.json')
