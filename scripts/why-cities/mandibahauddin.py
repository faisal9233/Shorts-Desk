from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("منڈی اور بزرگ", "mystery", [
  ("ایک ریلوے اسٹیشن کا بورڈ بدلا جاتا ہے۔ پرانا نام اترتا ہے، اور نیا نام لگتا ہے۔", "एक रेलवे स्टेशन का बोर्ड बदला जाता है। पुराना नाम उतरता है, और नया नाम लगता है।", "old railway station signboard being changed, sepia photograph look", 0, {**S, "stamp": "1924"}),
  ("اس نام کا ایک حصہ اناج کی منڈی سے آیا، اور دوسرا ایک صوفی بزرگ سے۔", "इस नाम का एक हिस्सा अनाज की मंडी से आया, और दूसरा एक सूफ़ी बुज़ुर्ग से।", "grain market with sacks of wheat, sepia", 0, {"label": "منڈی + بہاؤالدین", "hit": True}),
  ("آج ہم چلیں گے منڈی بہاؤالدین کی سیر پر۔", "आज हम चलेंगे मंडी बहाउद्दीन की सैर पर।", "aerial view of a punjab town between two rivers, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("منڈی بہاؤالدین پنجاب میں دریائے جہلم اور دریائے چناب کے بیچ، ضلع منڈی بہاؤالدین کا صدر مقام ہے۔", "मंडी बहाउद्दीन पंजाब में दरियाए जेहलम और दरियाए चनाब के बीच, ज़िला मंडी बहाउद्दीन का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ بتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख बत्तीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "232,361", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً ایک لاکھ ننانوے ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन एक लाख निन्यानवे हज़ार थी।", "MAP", 0, {"stamp": "2017: 198,643"}),
  ("اور پورے ضلع کی آبادی تقریباً اٹھارہ لاکھ انتیس ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन अठारह लाख उनतीस हज़ार।", "villages among wheat fields, aerial", 0, {"stamp": "1,829,486"}),
 ]),
 ("نام کی کہانی", "epic", [
  ("نام کا پہلا حصہ منڈی ہے، کیونکہ یہ اناج کی منڈی تھی۔", "नाम का पहला हिस्सा मंडी है, क्योंकि यह अनाज की मंडी थी।", "farmers seen from far unloading grain sacks at a market", 1, {"hit": True}),
  ("اور بہاؤالدین ایک صوفی بزرگ تھے۔", "और बहाउद्दीन एक सूफ़ी बुज़ुर्ग थे।", "small shrine with a green dome under a tree", 0, {}),
  ("انیس سو چوبیس میں پنڈی بہاؤالدین ریلوے اسٹیشن کا نام بدل کر منڈی بہاؤالدین ریلوے اسٹیشن رکھ دیا گیا۔", "उन्नीस सौ चौबीस में पिंडी बहाउद्दीन रेलवे स्टेशन का नाम बदल कर मंडी बहाउद्दीन रेलवे स्टेशन रख दिया गया।", "old railway station building with a steam train, sepia", 0, {"stamp": "1924", "label": "پنڈی → منڈی"}),
  ("کہا جاتا ہے کہ اس علاقے کی لکھی ہوئی تاریخ سکندر اعظم کے زمانے تک جاتی ہے۔", "कहा जाता है कि इस इलाक़े की लिखी हुई तारीख़ सिकंदर ए आज़म के ज़माने तक जाती है।", "ancient greek army seen from far near a river, painting style", 0, {}),
  ("یاد رہے، دریا کے پار جہلم کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, दरिया के पार जेहलम की सैर हम पहले कर चुके हैं।", "river jhelum with a bridge at sunset", 0, {}),
 ]),
 ("دو دریاؤں کی زمین", "upbeat", [
  ("دو دریاؤں کے بیچ ہونے کی وجہ سے یہاں کی زمین بہت زرخیز ہے۔", "दो दरियाओं के बीच होने की वजह से यहाँ की ज़मीन बहुत ज़रख़ेज़ है।", "lush green wheat and rice fields, aerial", 0, {"hit": True}),
  ("گندم، چاول اور گنا یہاں کی بڑی فصلیں ہیں، اور شہر آج بھی ان کی منڈی ہے۔", "गेहूँ, चावल और गन्ना यहाँ की बड़ी फ़सलें हैं, और शहर आज भी इनकी मंडी है।", "grain market with tractor trolleys", 0, {}),
  ("اس ضلع کے بہت سے لوگ بیرون ملک کام کرتے ہیں۔", "इस ज़िले के बहुत से लोग बैरून ए मुल्क काम करते हैं।", "airport departure hall seen from far", 0, {}),
 ]),
 ("خدا حافظ منڈی بہاؤالدین", "emotional", [
  ("ایک شہر جس کا نام ایک منڈی اور ایک بزرگ نے مل کر رکھا۔", "एक शहर जिसका नाम एक मंडी और एक बुज़ुर्ग ने मिल कर रखा।", "fields at sunset between rivers", 0, {}),
  ("یہ تھا منڈی بہاؤالدین۔", "यह था मंडी बहाउद्दीन।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Mandi Bahauddin (name; 1924 station rename; 2023: 232,361)", "https://en.wikipedia.org/wiki/Mandi_Bahauddin"),
 ("Wikipedia, Mandi Bahauddin District (2023: 1,829,486)", "https://en.wikipedia.org/wiki/Mandi_Bahauddin_District"),
 ("Pakistan Bureau of Statistics, District at a glance: Mandi Bahauddin", "https://www.pbs.gov.pk/sites/default/files/tables/district_at_glance/Mandi_Bahauddin.pdf"),
 ("Wikipedia, Mandi Bahauddin Tehsil", "https://en.wikipedia.org/wiki/Mandi_Bahauddin_Tehsil"),
]

build({"title": "Mandi Bahauddin ki Sair: Mandi aur Buzurg | منڈی بہاؤالدین کی سیر: منڈی اور بزرگ",
       "title_ur": "منڈی بہاؤالدین کی سیر: منڈی اور بزرگ", "thumb_ur": "منڈی بہاؤالدین", "place": "Mandi Bahauddin, Pakistan"},
      ['32.59,73.49', 'منڈی بہاؤالدین', 'PAK', 'جہلم@32.94,73.73', 'گجرات@32.57,74.08', 'سرگودھا@32.08,72.67'],
      chapters, sources, 'mandibahauddin.json')
