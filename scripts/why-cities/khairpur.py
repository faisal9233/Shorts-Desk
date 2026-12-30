from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کھجوروں کی ریاست", "mystery", [
  ("گرمیوں کے آخر میں کھجور کے لاکھوں درختوں پر سنہری گچھے لٹکتے ہیں۔", "गर्मियों के आख़िर में खजूर के लाखों दरख़्तों पर सुनहरे गुच्छे लटकते हैं।", "date palm grove with heavy golden date bunches, morning light", 0, S),
  ("پاکستان کی آدھی سے زیادہ کھجور اسی ایک ضلع میں اگتی ہے۔", "पाकिस्तान की आधी से ज़्यादा खजूर इसी एक ज़िले में उगती है।", "workers seen from far climbing date palms to harvest", 1, {"hit": True}),
  ("اور یہ ضلع کبھی ایک الگ ریاست تھا، جس کے اپنے نواب، اپنے محل اور اپنے قلعے تھے۔", "और यह ज़िला कभी एक अलग रियासत था, जिसके अपने नवाब, अपने महल और अपने क़िले थे।", "old fort on a rocky hill above palm trees, golden hour", 0, {}),
  ("آج ہم چلیں گے خیرپور کی سیر پر۔", "आज हम चलेंगे ख़ैरपुर की सैर पर।", "aerial view of a city surrounded by date palm groves, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("خیرپور سندھ میں ضلع خیرپور کا صدر مقام ہے، سکھر کے بالکل جنوب میں۔", "ख़ैरपुर सिंध में ज़िला ख़ैरपुर का सदर मक़ाम है, सक्खर के बिल्कुल दक्षिण में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ اکانوے ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख इक्यानवे हज़ार थी।", "busy city bazaar with shops, people seen from far", 1, {"stamp": "191,044", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً پچیس لاکھ ستانوے ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन पच्चीस लाख सत्तानवे हज़ार।", "villages and palm groves stretching far, aerial", 0, {"stamp": "2,597,535"}),
 ]),
 ("تالپوروں کا خیرپور", "epic", [
  ("سترہ سو تراسی میں تالپوروں نے کلہوڑا حکمرانوں کو ہٹا کر سندھ پر حکومت سنبھالی۔", "सत्रह सौ तिरासी में तालपुरों ने कल्होड़ा हुक्मरानों को हटा कर सिंध पर हुकूमत सँभाली।", "historic court scene with nobles, painting style", 0, {"stamp": "1783", "hit": True}),
  ("اسی سال میر سہراب خان تالپور نے خیرپور کو اپنا مرکز بنایا۔", "इसी साल मीर सोहराब ख़ान तालपुर ने ख़ैरपुर को अपना मरकज़ बनाया।", "nobleman seen from far on horseback with a banner, painting style", 0, {}),
  ("اٹھارہ سو تینتالیس میں انگریزوں نے باقی سندھ فتح کر لیا، مگر خیرپور ایک نوابی ریاست کے طور پر بچ گیا۔", "अठारह सौ तैंतालीस में अंग्रेज़ों ने बाक़ी सिंध फ़तह कर लिया, मगर ख़ैरपुर एक नवाबी रियासत के तौर पर बच गया।", "MAP", 0, {"stamp": "1843"}),
  ("پاکستان بننے کے بعد بھی یہ ریاست رہی، اور انیس سو پچپن میں مغربی پاکستان میں ضم ہوئی۔", "पाकिस्तान बनने के बाद भी यह रियासत रही, और उन्नीस सौ पचपन में मग़रिबी पाकिस्तान में ज़म हुई।", "MAP", 0, {"stamp": "1955"}),
  ("تالپوروں کا محل، فیض محل، آج بھی شہر میں کھڑا ہے۔", "तालपुरों का महल, फ़ैज़ महल, आज भी शहर में खड़ा है।", "elegant palace with yellow walls and arches, garden in front", 0, {"label": "فیض محل"}),
 ]),
 ("کوٹ ڈیجی", "mystery", [
  ("خیرپور سے کچھ دور ایک چٹانی پہاڑی پر کوٹ ڈیجی کا قلعہ ہے، جو تالپور دور میں بنا۔", "ख़ैरपुर से कुछ दूर एक चट्टानी पहाड़ी पर कोट डीजी का क़िला है, जो तालपुर दौर में बना।", "massive brick fort with round bastions on a rocky ridge", 0, {"label": "کوٹ ڈیجی قلعہ", "hit": True}),
  ("ایک ذریعے کے مطابق یہ سترہ سو پچاسی سے سترہ سو پچانوے کے بیچ بنایا گیا۔", "एक ज़रिये के मुताबिक़ यह सत्रह सौ पचासी से सत्रह सौ पचानवे के बीच बनाया गया।", "fort walls with zigzag battlements, afternoon", 0, {"stamp": "1785–1795"}),
  ("مگر اسی جگہ اس سے کہیں پرانا راز بھی چھپا ہے۔", "मगर इसी जगह इससे कहीं पुराना राज़ भी छुपा है।", "archaeological trench with ancient brick layers", 0, {}),
  ("کوٹ ڈیجی کی کھدائی میں ہڑپہ سے بھی پہلے کی ایک بستی ملی۔ یہ تہذیب تقریباً پانچ ہزار تین سو سے چار ہزار چھ سو سال پرانی بتائی جاتی ہے۔", "कोट डीजी की खुदाई में हड़प्पा से भी पहले की एक बस्ती मिली। यह तहज़ीब तक़रीबन पाँच हज़ार तीन सौ से चार हज़ार छह सौ साल पुरानी बताई जाती है।", "ancient pottery shards with painted patterns, close up", 0, {"label": "Kot Diji culture", "stamp": "~3300–2600 BCE"}),
 ]),
 ("سنہری فصل", "upbeat", [
  ("خیرپور کی سب سے مشہور کھجور اصیل ہے۔", "ख़ैरपुर की सबसे मशहूर खजूर असील है।", "fresh yellow aseel dates in a basket, close up", 0, {"label": "اصیل", "hit": True}),
  ("اس کا بڑا حصہ سکھا کر چھوہارا بنایا جاتا ہے، جو ملک کے اندر اور باہر جاتا ہے۔", "इसका बड़ा हिस्सा सुखा कर छुहारा बनाया जाता है, जो मुल्क के अंदर और बाहर जाता है।", "dates drying on mats in the sun", 0, {"label": "چھوہارا"}),
  ("مختلف رپورٹوں کے مطابق پاکستان کی ساٹھ سے پچاسی فیصد کھجور خیرپور میں پیدا ہوتی ہے۔", "मुख़्तलिफ़ रिपोर्टों के मुताबिक़ पाकिस्तान की साठ से पचासी फ़ीसद खजूर ख़ैरपुर में पैदा होती है।", "MAP", 0, {"stamp": "60–85%"}),
  ("کھجور کے موسم میں ہزاروں لوگوں کو یہاں روزگار ملتا ہے۔", "खजूर के मौसम में हज़ारों लोगों को यहाँ रोज़गार मिलता है।", "workers seen from far sorting dates into crates", 1, {}),
 ]),
 ("خدا حافظ خیرپور", "emotional", [
  ("ایک شہر جو کبھی ریاست تھا، جس کے پاس پانچ ہزار سال پرانی تاریخ ہے، اور جو پاکستان کو کھجور کھلاتا ہے۔", "एक शहर जो कभी रियासत था, जिसके पास पाँच हज़ार साल पुरानी तारीख़ है, और जो पाकिस्तान को खजूर खिलाता है।", "date palms at sunset with a fort silhouette", 0, {}),
  ("یہ تھا خیرپور۔", "यह था ख़ैरपुर।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through palm groves at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Khairpur (1783; 2023: 191,044)", "https://en.wikipedia.org/wiki/Khairpur"),
 ("Wikipedia, Khairpur (princely state) (1843; 1955)", "https://en.wikipedia.org/wiki/Khairpur_(princely_state)"),
 ("Wikipedia, Khairpur District (2023: 2,597,535)", "https://en.wikipedia.org/wiki/Khairpur_District"),
 ("Daily Times, History of Khairpur and the royal Talpurs of Sindh", "https://dailytimes.com.pk/230879/history-of-khairpur-and-the-royal-talpurs-of-sindh/"),
 ("Dawn, Kot Diji Fort: a symbol of the Talpur dynasty", "https://www.dawn.com/news/1177325"),
 ("Wikipedia, Kot Diji (c. 3300–2600 BCE)", "https://en.wikipedia.org/wiki/Kot_Diji"),
 ("Dawn, Khairpur's story of dates and the SEZ", "https://www.dawn.com/news/1603376"),
 ("Dawn, Dynamics of date farming in Khairpur (Aseel)", "https://www.dawn.com/news/1354359"),
 ("Express Tribune, Experts call for boosting date palm industry", "https://tribune.com.pk/story/2487102/entertainment"),
]

build({"title": "Khairpur ki Sair: Khajoor ki Riyasat | خیرپور کی سیر: کھجور کی ریاست",
       "title_ur": "خیرپور کی سیر: کھجور کی ریاست", "thumb_ur": "خیرپور: کھجور", "place": "Khairpur, Pakistan"},
      ['27.53,68.76', 'خیرپور', 'PAK', 'سکھر@27.71,68.86', 'کوٹ ڈیجی@27.34,68.71', 'نواب شاہ@26.24,68.41'],
      chapters, sources, 'khairpur.json')
