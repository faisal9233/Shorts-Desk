from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دریا کی یادیں", "mystery", [
  ("دریائے سندھ کے مغربی کنارے پر ایک پرانا قصبہ ہے، جس کا پرانا حصہ صدیوں میں دریا بہا لے گیا۔", "दरियाए सिंध के मग़रिबी किनारे पर एक पुराना क़स्बा है, जिसका पुराना हिस्सा सदियों में दरिया बहा ले गया।", "wide river eroding a mud bank near a small town, morning", 0, S),
  ("ڈان اخبار نے اس کی کہانی کو یادوں کا نام دیا۔", "डॉन अख़बार ने इसकी कहानी को यादों का नाम दिया।", "old faded photograph of tall old houses, sepia", 0, {"label": "Memories of Manjhand", "hit": True}),
  ("آج ہم چلیں گے مانجھند کی سیر پر۔", "आज हम चलेंगे मांझंद की सैर पर।", "aerial view of a small town by a river with brown hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مانجھند سندھ کے ضلع جامشورو کا ایک تعلقہ اور ٹاؤن کمیٹی ہے۔", "मांझंद सिंध के ज़िले जामशोरो का एक तअल्लुक़ा और टाउन कमेटी है।", "MAP", 0, {}),
  ("جامشورو ضلع چودہ دسمبر دو ہزار چار کو دادو سے الگ کر کے بنایا گیا۔", "जामशोरो ज़िला चौदह दिसंबर दो हज़ार चार को दादू से अलग कर के बनाया गया।", "MAP", 0, {"stamp": "14 Dec 2004"}),
  ("دو ہزار تئیس کی مردم شماری میں پورے مانجھند تعلقے کی آبادی تقریباً ایک لاکھ باسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में पूरे मांझंद तअल्लुक़े की आबादी तक़रीबन एक लाख बासठ हज़ार थी।", "villages along a river with fields, aerial", 0, {"stamp": "161,794", "hit": True}),
  ("انیس سو اٹھانوے میں یہ تقریباً ایک لاکھ تھی۔", "उन्नीस सौ अट्ठानवे में यह तक़रीबन एक लाख थी।", "small town street, people seen from far", 1, {"stamp": "1998: 100,105"}),
  ("یاد رہے، دادو کی سیر ہم پہلے کر چکے ہیں۔ یہ علاقہ کبھی اسی کا حصہ تھا۔", "याद रहे, दादू की सैर हम पहले कर चुके हैं। यह इलाक़ा कभी उसी का हिस्सा था।", "MAP", 0, {}),
 ]),
 ("پرانا مانجھند", "epic", [
  ("ڈان کے مطابق مانجھند کی جڑیں بہت پرانی ہیں، لیکن پرانا قصبہ وقت کے ساتھ دریا میں بہہ گیا۔", "डॉन के मुताबिक़ मांझंद की जड़ें बहुत पुरानी हैं, लेकिन पुराना क़स्बा वक़्त के साथ दरिया में बह गया।", "ruins of old buildings at a river edge", 0, {"hit": True}),
  ("ایک استاد کے حوالے سے ڈان لکھتا ہے کہ یہاں کی ہندو برادری نے شاندار اور اونچی عمارتیں بنوائی تھیں۔", "एक उस्ताद के हवाले से डॉन लिखता है कि यहाँ की हिंदू बिरादरी ने शानदार और ऊँची इमारतें बनवाई थीं।", "tall old havelis with carved wooden balconies, afternoon light", 0, {}),
  ("یہاں ایک مندر، دربار مانجھند، بھی ہے۔", "यहाँ एक मंदिर, दरबार मांझंद, भी है।", "small old temple building in a sindh town", 0, {"label": "دربار مانجھند"}),
 ]),
 ("دریا اور پہاڑ", "upbeat", [
  ("مانجھند تعلقے کا ایک اور قصبہ سن ہے، جو مشہور رنی کوٹ قلعے سے تقریباً تیس کلومیٹر دور ہے۔", "मांझंद तअल्लुक़े का एक और क़स्बा सन है, जो मशहूर रन्नी कोट क़िले से तक़रीबन तीस किलोमीटर दूर है।", "long ancient stone wall winding over brown hills", 0, {"label": "رنی کوٹ", "stamp": "~30 km", "hit": True}),
  ("ایک طرف دریا کے کنارے کھیت ہیں، اور دوسری طرف کیرتھر کی بھوری پہاڑیاں۔", "एक तरफ़ दरिया के किनारे खेत हैं, और दूसरी तरफ़ कीरथर की भूरी पहाड़ियाँ।", "green fields by a river with brown hills behind, aerial", 0, {}),
  ("یہاں کے لوگ کھیتی باڑی اور مچھلی کے شکار سے روزی کماتے ہیں۔", "यहाँ के लोग खेती बाड़ी और मछली के शिकार से रोज़ी कमाते हैं।", "fisherman seen from far on a small boat on a river", 1, {}),
 ]),
 ("خدا حافظ مانجھند", "emotional", [
  ("ایک قصبہ جس کا پرانا حصہ دریا لے گیا، لیکن جس کی یادیں آج بھی زندہ ہیں۔", "एक क़स्बा जिसका पुराना हिस्सा दरिया ले गया, लेकिन जिसकी यादें आज भी ज़िंदा हैं।", "river at sunset with hills", 0, {}),
  ("یہ تھا مانجھند۔", "यह था मांझंद।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "river road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Dawn, Memories of Manjhand", "https://www.dawn.com/news/1043022/memories-of-manjhand"),
 ("Wikipedia, Manjhand", "https://en.wikipedia.org/wiki/Manjhand"),
 ("CityPopulation.de, Manjhand taluka (1998–2023)", "https://www.citypopulation.de/en/pakistan/sindh/admin/jamshoro/82102__manjhand"),
 ("Wikipedia, Jamshoro District (2004)", "https://en.wikipedia.org/wiki/Jamshoro_District"),
 ("Wikipedia, Sann, Sindh (~30 km from Ranikot)", "https://en.wikipedia.org/wiki/Sann,_Sindh"),
]

build({"title": "Manjhand ki Sair: Darya ki Yaadein | مانجھند کی سیر: دریا کی یادیں",
       "title_ur": "مانجھند کی سیر: دریا کی یادیں", "thumb_ur": "مانجھند", "place": "Manjhand, Pakistan"},
      ['25.92,68.23', 'مانجھند', 'PAK', 'جامشورو@25.43,68.28', 'حیدرآباد@25.39,68.37', 'رنی کوٹ@25.90,67.90'],
      chapters, sources, 'manjhand.json')
