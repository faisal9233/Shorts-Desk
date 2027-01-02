from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پرانا نام", "mystery", [
  ("کہا جاتا ہے کہ چودھویں صدی میں اس جگہ کا نام کچھ اور تھا، تیرتھ گڑھ۔", "कहा जाता है कि चौदहवीं सदी में इस जगह का नाम कुछ और था, तीरथ गढ़।", "old village with mud walls and a small fort, painting style", 0, {**S, "label": "تیرتھ گڑھ"}),
  ("پھر یہ نام بدلا، اور ایک صوفی بزرگ کی نسبت سے نیا نام پڑا۔", "फिर यह नाम बदला, और एक सूफ़ी बुज़ुर्ग की निस्बत से नया नाम पड़ा।", "small rural sufi shrine with a green dome at dusk", 0, {"hit": True}),
  ("آج ہم چلیں گے شاہکوٹ کی سیر پر۔", "आज हम चलेंगे शाहकोट की सैर पर।", "aerial view of a small town among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("شاہکوٹ پنجاب کے ضلع ننکانہ صاحب کی ایک تحصیل اور قصبہ ہے۔", "शाहकोट पंजाब के ज़िले ननकाना साहिब की एक तहसील और क़स्बा है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں قصبے کی آبادی تقریباً نواسی ہزار چھ سو تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में क़स्बे की आबादी तक़रीबन नवासी हज़ार छह सौ थी।", "town bazaar with shops and rickshaws, people seen from far", 1, {"stamp": "89,638", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً تہتر ہزار پانچ سو تھی۔", "दो हज़ार सत्रह में यह तक़रीबन तिहत्तर हज़ार पाँच सौ थी।", "MAP", 0, {"stamp": "73,491"}),
  ("اور پوری تحصیل کی آبادی تقریباً تین لاکھ ہے۔", "और पूरी तहसील की आबादी तक़रीबन तीन लाख है।", "villages among wheat fields, aerial", 0, {"stamp": "299,815"}),
  ("ننکانہ صاحب ضلع دو ہزار پانچ میں شیخوپورہ سے الگ کر کے بنایا گیا تھا۔", "ननकाना साहिब ज़िला दो हज़ार पाँच में शेख़ूपुरा से अलग कर के बनाया गया था।", "MAP", 0, {"stamp": "2005"}),
 ]),
 ("صوفی کا نام", "epic", [
  ("ایک ذریعے کے مطابق شاہکوٹ کا نام مشہور صوفی بزرگ مراد شاہ کے نام پر رکھا گیا۔", "एक ज़रिये के मुताबिक़ शाहकोट का नाम मशहूर सूफ़ी बुज़ुर्ग मुराद शाह के नाम पर रखा गया।", "people seen from far visiting a sufi shrine courtyard", 1, {"label": "شاہ + کوٹ", "hit": True}),
  ("کوٹ کا مطلب ہے قلعہ یا قلعہ بند بستی۔ پنجاب میں بہت سے شہروں کے نام میں یہ لفظ آتا ہے۔", "कोट का मतलब है क़िला या क़िलाबंद बस्ती। पंजाब में बहुत से शहरों के नाम में यह लफ़्ज़ आता है।", "old brick fort wall with a wooden gate, close up", 0, {"label": "کوٹ = قلعہ"}),
  ("انیس سو ساٹھ میں شاہکوٹ کو ٹاؤن کمیٹی کا درجہ ملا۔", "उन्नीस सौ साठ में शाहकोट को टाउन कमेटी का दर्जा मिला।", "old municipal office building, sepia look", 0, {"stamp": "1960"}),
  ("آج یہاں ایک پہاڑی پارک بھی ہے، جسے ایک تھیم پارک میں بدلنے کا منصوبہ ہے۔", "आज यहाँ एक पहाड़ी पार्क भी है, जिसे एक थीम पार्क में बदलने का मंसूबा है।", "small rocky hill with a park and walking path, afternoon", 0, {}),
 ]),
 ("کھیتوں کے بیچ", "upbeat", [
  ("شاہکوٹ ننکانہ صاحب اور فیصل آباد کے بیچ کا علاقہ ہے، جہاں زمین زرخیز اور کھیت ہرے بھرے ہیں۔", "शाहकोट ननकाना साहिब और फ़ैसलाबाद के बीच का इलाक़ा है, जहाँ ज़मीन ज़रख़ेज़ और खेत हरे भरे हैं।", "MAP", 0, {}),
  ("یہاں کے لوگ زیادہ تر کھیتی باڑی اور چھوٹے کاروبار سے روزی کماتے ہیں۔", "यहाँ के लोग ज़्यादा तर खेती बाड़ी और छोटे कारोबार से रोज़ी कमाते हैं।", "farmer seen from far driving a tractor in a field at dawn", 1, {}),
  ("قصبے کی آبادی ہر سال بڑھ رہی ہے، اور یہ ایک چھوٹے شہر کی شکل لے رہا ہے۔", "क़स्बे की आबादी हर साल बढ़ रही है, और यह एक छोटे शहर की शक्ल ले रहा है।", "new shops and houses on a town road", 0, {"hit": True}),
 ]),
 ("خدا حافظ شاہکوٹ", "emotional", [
  ("ایک قصبہ جس کا نام ایک صوفی سے جڑا ہے، اور جس کی جڑیں صدیوں پرانی ہیں۔", "एक क़स्बा जिसका नाम एक सूफ़ी से जुड़ा है, और जिसकी जड़ें सदियों पुरानी हैं।", "fields at sunset with a shrine dome in the distance", 0, {}),
  ("یہ تھا شاہکوٹ۔", "यह था शाहकोट।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Shah Kot Tehsil", "https://en.wikipedia.org/wiki/Shah_Kot_Tehsil"),
 ("CityPopulation.de, Shahkot (2017: 73,491; 2023: 89,638)", "https://citypopulation.de/en/pakistan/punjab/nankana_sahib/7360302__shāhkot/"),
 ("CityPopulation.de, Nankana Sahib (Shahkot Tehsil 2023: 299,815)", "https://citypopulation.de/en/pakistan/punjab/736__nankana_sahib"),
 ("Wikipedia, Nankana Sahib District (2005)", "https://en.wikipedia.org/wiki/Nankana_Sahib_District"),
 ("Graana, Shahkot town: a complete lowdown (Terrath Garh; Murad Shah; 1960; hill park)", "https://graana.com/blog/shahkot-town-a-complete-lowdown"),
]

build({"title": "Shahkot ki Sair: Sufi ka Naam | شاہکوٹ کی سیر: صوفی کا نام",
       "title_ur": "شاہکوٹ کی سیر: صوفی کا نام", "thumb_ur": "شاہکوٹ", "place": "Shahkot, Pakistan"},
      ['31.57,73.48', 'شاہکوٹ', 'PAK', 'ننکانہ صاحب@31.45,73.71', 'فیصل آباد@31.42,73.08', 'سانگلہ ہل@31.71,73.38'],
      chapters, sources, 'shahkot.json')
