from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لکڑی کے کاریگر", "mystery", [
  ("ایک چھوٹی سی دکان میں ایک کاریگر لکڑی کے ٹکڑے کو آہستہ آہستہ تراش رہا ہے۔", "एक छोटी सी दुकान में एक कारीगर लकड़ी के टुकड़े को आहिस्ता आहिस्ता तराश रहा है।", "craftsman seen from behind carving wood in a small workshop, warm light", 1, S),
  ("یہ ہنر یہاں نسل در نسل چلا آ رہا ہے۔", "यह हुनर यहाँ नस्ल दर नस्ल चला आ रहा है।", "carved wooden objects on a shelf, close up", 0, {"hit": True}),
  ("آج ہم چلیں گے جام پور کی سیر پر۔", "आज हम चलेंगे जामपुर की सैर पर।", "aerial view of a town in flat land with mountains far away, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جام پور جنوبی پنجاب میں ضلع راجن پور کی ایک تحصیل اور شہر ہے۔", "जामपुर दक्षिणी पंजाब में ज़िला राजनपुर की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ پچپن ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख पचपन हज़ार थी।", "busy town bazaar with shops, people seen from far", 1, {"stamp": "155,243", "hit": True}),
  ("اور پوری تحصیل کی آبادی دس لاکھ سے زیادہ ہے، جن میں سے تقریباً ستر فیصد دیہات میں رہتے ہیں۔", "और पूरी तहसील की आबादी दस लाख से ज़्यादा है, जिनमें से तक़रीबन सत्तर फ़ीसद देहात में रहते हैं।", "villages among fields, aerial", 0, {"stamp": "1,012,039"}),
  ("پورے راجن پور ضلع کی آبادی تقریباً تئیس لاکھ اکیاسی ہزار ہے۔", "पूरे राजनपुर ज़िले की आबादी तक़रीबन तेईस लाख इक्यासी हज़ार है।", "MAP", 0, {"stamp": "2,381,049"}),
  ("یاد رہے، اسی ضلع کے داجل کی سیر ہم پہلے کر چکے ہیں۔ پہاڑوں کے دامن والا قصبہ۔", "याद रहे, इसी ज़िले के दाजल की सैर हम पहले कर चुके हैं। पहाड़ों के दामन वाला क़स्बा।", "small town at the foot of mountains", 0, {}),
 ]),
 ("پرانی کہانی", "epic", [
  ("جام پور دریائے سندھ اور مغربی پہاڑوں کے بیچ کے میدان میں ہے۔", "जामपुर दरियाए सिंध और मग़रिबी पहाड़ों के बीच के मैदान में है।", "MAP", 0, {"hit": True}),
  ("انیس سو سینتالیس کے بعد اس علاقے سے ہندو اور سکھ بھارت چلے گئے، اور بھارت سے آنے والے مسلمان یہاں آباد ہوئے۔", "उन्नीस सौ सैंतालीस के बाद इस इलाक़े से हिंदू और सिख भारत चले गए, और भारत से आने वाले मुसलमान यहाँ आबाद हुए।", "refugees seen from far arriving at a small station, sepia", 1, {"stamp": "1947"}),
  ("آج یہ شہر آس پاس کے سینکڑوں گاؤں کا بازار اور مرکز ہے۔", "आज यह शहर आस पास के सैंकड़ों गाँव का बाज़ार और मरकज़ है।", "market day with carts and villagers seen from far", 1, {}),
 ]),
 ("ہنر اور کھیت", "upbeat", [
  ("جام پور اپنے لکڑی کے کام کے لیے مشہور ہے۔ یہاں کے کاریگر لکڑی کی خوبصورت چیزیں بناتے ہیں۔", "जामपुर अपने लकड़ी के काम के लिए मशहूर है। यहाँ के कारीगर लकड़ी की ख़ूबसूरत चीज़ें बनाते हैं।", "colorful carved wooden items in a market stall", 0, {"label": "لکڑی کا کام", "hit": True}),
  ("ایک ذریعے کے مطابق یہاں لکڑی کے نقش دار قلم بھی بنائے جاتے ہیں۔", "एक ज़रिये के मुताबिक़ यहाँ लकड़ी के नक़्शदार क़लम भी बनाए जाते हैं।", "carved wooden pens lying on a table, close up", 0, {}),
  ("شہر کے آس پاس کی زرخیز زمین پر کھیتی باڑی ہوتی ہے، جو یہاں کے لوگوں کی روزی کا بڑا ذریعہ ہے۔", "शहर के आस पास की ज़रख़ेज़ ज़मीन पर खेती बाड़ी होती है, जो यहाँ के लोगों की रोज़ी का बड़ा ज़रिया है।", "farmers seen from far working in a wheat field", 1, {}),
 ]),
 ("خدا حافظ جام پور", "emotional", [
  ("ایک شہر جہاں کاریگروں کے ہاتھ لکڑی میں جان ڈال دیتے ہیں۔", "एक शहर जहाँ कारीगरों के हाथ लकड़ी में जान डाल देते हैं।", "carved wooden object glowing in sunset light", 0, {}),
  ("یہ تھا جام پور۔", "यह था जामपुर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jampur", "https://en.wikipedia.org/wiki/Jampur"),
 ("CityPopulation.de, Jampur (2023: 155,243)", "https://citypopulation.de/en/pakistan/punjab/rajanpur/7270305__jāmpur"),
 ("Wikipedia, Jampur Tehsil (2023: 1,012,039)", "https://en.wikipedia.org/wiki/Jampur_Tehsil"),
 ("Wikipedia, Rajanpur District (2023: 2,381,049; 1947)", "https://en.wikipedia.org/wiki/Rajanpur_District"),
 ("Graana, Jampur: a city's journey through time (woodwork)", "https://graana.com/blog/jampur-a-citys-journey-through-time"),
 ("MC Jampur", "https://mcjampur.lgpunjab.org.pk/"),
]

build({"title": "Jampur ki Sair: Lakri ke Karigar | جام پور کی سیر: لکڑی کے کاریگر",
       "title_ur": "جام پور کی سیر: لکڑی کے کاریگر", "thumb_ur": "جام پور", "place": "Jampur, Pakistan"},
      ['29.64,70.60', 'جام پور', 'PAK', 'راجن پور@29.10,70.33', 'ڈیرہ غازی خان@30.05,70.63', 'داجل@29.56,70.38'],
      chapters, sources, 'jampur.json')
