from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("صحرا میں پیدائش", "mystery", [
  ("پندرہ سو بیالیس۔ ایک شکست خوردہ بادشاہ اپنے ساتھیوں کے ساتھ صحرا میں پناہ ڈھونڈ رہا ہے۔", "पंद्रह सौ बयालीस। एक शिकस्त ख़ुर्दा बादशाह अपने साथियों के साथ सहरा में पनाह ढूँढ रहा है।", "small caravan seen from far crossing desert dunes at dusk, painting style", 0, {**S, "stamp": "1542"}),
  ("ایک قلعے کے راجپوت حکمران اسے پناہ دیتے ہیں۔ اور یہیں اس کے ہاں ایک بیٹا پیدا ہوتا ہے۔", "एक क़िले के राजपूत हुक्मरान उसे पनाह देते हैं। और यहीं उसके हाँ एक बेटा पैदा होता है।", "old desert fort with round bastions at night, lantern light", 0, {"hit": True}),
  ("وہ بیٹا بڑا ہو کر مغل بادشاہ اکبر بنا۔", "वह बेटा बड़ा हो कर मुग़ल बादशाह अकबर बना।", "grand mughal court seen from far, painting style", 0, {"label": "اکبر"}),
  ("آج ہم چلیں گے عمرکوٹ کی سیر پر۔", "आज हम चलेंगे उमरकोट की सैर पर।", "aerial view of a desert town with a fort, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("عمرکوٹ سندھ میں تھر کے صحرا کے کنارے، ضلع عمرکوٹ کا صدر مقام ہے۔", "उमरकोट सिंध में थर के सहरा के किनारे, ज़िला उमरकोट का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ پینتالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख पैंतालीस हज़ार थी।", "busy desert town bazaar, people seen from far", 1, {"stamp": "144,558", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً ساڑھے گیارہ لاکھ۔", "और पूरे ज़िले की आबादी तक़रीबन साढ़े ग्यारह लाख।", "desert villages with round huts, aerial", 0, {"stamp": "~1.16M"}),
  ("یہ پاکستان کے ان چند علاقوں میں سے ہے جہاں ہندو اور مسلمان بڑی تعداد میں ساتھ ساتھ رہتے ہیں۔", "यह पाकिस्तान के उन चंद इलाक़ों में से है जहाँ हिंदू और मुसलमान बड़ी तादाद में साथ साथ रहते हैं।", "colorful desert market with mixed crowd seen from far", 1, {}),
 ]),
 ("عمرکوٹ کا قلعہ", "epic", [
  ("عمرکوٹ کا قلعہ تقریباً گیارہویں صدی کا بتایا جاتا ہے، اور یہ علاقہ سوڈھا راجپوتوں کا تھا۔", "उमरकोट का क़िला तक़रीबन ग्यारहवीं सदी का बताया जाता है, और यह इलाक़ा सोढा राजपूतों का था।", "massive brick fort walls in the desert, morning light", 0, {"label": "عمرکوٹ قلعہ", "hit": True}),
  ("اکبر کے والد ہمایوں شیر شاہ سوری سے ہار کر بھاگ رہے تھے، جب انہیں یہاں پناہ ملی۔", "अकबर के वालिद हुमायूँ शेर शाह सूरी से हार कर भाग रहे थे, जब उन्हें यहाँ पनाह मिली।", "mughal horsemen seen from far approaching a desert fort, painting style", 0, {}),
  ("اکبر کی پیدائش کی جگہ پر ذرائع میں فرق ہے۔ کچھ کہتے ہیں قلعے کے اندر، اور کچھ قلعے سے تقریباً پانچ کلومیٹر دور۔", "अकबर की पैदाइश की जगह पर ज़राए में फ़र्क़ है। कुछ कहते हैं क़िले के अंदर, और कुछ क़िले से तक़रीबन पाँच किलोमीटर दूर।", "MAP", 0, {"stamp": "~5 km"}),
  ("اس دوسری جگہ پر آج ایک یادگار بنی ہوئی ہے۔", "इस दूसरी जगह पर आज एक यादगार बनी हुई है।", "small monument in open desert land under a wide sky", 0, {}),
 ]),
 ("شیو مندر", "festive", [
  ("شہر سے تقریباً چھ کلومیٹر دور ایک پرانا شیو مندر ہے، جو سندھ کے سب سے پرانے اور معتبر مندروں میں گنا جاتا ہے۔", "शहर से तक़रीबन छह किलोमीटर दूर एक पुराना शिव मंदिर है, जो सिंध के सबसे पुराने और मोतबर मंदिरों में गिना जाता है।", "old white hindu temple in the desert, soft morning light", 0, {"label": "شیو مندر", "hit": True}),
  ("یہاں ہر سال مہا شیو راتری کا میلہ لگتا ہے، جس میں تقریباً ڈھائی لاکھ لوگ آتے ہیں۔", "यहाँ हर साल महा शिवरात्रि का मेला लगता है, जिसमें तक़रीबन ढाई लाख लोग आते हैं।", "huge festival crowd seen from far around a temple at night, lamps", 1, {"stamp": "~250,000"}),
  ("یہ پاکستان کے سب سے بڑے مذہبی میلوں میں سے ایک ہے۔", "यह पाकिस्तान के सबसे बड़े मज़हबी मेलों में से एक है।", "colorful lamps and flowers at a festival, close up", 0, {}),
 ]),
 ("خدا حافظ عمرکوٹ", "emotional", [
  ("ایک صحرائی شہر، جہاں ایک قلعے نے ایک بھاگتے بادشاہ کو پناہ دی، اور جہاں آج بھی میلوں میں ہزاروں لوگ جمع ہوتے ہیں۔", "एक सहराई शहर, जहाँ एक क़िले ने एक भागते बादशाह को पनाह दी, और जहाँ आज भी मेलों में हज़ारों लोग जमा होते हैं।", "desert fort at sunset", 0, {}),
  ("یہ تھا عمرکوٹ۔", "यह था उमरकोट।", "desert town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Umerkot (Akbar 1542; Shiv Mandir; 2023: 144,558)", "https://en.wikipedia.org/wiki/Umerkot"),
 ("Wikipedia, Umerkot District", "https://en.wikipedia.org/wiki/Umerkot_District"),
 ("Wikipedia, Umarkot Fort (Sodha Rajputs)", "https://en.wikipedia.org/wiki/Umarkot_Fort"),
 ("Express Tribune, Umerkot Qila stands tall in history", "https://tribune.com.pk/story/2320096/entertainment"),
 ("Anadolu, Pakistan's Thar Desert boasts rich architecture", "https://aa.com.tr/en/asia-pacific/pakistans-thar-desert-boasts-rich-architecture/2363213"),
]

build({"title": "Umarkot ki Sair: Sehra ka Qila | عمرکوٹ کی سیر: صحرا کا قلعہ",
       "title_ur": "عمرکوٹ کی سیر: صحرا کا قلعہ", "thumb_ur": "عمرکوٹ: 1542", "place": "Umarkot, Pakistan"},
      ['25.36,69.74', 'عمرکوٹ', 'PAK', 'میرپور خاص@25.53,69.01', 'مٹھی@24.74,69.80', 'کنری@25.18,69.56'],
      chapters, sources, 'umarkot.json')
