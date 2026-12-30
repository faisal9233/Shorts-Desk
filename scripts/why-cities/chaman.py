from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑ کے اندر سے", "mystery", [
  ("پہاڑوں کے بیچ ایک اندھیری سرنگ۔ اس میں سے ایک ریل گاڑی دھواں اڑاتی ہوئی نکلتی ہے۔", "पहाड़ों के बीच एक अँधेरी सुरंग। इसमें से एक रेल गाड़ी धुआँ उड़ाती हुई निकलती है।", "steam train emerging from a stone tunnel portal in barren mountains, painting style", 0, S),
  ("یہ سرنگ ایک سو تیس سال سے بھی زیادہ پرانی ہے، اور تقریباً چار کلومیٹر لمبی۔", "यह सुरंग एक सौ तीस साल से भी ज़्यादा पुरानी है, और तक़रीबन चार किलोमीटर लंबी।", "long dark railway tunnel with light at the end, slow push in", 0, {"hit": True}),
  ("اور اس سرنگ کے پار، ریل کی پٹری ایک ایسے شہر پر ختم ہوتی ہے جس کے آگے دوسرا ملک شروع ہو جاتا ہے۔", "और इस सुरंग के पार, रेल की पटरी एक ऐसे शहर पर ख़त्म होती है जिसके आगे दूसरा मुल्क शुरू हो जाता है।", "railway tracks ending at a small station near a border fence, afternoon", 0, {}),
  ("آج ہم چلیں گے چمن کی سیر پر۔", "आज हम चलेंगे चमन की सैर पर।", "aerial view of a border town in a wide valley with mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چمن بلوچستان کے شمال میں، افغانستان کی سرحد پر ہے۔", "चमन बलूचिस्तान के उत्तर में, अफ़ग़ानिस्तान की सरहद पर है।", "MAP", 0, {}),
  ("صوبائی دارالحکومت کوئٹہ یہاں سے شمال مغرب کی طرف ایک لمبا پہاڑی سفر ہے۔", "सूबाई दारुल हुकूमत क्वेटा यहाँ से उत्तर पच्छिम की तरफ़ एक लंबा पहाड़ी सफ़र है।", "MAP", 0, {}),
  ("سرحد کے اُس پار افغانستان کا قصبہ سپین بولدک ہے، اور آگے قندھار۔", "सरहद के उस पार अफ़ग़ानिस्तान का क़स्बा स्पिन बोल्दक है, और आगे क़ंधार।", "MAP", 0, {"label": "سپین بولدک"}),
  ("دو ہزار اکیس میں قلعہ عبداللہ ضلع کو تقسیم کر کے چمن کو الگ ضلع بنایا گیا۔", "दो हज़ार इक्कीस में क़िला अब्दुल्लाह ज़िले को तक़सीम कर के चमन को अलग ज़िला बनाया गया।", "MAP", 0, {"stamp": "2021"}),
  ("دو ہزار تئیس کی مردم شماری میں چمن شہر کی آبادی تقریباً ایک لاکھ تیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में चमन शहर की आबादी तक़रीबन एक लाख तीस हज़ार थी।", "busy border town bazaar with trucks and shops, people seen from far", 1, {"stamp": "~130,000"}),
  ("اور پورے ضلع کی آبادی تقریباً چار لاکھ چونتیس ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन चार लाख चौंतीस हज़ार।", "villages and orchards in a dry valley, aerial, morning", 0, {"stamp": "433,768"}),
  ("یہاں زیادہ تر پشتو بولی جاتی ہے۔", "यहाँ ज़्यादा तर पश्तो बोली जाती है।", "men seen from far in traditional clothes at a tea house, warm light", 1, {}),
  ("چمن کا مطلب ہے باغ یا سبزہ زار، اور سخت پہاڑوں کے بیچ یہ نام کچھ عجیب بھی لگتا ہے۔", "चमन का मतलब है बाग़ या सब्ज़ा ज़ार, और सख़्त पहाड़ों के बीच यह नाम कुछ अजीब भी लगता है।", "small green orchard patch in a brown mountain valley, aerial", 0, {"label": "چمن = باغ"}),
  ("سردیوں میں یہاں کڑاکے کی ٹھنڈ پڑتی ہے، اور آس پاس کے پہاڑوں پر کبھی کبھی برف بھی گرتی ہے۔", "सर्दियों में यहाँ कड़ाके की ठंड पड़ती है, और आस पास के पहाड़ों पर कभी कभी बर्फ़ भी गिरती है।", "light snow on dry mountains above a valley town, cold morning", 0, {}),
 ]),
 ("خوجک سرنگ", "epic", [
  ("انیسویں صدی کے آخر میں انگریز افغانستان کی سرحد تک ریل پہنچانا چاہتے تھے۔", "उन्नीसवीं सदी के आख़िर में अंग्रेज़ अफ़ग़ानिस्तान की सरहद तक रेल पहुँचाना चाहते थे।", "victorian engineers seen from far surveying mountains, sepia look", 1, {}),
  ("راستے میں توبہ اچکزئی کے پہاڑ تھے۔ فیصلہ ہوا کہ پہاڑ کے اندر سے سرنگ کھودی جائے۔", "रास्ते में तोबा अचकज़ई के पहाड़ थे। फ़ैसला हुआ कि पहाड़ के अंदर से सुरंग खोदी जाए।", "rugged dry mountain range with a narrow pass, wide shot", 0, {"label": "توبہ اچکزئی"}),
  ("یہ پہاڑ توبہ کاکڑ سلسلے کی ایک شاخ ہیں، اور ان کی چوٹی تقریباً انیس سو انچاس میٹر اونچی ہے۔", "यह पहाड़ तोबा काकड़ सिलसिले की एक शाख़ हैं, और इनकी चोटी तक़रीबन उन्नीस सौ उनचास मीटर ऊँची है।", "MAP", 0, {"stamp": "~1,949 m"}),
  ("چودہ اپریل اٹھارہ سو اٹھاسی کو کام شروع ہوا۔", "चौदह अप्रैल अठारह सौ अट्ठासी को काम शुरू हुआ।", "workers seen from far digging a tunnel entrance with picks, sepia", 1, {"stamp": "14.04.1888"}),
  ("مزدوروں نے پہاڑ کے دونوں طرف سے کھدائی کی، اور سخت چٹانوں کو توڑتے ہوئے آگے بڑھے۔", "मज़दूरों ने पहाड़ के दोनों तरफ़ से खुदाई की, और सख़्त चट्टानों को तोड़ते हुए आगे बढ़े।", "lantern light inside a rough rock tunnel under construction, painting style", 1, {}),
  ("تقریباً ساڑھے تین سال کی محنت کے بعد سرنگ مکمل ہوئی۔", "तक़रीबन साढ़े तीन साल की मेहनत के बाद सुरंग मुकम्मल हुई।", "workers seen from far celebrating at a tunnel entrance, sepia", 1, {}),
  ("اور پانچ ستمبر اٹھارہ سو اکانوے کو پہلا بھاپ کا انجن اس سرنگ سے گزرا۔", "और पाँच सितंबर अठारह सौ इक्यानवे को पहला भाप का इंजन इस सुरंग से गुज़रा।", "steam locomotive with smoke at a tunnel portal, sepia photograph look", 0, {"stamp": "05.09.1891", "hit": True}),
  ("خوجک سرنگ تقریباً تین اعشاریہ نو ایک کلومیٹر لمبی ہے۔", "ख़ोजक सुरंग तक़रीबन तीन दशमलव नौ एक किलोमीटर लंबी है।", "MAP", 0, {"label": "خوجک سرنگ", "stamp": "3.91 km"}),
  ("سرنگ کے ایک طرف شیلا باغ کا سٹیشن ہے، اور دوسری طرف سے پٹری چمن تک جاتی ہے۔", "सुरंग के एक तरफ़ शेला बाग़ का स्टेशन है, और दूसरी तरफ़ से पटरी चमन तक जाती है।", "small mountain railway station with a stone building, afternoon", 0, {"label": "شیلا باغ"}),
  ("پہلے ارادہ قندھار تک لائن لے جانے کا تھا، مگر بعد میں یہ چمن پر ہی ختم کر دی گئی۔", "पहले इरादा क़ंधार तक लाइन ले जाने का था, मगर बाद में यह चमन पर ही ख़त्म कर दी गई।", "railway buffer stop at the end of a track, desert background", 0, {}),
  ("سرنگ کا پتھر کا دروازہ آج بھی اپنی پرانی شان کے ساتھ کھڑا ہے، اور اسے پاکستان کے ریلوے ورثے کا حصہ سمجھا جاتا ہے۔", "सुरंग का पत्थर का दरवाज़ा आज भी अपनी पुरानी शान के साथ खड़ा है, और इसे पाकिस्तान के रेलवे विरसे का हिस्सा समझा जाता है।", "grand stone tunnel portal with arch and inscription, morning light", 0, {}),
 ]),
 ("سرحد کا دروازہ", "modern", [
  ("چمن کی سرحد پر ایک بڑا دروازہ ہے، جسے باب دوستی کہا جاتا ہے۔", "चमन की सरहद पर एक बड़ा दरवाज़ा है, जिसे बाब ए दोस्ती कहा जाता है।", "large border gate structure with trucks queued, daylight", 0, {"label": "باب دوستی", "hit": True}),
  ("یہ افغانستان اور کراچی کے بیچ تجارت کا ایک اہم راستہ ہے۔", "यह अफ़ग़ानिस्तान और कराची के बीच तिजारत का एक अहम रास्ता है।", "MAP", 0, {}),
  ("افغانستان کا بہت سا سامان کراچی کی بندرگاہ سے اتر کر اسی راستے سے آگے جاتا ہے۔", "अफ़ग़ानिस्तान का बहुत सा सामान कराची की बंदरगाह से उतर कर इसी रास्ते से आगे जाता है।", "containers being loaded on trucks at a port, aerial", 0, {}),
  ("ہر روز سینکڑوں ٹرک اور ہزاروں لوگ اس سرحد سے آتے جاتے رہے ہیں۔", "हर रोज़ सैकड़ों ट्रक और हज़ारों लोग इस सरहद से आते जाते रहे हैं।", "long line of colorful trucks at a border crossing, aerial", 0, {}),
  ("ایک رپورٹ کے مطابق سرحد کے اُس پار کی منڈی گاڑیوں کے پرزوں اور الیکٹرانکس سے بھری رہتی ہے۔", "एक रिपोर्ट के मुताबिक़ सरहद के उस पार की मंडी गाड़ियों के पुर्ज़ों और इलेक्ट्रॉनिक्स से भरी रहती है।", "market stalls with stacked auto parts and electronics, daylight", 0, {}),
  ("دو ہزار تئیس میں ٹرانزٹ تجارت کے لیے پرانے دروازے سے تقریباً ایک کلومیٹر دور ایک نیا دروازہ کھولا گیا۔", "दो हज़ार तेईस में ट्रांज़िट तिजारत के लिए पुराने दरवाज़े से तक़रीबन एक किलोमीटर दूर एक नया दरवाज़ा खोला गया।", "new modern border terminal with lanes for trucks, daylight", 0, {"stamp": "2023"}),
  ("مگر جب کبھی سرحد بند ہوتی ہے، تو دونوں طرف سامان اور لوگ کئی کئی دن پھنسے رہتے ہیں۔", "मगर जब कभी सरहद बंद होती है, तो दोनों तरफ़ सामान और लोग कई कई दिन फँसे रहते हैं।", "stranded trucks parked along a road with drivers seen from far, dusk", 1, {}),
  ("اسی لیے چمن کے لوگوں کی روزی کا بڑا حصہ اسی سرحد کے کھلنے اور بند ہونے سے جڑا ہے۔", "इसी लिए चमन के लोगों की रोज़ी का बड़ा हिस्सा इसी सरहद के खुलने और बंद होने से जुड़ा है।", "porters seen from far carrying goods on carts at a crossing, dusty light", 1, {}),
 ]),
 ("انگور اور انار", "warm", [
  ("چمن اور اس کے آس پاس کے پہاڑی علاقے میں انگور کے باغ ہیں۔", "चमन और इसके आस पास के पहाड़ी इलाक़े में अंगूर के बाग़ हैं।", "vineyard with green grape clusters in a dry valley, golden light", 0, {"hit": True}),
  ("پانی کم ہے، اس لیے بہت سے باغبان اب سولر پمپ لگا کر زمین سے پانی نکالتے ہیں۔", "पानी कम है, इस लिए बहुत से बाग़बान अब सोलर पंप लगा कर ज़मीन से पानी निकालते हैं।", "solar panels next to an orchard with a water pump, sunny", 0, {}),
  ("ایک رپورٹ کے مطابق یہاں سال میں تقریباً سولہ سو ٹن انگور اگتا ہے۔", "एक रिपोर्ट के मुताबिक़ यहाँ साल में तक़रीबन सोलह सौ टन अंगूर उगता है।", "farmer's hands holding a bunch of grapes, close up", 1, {"stamp": "~1,600 t"}),
  ("مگر بازار میں بکنے والا زیادہ تر انگور افغانستان سے اسی سرحد کے راستے آتا ہے۔", "मगर बाज़ार में बिकने वाला ज़्यादा तर अंगूर अफ़ग़ानिस्तान से इसी सरहद के रास्ते आता है।", "crates of grapes being loaded onto a truck, workers seen from behind", 1, {}),
  ("قندھاری انار بھی یہیں سے آتا ہے۔ کہا جاتا ہے کہ کبھی روز تقریباً ڈھائی سو ٹرک انار لے کر یہ سرحد پار کرتے تھے۔", "क़ंधारी अनार भी यहीं से आता है। कहा जाता है कि कभी रोज़ तक़रीबन ढाई सौ ट्रक अनार ले कर यह सरहद पार करते थे।", "pile of large red pomegranates in a market, close up", 0, {"stamp": "~250 trucks"}),
  ("سرحد کی بندش کے بعد کچھ کسانوں نے سیب کی جگہ انار لگانے شروع کیے۔", "सरहद की बंदिश के बाद कुछ किसानों ने सेब की जगह अनार लगाने शुरू किए।", "young pomegranate trees in an orchard with drip irrigation, morning", 0, {}),
  ("گرمیوں کے آخر میں چمن کے بازار انگور، انار اور خشک میووں سے بھر جاتے ہیں۔", "गर्मियों के आख़िर में चमन के बाज़ार अंगूर, अनार और ख़ुश्क मेवों से भर जाते हैं।", "market stall with grapes, pomegranates and dried fruits, warm light", 0, {}),
 ]),
 ("خدا حافظ چمن", "emotional", [
  ("ایک شہر جہاں ریل پہاڑ کے اندر سے گزر کر آتی ہے، اور جہاں سے دو ملکوں کے بیچ تجارت کا دروازہ کھلتا ہے۔", "एक शहर जहाँ रेल पहाड़ के अंदर से गुज़र कर आती है, और जहाँ से दो मुल्कों के बीच तिजारत का दरवाज़ा खुलता है।", "train in a mountain valley at sunset, wide shot", 0, {}),
  ("یہ تھا چمن۔", "यह था चमन।", "border town at dusk with mountains behind, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chaman (2023: 130,139)", "https://en.wikipedia.org/wiki/Chaman"),
 ("Wikipedia, Chaman District (2021; 433,768)", "https://en.wikipedia.org/wiki/Chaman_District"),
 ("Wikipedia, Khojak Tunnel (3.91 km; 1888–1891)", "https://en.wikipedia.org/wiki/Khojak_Tunnel"),
 ("Dawn, Heritage: imperial grit, spies and locomotives", "https://www.dawn.com/news/1527473"),
 ("IRFCA, Arrow through Khwaja Amran: Chaman Extension Railway", "https://irfca.org/articles/chaman-extension-railway.html"),
 ("Wikipedia, Toba Achakzai", "https://en.wikipedia.org/wiki/Toba_Achakzai"),
 ("Dawn, Border trade to boost country's economy", "https://www.dawn.com/news/1594258"),
 ("Dawn, New gate for transit trade at Chaman (2023)", "https://www.dawn.com/news/1751700"),
 ("Lok Sujag, Chaman's grapes", "https://loksujag.com/story/grapes-production-chaman-balochistan-eng"),
 ("Lok Sujag, Chaman border closure", "https://loksujag.com/story/pak-afghan-trade-hurdles-eng"),
 ("Arab News, Kandahari pomegranate trade", "https://www.arabnews.com/node/2414431"),
 ("Arab News, Apples to pomegranates: farmers adapt to border closures", "https://www.arabnews.pk/pakistan/apples-to-pomegranates-pakistani-farmers-adapt-to-afghan-border-closures-3007074"),
]

build({"title": "Chaman ki Sair: Pahar ke Andar se Rail | چمن کی سیر: پہاڑ کے اندر سے ریل",
       "title_ur": "چمن کی سیر: پہاڑ کے اندر سے ریل", "thumb_ur": "چمن: خوجک سرنگ", "place": "Chaman, Pakistan"},
      ['30.92,66.45', 'چمن', 'PAK', 'کوئٹہ@30.18,67.00', 'قندھار@31.61,65.71', 'شیلا باغ@30.80,66.60'],
      chapters, sources, 'chaman.json')
