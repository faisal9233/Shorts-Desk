from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("فوج کا پڑاؤ", "mystery", [
  ("صحرا کے بیچ دو دریا ملتے ہیں، اور ان کے کنارے ایک ہزار سال پرانے محل کے کھنڈر ہیں۔", "सहरा के बीच दो दरिया मिलते हैं, और उनके किनारे एक हज़ार साल पुराने महल के खंडहर हैं।", "two rivers meeting in a desert, green banks", 0, S),
  ("اس شہر کے نام کا مطلب ہے: فوج کا پڑاؤ۔", "इस शहर के नाम का मतलब है: फ़ौज का पड़ाव।", "ancient mud brick palace ruins along a river", 0, {"hit": True}),
  ("آج ہم چلیں گے لشکر گاہ کی سیر پر۔", "आज हम चलेंगे लश्कर गाह की सैर पर।", "aerial view of a desert city by a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("لشکر گاہ افغانستان کے جنوب میں صوبہ ہلمند کا صدر مقام ہے۔", "लश्कर गाह अफ़ग़ानिस्तान के दक्षिण में सूबा हेलमंद का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ دریائے ہلمند اور دریائے ارغنداب کے ملنے کی جگہ پر ہے۔", "यह दरिया-ए-हेलमंद और दरिया-ए-अरग़ंदाब के मिलने की जगह पर है।", "MAP", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "wide street, people seen from behind", 1, {}),
 ]),
 ("غزنوی محل", "epic", [
  ("گیارہویں صدی میں غزنوی بادشاہوں نے دریا کے کنارے یہاں محل بنوائے۔", "ग्यारहवीं सदी में ग़ज़नवी बादशाहों ने दरिया के किनारे यहाँ महल बनवाए।", "long ruined palace walls along a riverbank", 0, {"label": "Lashkari Bazar", "stamp": "11th century", "hit": True}),
  ("پاس ہی قدیم شہر بُست ہے، جس کی ایک بڑی محراب آج بھی کھڑی ہے۔", "पास ही क़दीम शहर बुस्त है, जिसकी एक बड़ी मेहराब आज भी खड़ी है।", "tall ancient brick arch standing alone in a desert", 0, {"label": "Qala-e Bost"}),
 ]),
 ("نیا شہر", "upbeat", [
  ("آج کا شہر انیس سو پچاس کی دہائی میں ہلمند کی نہروں کے ایک بڑے منصوبے کے ساتھ بنا۔", "आज का शहर उन्नीस सौ पचास की दहाई में हेलमंद की नहरों के एक बड़े मंसूबे के साथ बना।", "irrigation canal through green fields in a desert", 0, {"stamp": "1950s", "hit": True}),
  ("اسی لیے اس کی سڑکیں سیدھی اور کھلی ہیں۔", "इसी लिए इसकी सड़कें सीधी और खुली हैं।", "straight wide street lined with trees", 0, {}),
 ]),
 ("خدا حافظ لشکر گاہ", "emotional", [
  ("صحرا، دو دریا، اور ایک ہزار سال پرانی محراب۔", "सहरा, दो दरिया, और एक हज़ार साल पुरानी मेहराब।", "desert river at sunset", 0, {}),
  ("یہ تھا لشکر گاہ۔", "यह था लश्कर गाह।", "desert town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Lashkar Gah (Helmand capital; meaning; rivers; 1950s town)", "https://en.wikipedia.org/wiki/Lashkar_Gah"),
 ("Wikipedia, Lashkari Bazar (Ghaznavid palaces)", "https://en.wikipedia.org/wiki/Lashkari_Bazar"),
 ("Wikipedia, Qala-e Bost (the arch)", "https://en.wikipedia.org/wiki/Qala-e_Bost"),
 ("Wikipedia, Helmand and Arghandab Valley Authority", "https://en.wikipedia.org/wiki/Helmand_and_Arghandab_Valley_Authority"),
]

build({"title": "Lashkar Gah ki Sair: Fauj ka Padao | لشکر گاہ کی سیر: فوج کا پڑاؤ",
       "title_ur": "لشکر گاہ کی سیر: فوج کا پڑاؤ", "thumb_ur": "لشکر گاہ", "place": "Lashkar Gah, Afghanistan"},
      ['31.58,64.36', 'لشکر گاہ', 'AFG', 'قندھار@31.61,65.70', 'بُست@31.50,64.36', 'زرنج@30.96,61.86'],
      chapters, sources, 'lashkargah.json')
