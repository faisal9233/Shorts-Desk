from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("تاجروں کا دارالحکومت", "mystery", [
  ("ایک زمانہ تھا جب کابل، بخارا اور سمرقند کے بازاروں میں ایک ہی شہر کے تاجروں کا نام چلتا تھا۔", "एक ज़माना था जब काबुल, बुख़ारा और समरक़ंद के बाज़ारों में एक ही शहर के ताजिरों का नाम चलता था।", "old central asian bazaar with domes and caravans, painting style", 0, S),
  ("وہ قافلوں کو قرض دیتے، ہنڈیاں لکھتے، اور ہزاروں میل دور تک پیسہ پہنچاتے تھے۔", "वह क़ाफ़िलों को क़र्ज़ देते, हुंडियाँ लिखते, और हज़ारों मील दूर तक पैसा पहुँचाते थे।", "old handwritten trade ledger with coins, close up, warm light", 0, {"hit": True}),
  ("ایک انگریز سیاح نے اس شہر کو تاجروں، ساہوکاروں اور صرافوں کا دارالحکومت کہا تھا۔", "एक अंग्रेज़ सय्याह ने इस शहर को ताजिरों, साहूकारों और सर्राफ़ों का दारुल हुकूमत कहा था।", "old english travel book open on a desk, close up", 0, {}),
  ("آج ہم چلیں گے شکارپور کی سیر پر۔", "आज हम चलेंगे शिकारपुर की सैर पर।", "aerial view of an old walled city with havelis, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("شکارپور شمالی سندھ میں ضلع شکارپور کا صدر مقام ہے، سکھر کے شمال مغرب میں۔", "शिकारपुर उत्तरी सिंध में ज़िला शिकारपुर का सदर मक़ाम है, सक्खर के उत्तर पच्छिम में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ پانچ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख पाँच हज़ार थी।", "old city bazaar street with shops, people seen from far", 1, {"stamp": "204,938", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً تیرہ لاکھ چھیاسی ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन तेरह लाख छियासी हज़ार।", "villages among rice fields, aerial", 0, {"stamp": "1,386,330"}),
  ("شکارپور کو کبھی سندھ کا پیرس بھی کہا جاتا تھا۔", "शिकारपुर को कभी सिंध का पैरिस भी कहा जाता था।", "elegant old street with carved wooden balconies, soft morning light", 0, {"label": "سندھ کا پیرس"}),
 ]),
 ("شکار یا تجارت؟", "epic", [
  ("شکارپور کا مطلب ہے شکار کا شہر۔ کہا جاتا ہے کہ یہ علاقہ کبھی شکار گاہ تھا۔", "शिकारपुर का मतलब है शिकार का शहर। कहा जाता है कि यह इलाक़ा कभी शिकार गाह था।", "dense riverine forest with deer, painting style", 0, {"label": "شکار + پور"}),
  ("مگر کچھ مورخ کہتے ہیں کہ یہ شروع سے تجارت کا مرکز تھا، اور کچھ کہتے ہیں دونوں باتیں سچ ہیں۔", "मगर कुछ मुअर्रिख़ कहते हैं कि यह शुरू से तिजारत का मरकज़ था, और कुछ कहते हैं दोनों बातें सच हैं।", "old merchants' quarter with tall houses, sepia", 0, {}),
  ("اٹھارہویں صدی میں یہ افغان حکمرانوں کے زیر اثر رہا، جس سے یہاں کے تاجروں کو افغانستان اور وسطی ایشیا تک راستہ ملا۔", "अठारहवीं सदी में यह अफ़ग़ान हुक्मरानों के ज़ेरे असर रहा, जिससे यहाँ के ताजिरों को अफ़ग़ानिस्तान और वुस्ती एशिया तक रास्ता मिला।", "camel caravan crossing mountain passes, painting style", 0, {"hit": True}),
  ("تقریباً سترہ سو پچاس سے انیس سو سینتالیس تک شکارپوری تاجروں کا جال پورے خطے میں پھیلا رہا۔", "तक़रीबन सत्रह सौ पचास से उन्नीस सौ सैंतालीस तक शिकारपुरी ताजिरों का जाल पूरे ख़ित्ते में फैला रहा।", "MAP", 0, {"stamp": "~1750–1947"}),
  ("تقریباً دو صدیوں تک یہاں کے تاجروں نے افغانستان اور شمالی ہندوستان کے بیچ قافلوں کی تجارت کو سرمایہ دیا۔", "तक़रीबन दो सदियों तक यहाँ के ताजिरों ने अफ़ग़ानिस्तान और उत्तरी हिंदुस्तान के बीच क़ाफ़िलों की तिजारत को सरमाया दिया।", "trade goods and spice sacks in an old caravanserai", 0, {}),
 ]),
 ("دیواروں والا شہر", "warm", [
  ("پرانا شکارپور ایک دیواروں والا شہر تھا، جس کے آٹھ دروازے تھے۔ ان میں سے ایک لکھی در کہلاتا ہے۔", "पुराना शिकारपुर एक दीवारों वाला शहर था, जिसके आठ दरवाज़े थे। इनमें से एक लक्खी दर कहलाता है।", "old city gate with arch and wooden doors, afternoon", 0, {"label": "لکھی در", "stamp": "8 gates"}),
  ("اندر تنگ گلیاں ہیں، اور ان میں لکڑی کے نقش و نگار والی پرانی حویلیاں۔", "अंदर तंग गलियाँ हैं, और इनमें लकड़ी के नक़्श ओ निगार वाली पुरानी हवेलियाँ।", "narrow lane with carved wooden doors and balconies of old havelis", 0, {"hit": True}),
  ("یہ حویلیاں امیر تاجروں نے بنوائی تھیں، اور ان پر کاریگری آج بھی حیران کرتی ہے۔", "यह हवेलियाँ अमीर ताजिरों ने बनवाई थीं, और इन पर कारीगरी आज भी हैरान करती है।", "close up of intricate carved wooden door panel", 0, {}),
 ]),
 ("ختم ہوتی شان", "sad", [
  ("مگر انیس سو سینتالیس کے بعد بہت سے تاجر خاندان یہاں سے چلے گئے۔", "मगर उन्नीस सौ सैंतालीस के बाद बहुत से ताजिर ख़ानदान यहाँ से चले गए।", "empty old haveli courtyard with dust and fallen leaves", 0, {"stamp": "1947"}),
  ("آج بہت سی حویلیاں خستہ حال ہیں۔ ورلڈ مونیومنٹس فنڈ نے اسے سندھ کی شہری تاریخ کی ایک مٹتی ہوئی وراثت کہا ہے۔", "आज बहुत सी हवेलियाँ ख़स्ता हाल हैं। वर्ल्ड मोनुमेंट्स फ़ंड ने इसे सिंध की शहरी तारीख़ की एक मिटती हुई विरासत कहा है।", "crumbling old building with broken wooden balcony", 0, {"label": "World Monuments Fund"}),
  ("اگر ان کی حفاظت نہ کی گئی، تو تاریخ کا یہ باب صرف کتابوں میں رہ جائے گا۔", "अगर इनकी हिफ़ाज़त न की गई, तो तारीख़ का यह बाब सिर्फ़ किताबों में रह जाएगा।", "old photograph of a haveli lying on a table, close up", 0, {}),
 ]),
 ("خدا حافظ شکارپور", "emotional", [
  ("ایک شہر جس کے تاجروں کا نام کبھی سمرقند تک پہنچتا تھا، اور جس کی حویلیاں آج بھی وہ کہانی سناتی ہیں۔", "एक शहर जिसके ताजिरों का नाम कभी समरक़ंद तक पहुँचता था, और जिसकी हवेलियाँ आज भी वह कहानी सुनाती हैं।", "old haveli at sunset", 0, {}),
  ("یہ تھا شکارپور۔", "यह था शिकारपुर।", "old city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "old city lane at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Shikarpur, Sindh (merchant network c. 1750–1947; Burton quote)", "https://en.wikipedia.org/wiki/Shikarpur,_Sindh"),
 ("Wikipedia, Shikarpur Tehsil (2023: 204,938)", "https://en.wikipedia.org/wiki/Shikarpur_Tehsil"),
 ("World Monuments Fund, A fading legacy of Sindh's urban history", "https://wmf.org/node/14638"),
 ("World Monuments Fund, From India to Central Asia and beyond", "https://wmf.org/node/13515"),
 ("Daily Times, Shikarpur — a journey through history", "https://dailytimes.com.pk/268110/shikarpur-a-journey-through-history"),
 ("Dawn, Requiem for a city (Lakhi Darr; eight gates)", "https://www.dawn.com/in-depth/requiem-for-a-city/"),
 ("Express Tribune, Memories of Shikarpur, the Paris of Sindh", "https://tribune.com.pk/article/26046/memories-of-shikarpur-the-paris-of-sindh"),
]

build({"title": "Shikarpur ki Sair: Tajiron ka Shehar | شکارپور کی سیر: تاجروں کا شہر",
       "title_ur": "شکارپور کی سیر: تاجروں کا شہر", "thumb_ur": "شکارپور: سندھ کا پیرس", "place": "Shikarpur, Pakistan"},
      ['27.96,68.64', 'شکارپور', 'PAK', 'سکھر@27.71,68.86', 'جیکب آباد@28.28,68.44', 'لاڑکانہ@27.56,68.21'],
      chapters, sources, 'shikarpur.json')
