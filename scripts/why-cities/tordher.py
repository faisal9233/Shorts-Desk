from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("صوابی کا دوسرا بازار", "mystery", [
  ("خیبر پختونخوا کے ضلع صوابی میں ایک قصبہ ہے، جسے ضلع کا دوسرا بڑا تجارتی مرکز کہا جاتا ہے۔", "ख़ैबर पख़्तूनख़्वा के ज़िले सवाबी में एक क़स्बा है, जिसे ज़िले का दूसरा बड़ा तिजारती मरकज़ कहा जाता है।", "busy small town bazaar with fruit carts, morning, people seen from far", 1, S),
  ("اس کا ایک پرانا نام بھی تھا، پل یا ڈپو۔", "इसका एक पुराना नाम भी था, पुल या डिपो।", "old bridge over a small stream with a village, sepia look", 0, {"hit": True}),
  ("آج ہم چلیں گے تور ڈھیر کی سیر پر۔", "आज हम चलेंगे तोर ढेर की सैर पर।", "aerial view of a town among green fields with hills behind, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("تور ڈھیر خیبر پختونخوا کے ضلع صوابی کی لاہور تحصیل میں ہے۔", "तोर ढेर ख़ैबर पख़्तूनख़्वा के ज़िले सवाबी की लाहौर तहसील में है।", "MAP", 0, {}),
  ("یہ پنجاب والا لاہور شہر نہیں۔ صوابی ضلع کی ایک تحصیل کا نام بھی لاہور ہے۔", "यह पंजाब वाला लाहौर शहर नहीं। सवाबी ज़िले की एक तहसील का नाम भी लाहौर है।", "MAP", 0, {"label": "لاہور تحصیل، صوابی"}),
  ("دو ہزار تئیس کی مردم شماری میں تور ڈھیر کی آبادی تقریباً چھیالیس ہزار تین سو تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में तोर ढेर की आबादी तक़रीबन छियालीस हज़ार तीन सौ थी।", "village streets with houses and trees, people seen from far", 1, {"stamp": "46,320", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً اکتالیس ہزار تین سو تھی۔", "दो हज़ार सत्रह में यह तक़रीबन इकतालीस हज़ार तीन सौ थी।", "MAP", 0, {"stamp": "2017: 41,319"}),
 ]),
 ("تجارت کا مرکز", "upbeat", [
  ("صوابی شہر کے بعد تور ڈھیر ضلع کا دوسرا بڑا تجارتی قصبہ ہے۔", "सवाबी शहर के बाद तोर ढेर ज़िले का दूसरा बड़ा तिजारती क़स्बा है।", "shops selling grain, cloth and hardware in a small bazaar", 0, {"hit": True}),
  ("آس پاس کے گاؤں کے لوگ یہاں خرید و فروخت کے لیے آتے ہیں۔", "आस पास के गाँव के लोग यहाँ ख़रीद ओ फ़रोख़्त के लिए आते हैं।", "villagers seen from far carrying goods on a dirt road", 1, {}),
  ("صوابی ضلع زرخیز میدانوں کا علاقہ ہے، جہاں کھیتی باڑی لوگوں کی روزی کا بڑا ذریعہ ہے۔", "सवाबी ज़िला ज़रख़ेज़ मैदानों का इलाक़ा है, जहाँ खेती बाड़ी लोगों की रोज़ी का बड़ा ज़रिया है।", "green fields with mountains on the horizon", 0, {}),
  ("یہاں پشتو زبان بولی جاتی ہے، اور مہمان نوازی یہاں کی پہچان ہے۔", "यहाँ पश्तो ज़बान बोली जाती है, और मेहमान नवाज़ी यहाँ की पहचान है।", "men seen from far sitting in a village hujra courtyard", 1, {}),
 ]),
 ("خدا حافظ تور ڈھیر", "emotional", [
  ("ایک چھوٹا سا قصبہ، جو صوابی کے کھیتوں کے بیچ تجارت کا ایک اہم مرکز ہے۔", "एक छोटा सा क़स्बा, जो सवाबी के खेतों के बीच तिजारत का एक अहम मरकज़ है।", "fields at sunset with hills behind", 0, {}),
  ("یہ تھا تور ڈھیر۔", "यह था तोर ढेर।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Tordher (Lahor Tehsil; second trading town; Pul/Depo)", "https://en.wikipedia.org/wiki/Tordher"),
 ("CityPopulation.de, Tordher (2023: 46,320)", "https://citypopulation.de/en/pakistan/khyberpakhtunkhwa/swabi/6210302__tordher"),
 ("Pakistan Bureau of Statistics, 2017 census, Swabi", "https://www.pbs.gov.pk/sites/default/files/population/2017/results/01525.pdf"),
]

build({"title": "Tordher ki Sair: Swabi ka Bazaar | تور ڈھیر کی سیر: صوابی کا بازار",
       "title_ur": "تور ڈھیر کی سیر: صوابی کا بازار", "thumb_ur": "تور ڈھیر", "place": "Tordher, Pakistan"},
      ['34.05,72.37', 'تور ڈھیر', 'PAK', 'صوابی@34.12,72.47', 'مردان@34.20,72.04', 'نوشہرہ@34.02,71.98'],
      chapters, sources, 'tordher.json')
