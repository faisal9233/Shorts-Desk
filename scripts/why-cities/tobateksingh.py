from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ایک تالاب، ایک مہمان نواز", "mystery", [
  ("بہت پہلے، ایک ویران راستے پر ایک چھوٹا سا تالاب تھا۔", "बहुत पहले, एक वीरान रास्ते पर एक छोटा सा तालाब था।", "small village pond under a big tree on a dusty road, painting style", 0, S),
  ("وہاں ایک شخص تھکے ہارے پیاسے مسافروں کو پانی پلاتا، اور انہیں سایہ دیتا۔", "वहाँ एक शख़्स थके हारे प्यासे मुसाफ़िरों को पानी पिलाता, और उन्हें साया देता।", "travellers seen from far resting under a tree beside a pond, painting style", 1, {"hit": True}),
  ("آہستہ آہستہ لوگ اس تالاب کو اسی کے نام سے پکارنے لگے۔", "आहिस्ता आहिस्ता लोग इस तालाब को उसी के नाम से पुकारने लगे।", "clay water pots beside a pond, close up", 0, {}),
  ("آج ہم چلیں گے ٹوبہ ٹیک سنگھ کی سیر پر۔", "आज हम चलेंगे टोबा टेक सिंह की सैर पर।", "aerial view of a punjab town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ٹوبہ ٹیک سنگھ پنجاب کے ضلع ٹوبہ ٹیک سنگھ کا صدر مقام ہے۔", "टोबा टेक सिंह पंजाब के ज़िले टोबा टेक सिंह का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ تئیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख तेईस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "123,102", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً پچیس لاکھ۔", "और पूरे ज़िले की आबादी तक़रीबन पच्चीस लाख।", "villages among green fields, aerial", 0, {"stamp": "~2.5M"}),
  ("یاد رہے، اسی ضلع کے گوجرہ اور کمالیہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी ज़िले के गोजरा और कमालिया की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("ٹیک سنگھ کا ٹوبہ", "warm", [
  ("پنجابی میں تالاب کو ٹوبہ کہتے ہیں۔", "पंजाबी में तालाब को टोबा कहते हैं।", "pond with reflections of trees", 0, {"label": "ٹوبہ = تالاب", "hit": True}),
  ("ضلع کی سرکاری ویب سائٹ کے مطابق ٹیک سنگھ نام کا ایک سکھ یہاں مسافروں کو پانی اور آرام کی جگہ دیتا تھا۔", "ज़िले की सरकारी वेबसाइट के मुताबिक़ टेक सिंह नाम का एक सिख यहाँ मुसाफ़िरों को पानी और आराम की जगह देता था।", "simple roadside rest place with charpoys under a tree, painting style", 0, {}),
  ("اسی لیے یہ جگہ ٹوبہ ٹیک سنگھ، یعنی ٹیک سنگھ کا تالاب، کہلائی۔", "इसी लिए यह जगह टोबा टेक सिंह, यानी टेक सिंह का तालाब, कहलाई।", "MAP", 0, {"label": "ٹوبہ ٹیک سنگھ"}),
  ("ایک ذریعے کے مطابق قصبہ نہری کالونیوں کے شروع کے دور میں آباد ہوا، اور اس کی ابتدائی تاریخ کے بارے میں زیادہ معلوم نہیں۔", "एक ज़रिये के मुताबिक़ क़स्बा नहरी कॉलोनियों के शुरू के दौर में आबाद हुआ, और इसकी इब्तिदाई तारीख़ के बारे में ज़्यादा मालूम नहीं।", "canal with new farmland, sepia", 0, {}),
 ]),
 ("منٹو کی کہانی", "emotional", [
  ("اس شہر کا نام اردو ادب کی ایک مشہور کہانی کی وجہ سے بھی دنیا بھر میں جانا جاتا ہے۔", "इस शहर का नाम उर्दू अदब की एक मशहूर कहानी की वजह से भी दुनिया भर में जाना जाता है।", "old typewriter with urdu pages, warm lamp light", 0, {"hit": True}),
  ("سعادت حسن منٹو نے ٹوبہ ٹیک سنگھ کے نام سے ایک افسانہ لکھا، جو تقسیم کے دکھ کی کہانی ہے۔", "सआदत हसन मंटो ने टोबा टेक सिंह के नाम से एक अफ़साना लिखा, जो तक़सीम के दुख की कहानी है।", "old book cover on a wooden table, close up", 0, {"label": "منٹو"}),
  ("اس کہانی کا مرکزی کردار ایک ایسا شخص ہے، جو بار بار یہی پوچھتا ہے کہ اس کا ٹوبہ ٹیک سنگھ کہاں ہے۔", "इस कहानी का मरकज़ी किरदार एक ऐसा शख़्स है, जो बार बार यही पूछता है कि उसका टोबा टेक सिंह कहाँ है।", "lone figure seen from behind standing between two fences, dusk", 1, {}),
 ]),
 ("خدا حافظ ٹوبہ ٹیک سنگھ", "emotional", [
  ("ایک شہر جس کا نام ایک مہمان نواز کے تالاب سے آیا، اور ایک کہانی نے امر کر دیا۔", "एक शहर जिसका नाम एक मेहमान नवाज़ के तालाब से आया, और एक कहानी ने अमर कर दिया।", "pond at sunset with a big tree", 0, {}),
  ("یہ تھا ٹوبہ ٹیک سنگھ۔", "यह था टोबा टेक सिंह।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Toba Tek Singh District Government, Our History (Tek Singh; pond)", "https://tobateksingh.punjab.gov.pk/node/65"),
 ("Wikipedia, Toba Tek Singh (2023: 123,102)", "https://en.wikipedia.org/wiki/Toba_Tek_Singh"),
 ("Wikipedia, Toba Tek Singh District", "https://en.wikipedia.org/wiki/Toba_Tek_Singh_District"),
 ("LiveHistoryIndia, Stepping into Manto's Toba Tek Singh", "https://livehistoryindia.com/story/living-culture/toba-tek-singh"),
 ("The News (TNS), The man and the city", "https://www.thenews.com.pk/tns/detail/1287761-the-man-and-the-city"),
]

build({"title": "Toba Tek Singh ki Sair: Talaab aur Kahani | ٹوبہ ٹیک سنگھ کی سیر: تالاب اور کہانی",
       "title_ur": "ٹوبہ ٹیک سنگھ کی سیر: تالاب اور کہانی", "thumb_ur": "ٹوبہ ٹیک سنگھ", "place": "Toba Tek Singh, Pakistan"},
      ['30.97,72.48', 'ٹوبہ ٹیک سنگھ', 'PAK', 'گوجرہ@31.15,72.68', 'کمالیہ@30.73,72.65', 'فیصل آباد@31.42,73.08'],
      chapters, sources, 'tobateksingh.json')
