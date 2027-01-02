from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دنیا کا سب سے گرم اپریل", "mystery", [
  ("تیس اپریل دو ہزار اٹھارہ۔ دوپہر کا وقت ہے، اور سڑکیں خالی ہیں۔", "तीस अप्रैल दो हज़ार अट्ठारह। दोपहर का वक़्त है, और सड़कें ख़ाली हैं।", "empty city street under blazing sun with heat haze, shimmering air", 0, {**S, "stamp": "30.04.2018"}),
  ("تھرمامیٹر پچاس اعشاریہ دو ڈگری سینٹی گریڈ دکھا رہا ہے۔", "थर्मामीटर पचास दशमलव दो डिग्री सेंटीग्रेड दिखा रहा है।", "thermometer showing extreme heat in bright sunlight, close up", 0, {"stamp": "50.2°C", "hit": True}),
  ("ماہرین کے مطابق یہ شاید زمین پر اپریل کے مہینے میں ریکارڈ ہونے والا سب سے زیادہ قابل بھروسہ درجہ حرارت تھا۔", "माहिरीन के मुताबिक़ यह शायद ज़मीन पर अप्रैल के महीने में रिकॉर्ड होने वाला सबसे ज़्यादा क़ाबिल ए भरोसा दर्जा ए हरारत था।", "world map with a glowing red dot in south asia, dark background", 0, {}),
  ("آج ہم چلیں گے نوابشاہ کی سیر پر۔", "आज हम चलेंगे नवाबशाह की सैर पर।", "aerial view of a town in green sindh farmland, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("نوابشاہ سندھ کے بیچ میں ہے، حیدرآباد کے شمال میں۔", "नवाबशाह सिंध के बीच में है, हैदराबाद के उत्तर में।", "MAP", 0, {}),
  ("دریائے سندھ شہر کے مغرب میں کچھ فاصلے پر بہتا ہے۔", "दरियाए सिंध शहर के मग़रिब में कुछ फ़ासले पर बहता है।", "MAP", 0, {}),
  ("آج اس کا سرکاری نام شہید بینظیر آباد ہے، مگر زیادہ تر لوگ اسے اب بھی نوابشاہ ہی کہتے ہیں۔", "आज इसका सरकारी नाम शहीद बेनज़ीराबाद है, मगर ज़्यादा तर लोग इसे अब भी नवाबशाह ही कहते हैं।", "MAP", 0, {"label": "شہید بینظیر آباد"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً تین لاکھ تریسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन तीन लाख तिरसठ हज़ार थी।", "busy market street with rickshaws and donkey carts, people seen from far", 1, {"stamp": "363,138"}),
  ("پورے ضلع میں تقریباً اٹھارہ لاکھ پینتالیس ہزار لوگ رہتے ہیں، جن میں سے تقریباً ایک تہائی شہروں میں رہتے ہیں۔", "पूरे ज़िले में तक़रीबन अठारह लाख पैंतालीस हज़ार लोग रहते हैं, जिनमें से तक़रीबन एक तिहाई शहरों में रहते हैं।", "village with mud houses among banana and sugarcane fields, morning", 0, {"stamp": "1,845,102"}),
  ("ضلع میں نوابشاہ کے علاوہ سکرنڈ، دوڑ اور قاضی احمد کی تحصیلیں بھی ہیں۔", "ज़िले में नवाबशाह के अलावा सकरंड, दौड़ और क़ाज़ी अहमद की तहसीलें भी हैं।", "MAP", 0, {}),
  ("یہ شہید بینظیر آباد ڈویژن کا صدر مقام ہے، اور کراچی سے لاہور جانے والی ریلوے لائن پر ایک اہم جنکشن ہے۔", "यह शहीद बेनज़ीराबाद डिवीज़न का सदर मक़ाम है, और कराची से लाहौर जाने वाली रेलवे लाइन पर एक अहम जंक्शन है।", "train at a busy station platform in sindh, afternoon", 0, {}),
 ]),
 ("نصرت سے نوابشاہ تک", "epic", [
  ("ایک ذریعے کے مطابق اس جگہ کا پرانا نام نصرت تھا۔", "एक ज़रिये के मुताबिक़ इस जगह का पुराना नाम नुसरत था।", "small old village with mud houses by a canal, painting style", 0, {"label": "نصرت"}),
  ("انگریزوں نے انیس سو تین میں یہاں ایک تحصیل بنائی، جسے چند سال نصرت تحصیل کہا جاتا رہا۔", "अंग्रेज़ों ने उन्नीस सौ तीन में यहाँ एक तहसील बनाई, जिसे चंद साल नुसरत तहसील कहा जाता रहा।", "old colonial revenue office with clerks seen from far, sepia look", 1, {"stamp": "1903"}),
  ("کہا جاتا ہے کہ بعد میں اس کا نام ایک مقامی بزرگ سید نواب شاہ کے نام پر نوابشاہ پڑا۔", "कहा जाता है कि बाद में इसका नाम एक मक़ामी बुज़ुर्ग सय्यद नवाब शाह के नाम पर नवाबशाह पड़ा।", "old shrine with a small dome among trees, soft light", 0, {"label": "نوابشاہ"}),
  ("یکم نومبر انیس سو بارہ کو انگریز حکومت نے یہاں ایک نیا ضلع بنایا۔", "पहली नवंबर उन्नीस सौ बारह को अंग्रेज़ हुकूमत ने यहाँ एक नया ज़िला बनाया।", "colonial officials seen from far at a new district office, sepia look", 1, {"stamp": "1912", "hit": True}),
  ("اسی وقت پاس کے قصبے سکرنڈ کو بھی اس نئے ضلع میں شامل کیا گیا، جو اٹھارہ سو اٹھاون سے تحصیل تھا۔", "उसी वक़्त पास के क़स्बे सकरंड को भी इस नए ज़िले में शामिल किया गया, जो अठारह सौ अट्ठावन से तहसील था।", "MAP", 0, {"label": "سکرنڈ"}),
  ("دو ہزار آٹھ میں سابق وزیر اعظم بینظیر بھٹو کی یاد میں ضلع کا نام شہید بینظیر آباد رکھ دیا گیا۔", "दो हज़ार आठ में साबिक़ वज़ीर ए आज़म बेनज़ीर भुट्टो की याद में ज़िले का नाम शहीद बेनज़ीराबाद रख दिया गया।", "official name board of a district at sunset, close up", 0, {"stamp": "2008"}),
  ("کچھ مقامی نمائندوں کا خیال تھا کہ پرانا نام تاریخی ہے اور اسے رہنا چاہیے۔ اسی لیے آج بھی دونوں نام ساتھ ساتھ چلتے ہیں۔", "कुछ मक़ामी नुमाइंदों का ख़्याल था कि पुराना नाम तारीख़ी है और इसे रहना चाहिए। इसी लिए आज भी दोनों नाम साथ साथ चलते हैं।", "two road signs with different names on one pole, afternoon", 0, {}),
 ]),
 ("گرمی کا شہر", "sad", [
  ("نوابشاہ پاکستان کے سب سے گرم شہروں میں سے ایک ہے۔", "नवाबशाह पाकिस्तान के सबसे गर्म शहरों में से एक है।", "sun blazing over dry fields with cracked earth, heat haze", 0, {}),
  ("دو ہزار اٹھارہ کے اپریل میں یہاں درجہ حرارت پچاس اعشاریہ دو تک پہنچا۔ عالمی موسمیاتی ادارے کے مطابق یہ پاکستان میں اپریل کا ریکارڈ تھا۔", "दो हज़ार अट्ठारह के अप्रैल में यहाँ दर्जा ए हरारत पचास दशमलव दो तक पहुँचा। आलमी मौसमियाती इदारे के मुताबिक़ यह पाकिस्तान में अप्रैल का रिकॉर्ड था।", "MAP", 0, {"stamp": "50.2°C"}),
  ("اس دن درجنوں لوگ گرمی سے بیمار ہوئے، اور شہر کا کاروبار رک گیا۔", "उस दिन दर्जनों लोग गर्मी से बीमार हुए, और शहर का कारोबार रुक गया।", "closed shops with shutters down on a hot afternoon, empty street", 0, {"hit": True}),
  ("ایک ماہر موسمیات نے کہا کہ میکسیکو کا ایک پرانا زیادہ درجہ حرارت قابل بھروسہ نہیں، اس لیے نوابشاہ کا ریکارڈ دنیا میں اپریل کا سب سے اونچا قابل بھروسہ درجہ حرارت ہو سکتا ہے۔", "एक माहिर ए मौसमियात ने कहा कि मैक्सिको का एक पुराना ज़्यादा दर्जा ए हरारत क़ाबिल ए भरोसा नहीं, इसलिए नवाबशाह का रिकॉर्ड दुनिया में अप्रैल का सबसे ऊँचा क़ाबिल ए भरोसा दर्जा ए हरारत हो सकता है।", "weather station instruments in a white box in a field, bright sun", 0, {}),
  ("گرمیوں میں لوگ دوپہر کو گھروں میں رہتے ہیں، اور شام کو باہر نکلتے ہیں۔", "गर्मियों में लोग दोपहर को घरों में रहते हैं, और शाम को बाहर निकलते हैं।", "people seen from far gathering at a street tea stall at dusk, warm light", 1, {}),
  ("سردیوں میں یہاں کا موسم بہت خوشگوار ہو جاتا ہے، اور دن میں دھوپ اچھی لگتی ہے۔", "सर्दियों में यहाँ का मौसम बहुत ख़ुशगवार हो जाता है, और दिन में धूप अच्छी लगती है।", "people seen from far sitting in winter sun on charpais, soft light", 1, {}),
  ("سڑکوں پر ٹھنڈے پانی کی سبیلیں لگتی ہیں، اور لسی اور شربت کی دکانوں پر رش ہوتا ہے۔", "सड़कों पर ठंडे पानी की सबीलें लगती हैं, और लस्सी और शरबत की दुकानों पर रश होता है।", "clay water pots and glasses at a roadside stall, close up", 0, {}),
 ]),
 ("دلیل ڈیرو کا قلعہ", "mystery", [
  ("سکرنڈ اور نوابشاہ کی سڑک کے پاس ایک پرانا قلعہ ہے، دلیل ڈیرو۔", "सकरंड और नवाबशाह की सड़क के पास एक पुराना क़िला है, दलील डेरो।", "old mud brick fort walls in a flat landscape, golden hour", 0, {"label": "دلیل ڈیرو"}),
  ("اس کی دیواریں کچی اینٹوں اور گارے سے بنی ہیں، جن کے اوپر پکی اینٹیں لگائی گئی ہیں۔", "इसकी दीवारें कच्ची ईंटों और गारे से बनी हैं, जिनके ऊपर पक्की ईंटें लगाई गई हैं।", "close up of a wall with mud bricks covered by fired bricks, side light", 0, {"hit": True}),
  ("یہ قلعہ کب اور کس نے بنایا، اس پر زیادہ تحقیق نہیں ہوئی، اور یہ آج بھی ایک چھپا ہوا راز ہے۔", "यह क़िला कब और किसने बनाया, इस पर ज़्यादा तहक़ीक़ नहीं हुई, और यह आज भी एक छुपा हुआ राज़ है।", "crumbling fort gate with sand drifting in, mysterious mood", 0, {}),
 ]),
 ("سبز زمین", "warm", [
  ("گرمی کے باوجود نوابشاہ کے اردگرد کی زمین بہت سرسبز ہے۔", "गर्मी के बावजूद नवाबशाह के इर्द गिर्द की ज़मीन बहुत सरसब्ज़ है।", "lush green fields with canals under a bright sky, aerial", 0, {}),
  ("دریائے سندھ سے نکلنے والی نہروں کا پانی یہاں کے کھیتوں تک پہنچتا ہے۔", "दरियाए सिंध से निकलने वाली नहरों का पानी यहाँ के खेतों तक पहुँचता है।", "canal with a small bridge and buffaloes cooling in water, afternoon", 0, {}),
  ("سندھ کے اس حصے کو دریا کی مٹی نے صدیوں میں بہت زرخیز بنا دیا ہے۔", "सिंध के इस हिस्से को दरिया की मिट्टी ने सदियों में बहुत ज़रख़ेज़ बना दिया है।", "close up of rich dark soil in a ploughed field, morning dew", 0, {}),
  ("یہاں گنا، کپاس، گندم اور کیلے کی فصلیں اگتی ہیں۔", "यहाँ गन्ना, कपास, गेहूँ और केले की फ़सलें उगती हैं।", "banana plantation with large green leaves, soft morning light", 0, {"hit": True}),
  ("یہاں کے آم بھی مشہور ہیں، اور گرمیوں میں باغوں سے آم کی پیٹیاں بھر کر شہروں کو جاتی ہیں۔", "यहाँ के आम भी मशहूर हैं, और गर्मियों में बाग़ों से आम की पेटियाँ भर कर शहरों को जाती हैं।", "mango orchard with crates of ripe mangoes, warm summer light", 0, {}),
  ("علاقے میں کئی شوگر ملیں بھی ہیں، اور کٹائی کے موسم میں گنے سے لدے ٹریکٹر سڑکوں پر نظر آتے ہیں۔", "इलाक़े में कई शुगर मिलें भी हैं, और कटाई के मौसम में गन्ने से लदे ट्रैक्टर सड़कों पर नज़र आते हैं।", "tractor trolleys overloaded with sugarcane on a rural road, dust", 0, {}),
  ("گاؤں میں صبح سویرے کسان کھیتوں کو نکلتے ہیں، تاکہ دوپہر کی سخت گرمی سے پہلے کام ختم ہو جائے۔", "गाँव में सुबह सवेरे किसान खेतों को निकलते हैं, ताकि दोपहर की सख़्त गर्मी से पहले काम ख़त्म हो जाए।", "farmers seen from far walking to fields at sunrise with tools", 1, {}),
 ]),
 ("علم کا مرکز", "upbeat", [
  ("نوابشاہ میں ایک بڑی انجینئرنگ یونیورسٹی ہے، جہاں سندھ بھر سے طلبہ پڑھنے آتے ہیں۔", "नवाबशाह में एक बड़ी इंजीनियरिंग यूनिवर्सिटी है, जहाँ सिंध भर से तलबा पढ़ने आते हैं।", "students seen from behind walking into a university building, morning", 1, {}),
  ("یہاں ایک میڈیکل یونیورسٹی بھی ہے، جو آس پاس کے دیہات کے لیے ڈاکٹر تیار کرتی ہے۔", "यहाँ एक मेडिकल यूनिवर्सिटी भी है, जो आस पास के देहात के लिए डॉक्टर तैयार करती है।", "hospital corridor with doctors seen from far, bright light", 1, {}),
  ("لڑکیوں کے لیے یہاں ایک کیڈٹ کالج بھی ہے۔", "लड़कियों के लिए यहाँ एक कैडेट कॉलेज भी है।", "school building with a flag and green lawn, morning", 0, {}),
  ("یوں یہ شہر صرف کھیتوں کا نہیں، تعلیم کا بھی مرکز بن گیا ہے۔", "यूँ यह शहर सिर्फ़ खेतों का नहीं, तालीम का भी मरकज़ बन गया है।", "library shelves with books and a reading table, warm light", 0, {}),
  ("یہاں سندھی سب سے زیادہ بولی جاتی ہے، مگر اردو اور دوسری زبانیں بولنے والے بھی رہتے ہیں۔", "यहाँ सिंधी सबसे ज़्यादा बोली जाती है, मगर उर्दू और दूसरी ज़बानें बोलने वाले भी रहते हैं।", "colorful sindhi ajrak cloth and caps in a shop, close up", 0, {}),
 ]),
 ("خدا حافظ نوابشاہ", "emotional", [
  ("ایک شہر جس نے دنیا کی سب سے سخت گرمی جھیلی، مگر جس کی زمین پھر بھی سبز ہے۔", "एक शहर जिसने दुनिया की सबसे सख़्त गर्मी झेली, मगर जिसकी ज़मीन फिर भी सब्ज़ है।", "green field under a blazing sun with a lone tree", 0, {}),
  ("جس کے دو نام ہیں، ایک پرانا قلعہ ہے، اور کھیتوں میں آم، کیلے اور گنا ہے۔", "जिसके दो नाम हैं, एक पुराना क़िला है, और खेतों में आम, केले और गन्ना है।", "banana leaves moving in evening breeze, warm light", 0, {}),
  ("یہ تھا نوابشاہ۔", "यह था नवाबशाह।", "city lights at dusk with a red sky, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road along a canal at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Nawabshah Tehsil (1903; Nasrat Tehsil)", "https://en.wikipedia.org/wiki/Nawabshah_Tehsil"),
 ("Wikipedia, Nawabshah (2023: 363,138; old name Nasrat)", "https://en.wikipedia.org/wiki/Nawabshah"),
 ("Wikipedia, Shaheed Benazirabad District (est. 1 Nov 1912; 2023: 1,845,102)", "https://en.wikipedia.org/wiki/Shaheed_Benazirabad_District"),
 ("Wikipedia, Shaheed Benazirabad Division", "https://en.wikipedia.org/wiki/Shaheed_Benazirabad_Division"),
 ("Wikipedia, Sakrand Taluka (tehsil since 1858)", "https://en.wikipedia.org/wiki/Sakrand_Taluka"),
 ("CityPopulation.de, Shaheed Benazir Abad", "https://www.citypopulation.de/en/pakistan/sindh/admin/815__shaheed_benazir_abad"),
 ("WMO, An exceptionally hot April in eastern and central Pakistan (50.2 °C)", "https://wmo.int/node/10589"),
 ("Dawn, Pakistan becomes hottest place on earth in April", "https://www.dawn.com/news/1405269"),
 ("Al Jazeera, Pakistan sets April world temperature record", "https://www.aljazeera.com/news/2018/5/3/pakistan-sets-april-world-temperature-record"),
 ("The Weather Channel, Pakistan possible global record high for April", "https://weather.com/news/news/2018-05-02-pakistan-possible-global-record-high-april"),
]

build({"title": "Nawabshah ki Sair: Garmi ka Record | نوابشاہ کی سیر: گرمی کا ریکارڈ",
       "title_ur": "نوابشاہ کی سیر: گرمی کا ریکارڈ", "thumb_ur": "نوابشاہ: ۵۰ ڈگری", "place": "Nawabshah, Pakistan"},
      ['26.24,68.41', 'نوابشاہ', 'PAK', 'حیدرآباد@25.39,68.37', 'سکھر@27.70,68.86', 'سکرنڈ@26.14,68.27'],
      chapters, sources, 'nawabshah.json')
