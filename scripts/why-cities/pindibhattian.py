from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لوک گیتوں کا ہیرو", "mystery", [
  ("پنجاب کے گاؤں میں صدیوں سے ایک گیت گایا جاتا ہے، ایک بہادر باغی کے بارے میں۔", "पंजाब के गाँव में सदियों से एक गीत गाया जाता है, एक बहादुर बाग़ी के बारे में।", "folk singers seen from far around a bonfire at night in a village", 1, S),
  ("اس کا نام تھا دُلّا بھٹی۔", "उसका नाम था दुल्ला भट्टी।", "silhouette of a horse rider at dusk on a ridge, painting style", 0, {"label": "دُلّا بھٹی", "hit": True}),
  ("اور ایک روایت کہتی ہے کہ وہ اسی شہر میں پیدا ہوا تھا۔", "और एक रिवायत कहती है कि वह इसी शहर में पैदा हुआ था।", "old village with mud houses and a well, painting style", 0, {}),
  ("آج ہم چلیں گے پنڈی بھٹیاں کی سیر پر۔", "आज हम चलेंगे पिंडी भट्टियाँ की सैर पर।", "aerial view of a small town at a highway junction among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("پنڈی بھٹیاں پنجاب کے ضلع حافظ آباد کی ایک تحصیل اور شہر ہے۔", "पिंडी भट्टियाँ पंजाब के ज़िले हाफ़िज़ाबाद की एक तहसील और शहर है।", "MAP", 0, {}),
  ("نام کا مطلب ہے بھٹیوں کا گاؤں۔ پنڈی یعنی گاؤں، اور بھٹی ایک مشہور پنجابی قبیلہ۔", "नाम का मतलब है भट्टियों का गाँव। पिंडी यानी गाँव, और भट्टी एक मशहूर पंजाबी क़बीला।", "village signboard by a dusty road, close up", 0, {"label": "پنڈی + بھٹی"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ساڑھے چھیاسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन साढ़े छियासठ हज़ार थी।", "town bazaar with shops and motorbikes, people seen from far", 1, {"stamp": "66,511"}),
  ("اور پوری تحصیل کی آبادی تقریباً پانچ لاکھ انسٹھ ہزار۔", "और पूरी तहसील की आबादी तक़रीबन पाँच लाख उनसठ हज़ार।", "villages among rice fields, aerial", 0, {"stamp": "558,753", "hit": True}),
  ("یہاں پنجابی بولی جاتی ہے، اور زیادہ تر لوگ کھیتی باڑی سے روزی کماتے ہیں۔", "यहाँ पंजाबी बोली जाती है, और ज़्यादा तर लोग खेती बाड़ी से रोज़ी कमाते हैं।", "farmer seen from behind in a paddy field, morning", 1, {}),
 ]),
 ("دُلّا بھٹی کی کہانی", "epic", [
  ("لوک گیتوں کے مطابق دُلّا بھٹی سولہویں صدی میں مغل بادشاہ اکبر کے دور میں رہتا تھا۔", "लोक गीतों के मुताबिक़ दुल्ला भट्टी सोलहवीं सदी में मुग़ल बादशाह अकबर के दौर में रहता था।", "mughal era village scene with horsemen, painting style", 1, {}),
  ("کہا جاتا ہے کہ اس نے مغل حکومت کے خلاف بغاوت کی، اور امیروں سے لے کر غریبوں میں بانٹا۔", "कहा जाता है कि उसने मुग़ल हुकूमत के ख़िलाफ़ बग़ावत की, और अमीरों से ले कर ग़रीबों में बाँटा।", "rider seen from far handing a sack to villagers, painting style", 1, {"hit": True}),
  ("کہا جاتا ہے کہ وہ ایک زمیندار تھا جس نے اکبر کی حکومت کو ماننے اور اسے لگان دینے سے انکار کر دیا۔", "कहा जाता है कि वह एक ज़मींदार था जिसने अकबर की हुकूमत को मानने और इसे लगान देने से इनकार कर दिया।", "angry tax collectors seen from far turned away at a village gate, painting style", 1, {}),
  ("ایک کہانی یہ بھی ہے کہ اس نے غریب لڑکیوں کی شادیاں کرائیں۔", "एक कहानी यह भी है कि उसने ग़रीब लड़कियों की शादियाँ कराईं।", "village wedding procession with drums, people seen from far, painting style", 1, {}),
  ("ایک ذریعے کے مطابق اسے پندرہ سو ننانوے میں لاہور میں پھانسی دی گئی۔", "एक ज़रिये के मुताबिक़ इसे पंद्रह सौ निन्नानवे में लाहौर में फाँसी दी गई।", "old lahore city walls at dusk, sombre, painting style", 0, {"stamp": "1599"}),
  ("آج بھی پنجاب میں لوہڑی کے تہوار پر گائے جانے والے گیتوں میں اس کا نام آتا ہے۔", "आज भी पंजाब में लोहड़ी के त्योहार पर गाए जाने वाले गीतों में इसका नाम आता है।", "bonfire with people seen from far singing on a winter night", 1, {}),
  ("مغل دور کی بڑی سرکاری تاریخوں میں اس کا ذکر نہیں ملتا۔ البتہ سترہویں صدی کی ایک فارسی کتاب میں ایک باغی دُلّا بھٹی کا ذکر آتا ہے۔", "मुग़ल दौर की बड़ी सरकारी तारीख़ों में इसका ज़िक्र नहीं मिलता। अलबत्ता सत्रहवीं सदी की एक फ़ारसी किताब में एक बाग़ी दुल्ला भट्टी का ज़िक्र आता है।", "old history book pages turning, close up", 0, {}),
  ("اسی لیے اس کی پیدائش پنڈی بھٹیاں میں ہونے کی بات بھی ایک روایت ہی ہے۔", "इसी लिए इसकी पैदाइश पिंडी भट्टियाँ में होने की बात भी एक रिवायत ही है।", "village path at dusk with a lone tree", 0, {}),
 ]),
 ("سڑکوں کا سنگم", "upbeat", [
  ("آج پنڈی بھٹیاں کی ایک بڑی پہچان اس کا سڑکوں کا جنکشن ہے۔", "आज पिंडी भट्टियाँ की एक बड़ी पहचान इसका सड़कों का जंक्शन है।", "highway interchange with ramps and traffic, aerial", 0, {"hit": True}),
  ("یہاں سے موٹروے ایم تھری فیصل آباد کی طرف جاتی ہے۔", "यहाँ से मोटरवे एम थ्री फ़ैसलाबाद की तरफ़ जाती है।", "MAP", 0, {"label": "M3"}),
  ("اور ایک سڑک وزیرآباد کی طرف جاتی ہے، جسے ایکسپریس وے بنایا جا رہا ہے۔", "और एक सड़क वज़ीराबाद की तरफ़ जाती है, जिसे एक्सप्रेस वे बनाया जा रहा है।", "road widening construction with machinery, daylight", 0, {}),
  ("اسی وجہ سے یہاں ہوٹل، پٹرول پمپ اور بسوں کے اڈے بہت ہیں۔", "इसी वजह से यहाँ होटल, पेट्रोल पंप और बसों के अड्डे बहुत हैं।", "highway rest area with restaurants and parked buses, evening lights", 0, {}),
 ]),
 ("چاول کی زمین", "warm", [
  ("حافظ آباد کا علاقہ چاول کی کاشت کے لیے جانا جاتا ہے۔", "हाफ़िज़ाबाद का इलाक़ा चावल की काश्त के लिए जाना जाता है।", "green paddy fields with water reflections, golden light", 0, {}),
  ("حافظ آباد کو چاولوں کا شہر بھی کہا جاتا ہے، اور یہاں باسمتی کی کئی قسمیں اگائی جاتی ہیں۔", "हाफ़िज़ाबाद को चावलों का शहर भी कहा जाता है, और यहाँ बासमती की कई क़िस्में उगाई जाती हैं।", "long grain basmati rice in a bowl, close up", 0, {"label": "باسمتی", "hit": True}),
  ("ایک رپورٹ کے مطابق ضلع میں چاول کا رقبہ انیس سو ترانوے میں دو لاکھ گیارہ ہزار ایکڑ سے بڑھ کر دو ہزار بیس میں تین لاکھ چھیالیس ہزار ایکڑ ہو گیا۔", "एक रिपोर्ट के मुताबिक़ ज़िले में चावल का रक़बा उन्नीस सौ तिरानवे में दो लाख ग्यारह हज़ार एकड़ से बढ़ कर दो हज़ार बीस में तीन लाख छियालीस हज़ार एकड़ हो गया।", "MAP", 0, {"stamp": "211k → 346k acres"}),
  ("گرمیوں میں کھیتوں میں پانی کھڑا ہوتا ہے اور دھان کی پنیری لگائی جاتی ہے۔", "गर्मियों में खेतों में पानी खड़ा होता है और धान की पनीरी लगाई जाती है।", "farmers seen from far transplanting rice seedlings in water", 1, {}),
  ("خزاں میں فصل کٹتی ہے، اور چاول کی ملوں میں کام زور پکڑ لیتا ہے۔", "ख़िज़ाँ में फ़सल कटती है, और चावल की मिलों में काम ज़ोर पकड़ लेता है।", "rice mill with sacks of grain, warm light", 0, {}),
  ("مگر بیماریوں اور کم قیمتوں کی وجہ سے کسانوں کو کبھی کبھی بڑا نقصان بھی اٹھانا پڑتا ہے۔", "मगर बीमारियों और कम क़ीमतों की वजह से किसानों को कभी कभी बड़ा नुक़सान भी उठाना पड़ता है।", "worried farmer seen from behind looking at a damaged rice crop", 1, {}),
 ]),
 ("خدا حافظ پنڈی بھٹیاں", "emotional", [
  ("ایک شہر جہاں سڑکیں ملتی ہیں، اور جہاں لوک گیت ایک باغی کی یاد آج بھی زندہ رکھتے ہیں۔", "एक शहर जहाँ सड़कें मिलती हैं, और जहाँ लोक गीत एक बाग़ी की याद आज भी ज़िंदा रखते हैं।", "highway at sunset with rice fields on both sides", 0, {}),
  ("یہ تھا پنڈی بھٹیاں۔", "यह था पिंडी भट्टियाँ।", "town lights at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "motorway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Dawn, Remembering Dulla Bhatti, the landlord who stood up to Akbar", "https://www.dawn.com/news/1392730"),
 ("The News (TNS), Punjab's own Robin Hood", "https://thenews.com.pk/tns/detail/665068-punjabs-own-robin-hood"),
 ("Dawn, Hafizabad rice area (1993–2020)", "https://dawn.com/news/1651371"),
 ("District Government Hafizabad, Natural resources (rice)", "https://hafizabad.punjab.gov.pk/node/77"),
 ("Lok Sujag, Rice farmers in Hafizabad suffer losses", "https://loksujag.com/story/rice-crop-pest-hafiz-abad-eng"),
 ("Wikipedia, Pindi Bhattian (2023: 66,511; M3; Dulla Bhatti)", "https://en.wikipedia.org/wiki/Pindi_Bhattian"),
 ("CityPopulation.de, Pindi Bhattian Tehsil (2023: 558,753)", "https://citypopulation.de/en/pakistan/punjab/admin/hafizabad/71002__pindi_bhattian"),
 ("Wikipedia, Pindi Bhattian Tehsil", "https://en.wikipedia.org/wiki/Pindi_Bhattian_Tehsil"),
 ("Wikipedia, Hafizabad District", "https://en.wikipedia.org/wiki/Hafizabad_District"),
 ("Wikipedia, Dulla Bhatti", "https://en.wikipedia.org/wiki/Dulla_Bhatti"),
]

build({"title": "Pindi Bhattian ki Sair: Dulla Bhatti ki Kahani | پنڈی بھٹیاں کی سیر: دُلّا بھٹی کی کہانی",
       "title_ur": "پنڈی بھٹیاں کی سیر: دُلّا بھٹی کی کہانی", "thumb_ur": "پنڈی بھٹیاں", "place": "Pindi Bhattian, Pakistan"},
      ['31.90,73.27', 'پنڈی بھٹیاں', 'PAK', 'حافظ آباد@32.07,73.69', 'فیصل آباد@31.42,73.08', 'سرگودھا@32.08,72.67'],
      chapters, sources, 'pindibhattian.json')
