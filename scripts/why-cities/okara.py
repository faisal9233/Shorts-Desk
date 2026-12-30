from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ایک درخت کا نام", "mystery", [
  ("کبھی یہاں ایک تالاب کے کنارے ایک درخت کھڑا تھا، جس کے سائے میں مسافر آرام کرتے تھے۔", "कभी यहाँ एक तालाब के किनारे एक दरख़्त खड़ा था, जिसके साए में मुसाफ़िर आराम करते थे।", "lone large tree beside a small pond in a dry plain at sunset, painting style", 0, S),
  ("اس درخت کا نام تھا اوکان۔ اور کہا جاتا ہے کہ اسی درخت سے ایک شہر کا نام پڑا۔", "उस दरख़्त का नाम था ओकान। और कहा जाता है कि इसी दरख़्त से एक शहर का नाम पड़ा।", "close up of tree leaves and bark with sunlight through branches", 0, {"label": "اوکان", "hit": True}),
  ("ایک مقامی روایت کے مطابق یہ درخت ایک تالاب کے بند کے پاس تھا، اور قافلے یہاں رک کر پانی پیتے تھے۔", "एक मक़ामी रिवायत के मुताबिक़ यह दरख़्त एक तालाब के बंद के पास था, और क़ाफ़िले यहाँ रुक कर पानी पीते थे।", "caravan of camels resting near a pond under a big tree, painting style", 1, {}),
  ("آج اس شہر کے پاس برصغیر کا پہلا پن بجلی گھر ہے، اور ایک مشہور پھلوں کا فارم۔", "आज इस शहर के पास बर्रे सग़ीर का पहला पन बिजली घर है, और एक मशहूर फलों का फ़ार्म।", "small old power house building beside a canal with water rushing, afternoon", 0, {}),
  ("آج ہم چلیں گے اوکاڑہ کی سیر پر۔", "आज हम चलेंगे ओकाड़ा की सैर पर।", "aerial view of a punjabi city with green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("اوکاڑہ پنجاب میں، لاہور اور ساہیوال کے بیچ ہے۔", "ओकाड़ा पंजाब में, लाहौर और साहीवाल के बीच है।", "MAP", 0, {}),
  ("لاہور سے کراچی جانے والی ریلوے لائن اور لاہور ملتان قومی شاہراہ، دونوں یہاں سے گزرتی ہیں۔", "लाहौर से कराची जाने वाली रेलवे लाइन और लाहौर मुल्तान क़ौमी शाहराह, दोनों यहाँ से गुज़रती हैं।", "highway and railway running side by side through green fields, aerial", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں شہر کی آبادی تقریباً چار لاکھ باسٹھ ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में शहर की आबादी तक़रीबन चार लाख बासठ हज़ार थी।", "busy city road with rickshaws and shops, people seen from far, afternoon", 1, {"stamp": "461,934"}),
  ("اور دو ہزار تئیس میں پورے ضلع کی آبادی تقریباً پینتیس لاکھ پندرہ ہزار گنی گئی۔", "और दो हज़ार तेईस में पूरे ज़िले की आबादी तक़रीबन पैंतीस लाख पंद्रह हज़ार गिनी गई।", "green fields and villages with a canal, aerial, morning", 0, {"stamp": "3,515,490"}),
  ("ضلع کی تین تحصیلیں ہیں۔ اوکاڑہ، دیپالپور اور رینالہ خورد۔", "ज़िले की तीन तहसीलें हैं। ओकाड़ा, दीपालपुर और रेनाला ख़ुर्द।", "MAP", 0, {"label": "دیپالپور · رینالہ خورد"}),
  ("انیس سو اٹھارہ میں اوکاڑہ تحصیل کا صدر مقام بنا، اور انیس سو بیاسی میں الگ ضلع۔", "उन्नीस सौ अट्ठारह में ओकाड़ा तहसील का सदर मक़ाम बना, और उन्नीस सौ बयासी में अलग ज़िला।", "old district office building with trees, daylight", 0, {"stamp": "1918 · 1982"}),
 ]),
 ("پرانی زمین", "epic", [
  ("یہ علاقہ ہزاروں سال پہلے سندھ کی وادی کی تہذیب کا حصہ تھا۔", "यह इलाक़ा हज़ारों साल पहले सिंध की वादी की तहज़ीब का हिस्सा था।", "ancient brick ruins in a field with a modern village far away, morning", 0, {}),
  ("ہڑپہ، جس کی سیر ہم ساہیوال کی قسط میں کر چکے ہیں، یہاں سے زیادہ دور نہیں۔", "हड़प्पा, जिसकी सैर हम साहीवाल की क़िस्त में कर चुके हैं, यहाँ से ज़्यादा दूर नहीं।", "MAP", 0, {}),
  ("ضلع کا قصبہ دیپالپور بہت پرانا ہے، اور اس کے گرد کبھی مضبوط فصیل ہوتی تھی۔", "ज़िले का क़स्बा दीपालपुर बहुत पुराना है, और इसके गिर्द कभी मज़बूत फ़सील होती थी।", "old town gate with thick brick walls, afternoon light", 0, {"hit": True}),
  ("انگریز دور میں یہاں نہریں بنیں، اور بنجر زمین سبز کھیتوں میں بدل گئی۔", "अंग्रेज़ दौर में यहाँ नहरें बनीं, और बंजर ज़मीन सब्ज़ खेतों में बदल गई।", "canal cutting through dry land with green fields on one side, aerial", 0, {}),
  ("اسی دور میں یہاں ریلوے لائن بھی آئی، اور اوکاڑہ ایک بڑی منڈی بن گیا۔", "उसी दौर में यहाँ रेलवे लाइन भी आई, और ओकाड़ा एक बड़ी मंडी बन गया।", "old grain market with sacks and traders seen from far, sepia look", 1, {}),
 ]),
 ("پہلا پن بجلی گھر", "upbeat", [
  ("اوکاڑہ کے پاس رینالہ خورد میں ایک چھوٹا مگر تاریخی بجلی گھر ہے۔", "ओकाड़ा के पास रेनाला ख़ुर्द में एक छोटा मगर तारीख़ी बिजली घर है।", "small brick power house on a canal with water flowing through gates", 0, {"label": "رینالہ خورد"}),
  ("اسے سر گنگا رام نے بنوایا، جو لاہور کی کئی مشہور عمارتوں کے انجینئر تھے۔", "इसे सर गंगा राम ने बनवाया, जो लाहौर की कई मशहूर इमारतों के इंजीनियर थे।", "old engineer's drawings and instruments on a wooden table, sepia", 0, {}),
  ("سر گنگا رام نے لاہور میں جنرل پوسٹ آفس، لاہور میوزیم اور ایچی سن کالج جیسی عمارتوں پر کام کیا تھا۔", "सर गंगा राम ने लाहौर में जनरल पोस्ट ऑफ़िस, लाहौर म्यूज़ियम और एचिसन कॉलेज जैसी इमारतों पर काम किया था।", "grand colonial red brick building with domes in lahore, afternoon", 0, {}),
  ("وہ ایک بڑے زمیندار بھی تھے، اور انہوں نے بنجر زمینوں کو نہری پانی سے آباد کرنے کے تجربے کیے۔", "वह एक बड़े ज़मींदार भी थे, और उन्होंने बंजर ज़मीनों को नहरी पानी से आबाद करने के तजुर्बे किए।", "dry land being irrigated for the first time with water flowing in, painting style", 0, {}),
  ("بائیس مارچ انیس سو پچیس کو یہ چلنا شروع ہوا۔ اسے برصغیر کا پہلا پن بجلی گھر کہا جاتا ہے۔", "बाईस मार्च उन्नीस सौ पच्चीस को यह चलना शुरू हुआ। इसे बर्रे सग़ीर का पहला पन बिजली घर कहा जाता है।", "old turbine machinery inside a small power station, warm light", 0, {"stamp": "1925", "hit": True}),
  ("یہ لوئر باری دوآب نہر کے بہتے پانی سے تقریباً ایک اعشاریہ ایک میگاواٹ بجلی بناتا ہے۔", "यह लोअर बारी दोआब नहर के बहते पानी से तक़रीबन एक दशमलव एक मेगावाट बिजली बनाता है।", "canal water rushing through a sluice gate, close up", 0, {"stamp": "1.1 MW"}),
  ("یہ بجلی آس پاس کی زمینوں میں پانی کے پمپ چلانے کے لیے استعمال ہوتی تھی، تاکہ اونچی زمینوں تک بھی پانی پہنچ سکے۔", "यह बिजली आस पास की ज़मीनों में पानी के पंप चलाने के लिए इस्तेमाल होती थी, ताकि ऊँची ज़मीनों तक भी पानी पहुँच सके।", "old water pump lifting water into a field channel, close up", 0, {}),
  ("سو سال بعد بھی یہ بجلی گھر واپڈا کے پاس ہے، اور اسے گنگا رام پاور ہاؤس بھی کہتے ہیں۔", "सौ साल बाद भी यह बिजली घर वापडा के पास है, और इसे गंगा राम पावर हाउस भी कहते हैं।", "old power house exterior with a plaque, afternoon", 0, {}),
 ]),
 ("مچلز کا فارم", "warm", [
  ("رینالہ خورد کے پاس ہی ایک پھلوں کا فارم ہے، جو آج ایک مشہور کمپنی بن چکا ہے۔", "रेनाला ख़ुर्द के पास ही एक फलों का फ़ार्म है, जो आज एक मशहूर कंपनी बन चुका है।", "large fruit orchard with rows of citrus trees, morning light", 0, {}),
  ("انیس سو تینتیس میں ایک انگریز، فرانسس مچل، نے یہاں تقریباً سات سو بیس ایکڑ زمین پر پھلوں کا فارم شروع کیا۔", "उन्नीस सौ तैंतीस में एक अंग्रेज़, फ़्रांसिस मिचल, ने यहाँ तक़रीबन सात सौ बीस एकड़ ज़मीन पर फलों का फ़ार्म शुरू किया।", "MAP", 0, {"stamp": "1933 · 720 acres"}),
  ("شروع میں اس کمپنی کا نام انڈین مِلڈیورا فروٹ فارمز تھا، اور یہ لاہور میں رجسٹر ہوئی۔", "शुरू में इस कंपनी का नाम इंडियन मिल्ड्यूरा फ़्रूट फ़ार्म्ज़ था, और यह लाहौर में रजिस्टर हुई।", "old company register book with handwritten entries, sepia close up", 0, {}),
  ("یہ زمین پنجاب حکومت سے پٹے پر لی گئی تھی۔", "यह ज़मीन पंजाब हुकूमत से पट्टे पर ली गई थी।", "old lease document with stamps on a desk, close up", 0, {}),
  ("آج یہاں جام، سکواش، اچار اور ساس بنتے ہیں، اور یہ پاکستان کے بہت سے گھروں میں پہنچتے ہیں۔", "आज यहाँ जैम, स्क्वैश, अचार और सॉस बनते हैं, और यह पाकिस्तान के बहुत से घरों में पहुँचते हैं।", "jars of jam and bottles of squash on a kitchen shelf, warm light", 0, {"hit": True}),
  ("یوں ایک چھوٹے سے قصبے کا نام ناشتے کی میز تک پہنچ گیا۔", "यूँ एक छोटे से क़स्बे का नाम नाश्ते की मेज़ तक पहुँच गया।", "breakfast table with bread, butter and jam, morning sunlight", 0, {}),
 ]),
 ("فوجی فارم", "sad", [
  ("اوکاڑہ میں فوجی فارم بھی ہیں، جو انیس سو تیرہ کے آس پاس بنے۔", "ओकाड़ा में फ़ौजी फ़ार्म भी हैं, जो उन्नीस सौ तेरह के आस पास बने।", "large dairy farm with sheds and cattle, aerial, morning", 0, {"stamp": "~1913"}),
  ("یہاں کی ڈیری اور پنیر مشہور رہے ہیں۔", "यहाँ की डेयरी और पनीर मशहूर रहे हैं।", "blocks of cheese on a wooden board, close up", 0, {}),
  ("اوکاڑہ میں ایک بڑی فوجی چھاؤنی بھی ہے۔", "ओकाड़ा में एक बड़ी फ़ौजी छावनी भी है।", "tree lined cantonment road with neat buildings, morning", 0, {}),
  ("ان زمینوں پر کام کرنے والے کسان کئی نسلوں سے بٹائی پر کھیتی کرتے آئے ہیں، یعنی فصل کا ایک حصہ کرائے کے طور پر دیتے ہیں۔", "इन ज़मीनों पर काम करने वाले किसान कई नस्लों से बटाई पर खेती करते आए हैं, यानी फ़सल का एक हिस्सा किराए के तौर पर देते हैं।", "farmers seen from far harvesting wheat by hand, golden light", 1, {}),
  ("دو ہزار کی دہائی میں زمین کے انتظام پر کسانوں اور انتظامیہ کے بیچ تنازع ہوا، جس پر دنیا بھر میں رپورٹیں چھپیں۔", "दो हज़ार की दहाई में ज़मीन के इंतिज़ाम पर किसानों और इंतिज़ामिया के बीच तनाज़ा हुआ, जिस पर दुनिया भर में रिपोर्टें छपीं।", "empty field with a lone farmer's hut under cloudy sky", 0, {}),
 ]),
 ("آلو کی زمین", "festive", [
  ("آج اوکاڑہ کو آلو کی زمین بھی کہا جاتا ہے۔", "आज ओकाड़ा को आलू की ज़मीन भी कहा जाता है।", "freshly dug potatoes in a field with sacks, morning light", 0, {"label": "آلو", "hit": True}),
  ("یہاں کے کسان ایک سال میں تین فصلیں لیتے ہیں۔ آلو، چاول اور مکئی۔", "यहाँ के किसान एक साल में तीन फ़सलें लेते हैं। आलू, चावल और मक्का।", "three crops side by side, potato plants, rice paddies and maize, aerial", 0, {"stamp": "3 فصلیں"}),
  ("آلو کی بوائی سردیوں میں ہوتی ہے، اور کھیتوں میں مٹی کی لمبی لمبی قطاریں بنائی جاتی ہیں۔", "आलू की बुआई सर्दियों में होती है, और खेतों में मिट्टी की लंबी लंबी क़तारें बनाई जाती हैं।", "long ridged rows of soil in a potato field, winter morning fog", 0, {}),
  ("کولڈ سٹوریج میں آلو مہینوں تک رکھے جاتے ہیں، تاکہ سال بھر بازار میں ملتے رہیں۔", "कोल्ड स्टोरेज में आलू महीनों तक रखे जाते हैं, ताकि साल भर बाज़ार में मिलते रहें।", "large cold storage warehouse with stacked potato sacks", 0, {}),
  ("کٹائی کے موسم میں ٹرک آلو کی بوریاں بھر کر ملک بھر کی منڈیوں میں لے جاتے ہیں۔", "कटाई के मौसम में ट्रक आलू की बोरियाँ भर कर मुल्क भर की मंडियों में ले जाते हैं।", "trucks loaded with potato sacks leaving a farm, dust, afternoon", 0, {}),
 ]),
 ("خدا حافظ اوکاڑہ", "emotional", [
  ("ایک شہر جس کا نام ایک درخت سے پڑا، جہاں سو سال پرانا بجلی گھر آج بھی چل رہا ہے۔", "एक शहर जिसका नाम एक दरख़्त से पड़ा, जहाँ सौ साल पुराना बिजली घर आज भी चल रहा है।", "tree silhouette at sunset by a canal", 0, {}),
  ("جہاں سے جام کی بوتلیں اور آلو کی بوریاں ملک بھر میں جاتی ہیں۔", "जहाँ से जैम की बोतलें और आलू की बोरियाँ मुल्क भर में जाती हैं।", "jam jar and a potato sack side by side on a wooden table, warm light", 0, {}),
  ("یہ تھا اوکاڑہ۔", "यह था ओकाड़ा।", "canal water glowing at dusk with a small power house, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through potato fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Ganga Ram", "https://en.wikipedia.org/wiki/Ganga_Ram"),
 ("Wikipedia, Okara, Pakistan (2017: 461,934; Okaan tree)", "https://en.wikipedia.org/wiki/Okara,_Pakistan"),
 ("Wikipedia, Okara District (2023: 3,515,490; tehsils)", "https://en.wikipedia.org/wiki/Okara_District"),
 ("Municipal Committee Okara, History (1918; 1982)", "https://mcokara.lgpunjab.org.pk/about-us/history/"),
 ("Wikipedia, Renala Khurd Hydropower Plant (1925; 1.1 MW)", "https://en.wikipedia.org/wiki/Renala_Khurd_Hydropower_Plant"),
 ("Wikipedia, Mitchell's (1933; 720 acres)", "https://en.wikipedia.org/wiki/Mitchell%27s"),
 ("GlobalSecurity, Okara Cantonment (military farms)", "https://www.globalsecurity.org/military/world/pakistan/cantt-okara.htm"),
 ("Dawn, The tuber territory of Okara", "https://www.dawn.com/news/1618941/the-tuber-territory-of-okara"),
 ("Wikipedia, Harappa", "https://en.wikipedia.org/wiki/Harappa"),
]

build({"title": "Okara ki Sair: Pehla Bijli Ghar aur Aalu ki Zameen | اوکاڑہ کی سیر: پہلا بجلی گھر اور آلو کی زمین",
       "title_ur": "اوکاڑہ کی سیر: پہلا بجلی گھر اور آلو کی زمین", "thumb_ur": "اوکاڑہ: ایک درخت کا نام", "place": "Okara, Pakistan"},
      ['30.81,73.45', 'اوکاڑہ', 'PAK', 'لاہور@31.55,74.34', 'ساہیوال@30.67,73.11', 'رینالہ خورد@30.88,73.60'],
      chapters, sources, 'okara.json')
