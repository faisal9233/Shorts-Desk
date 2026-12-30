from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("بجلی کا شہر", "mystery", [
  ("کھیتوں کے بیچ اونچی چمنیاں، ٹربائنوں کی گونج، اور دور تک جاتے بجلی کے تار۔", "खेतों के बीच ऊँची चिमनियाँ, टर्बाइनों की गूँज, और दूर तक जाते बिजली के तार।", "large power plant with chimneys among green fields, morning", 0, S),
  ("یہ پاکستان کے بڑے بجلی گھروں میں سے ایک ہے۔", "यह पाकिस्तान के बड़े बिजली घरों में से एक है।", "high voltage transmission towers stretching into the distance", 0, {"hit": True}),
  ("آج ہم چلیں گے کوٹ ادو کی سیر پر۔", "आज हम चलेंगे कोट अद्दू की सैर पर।", "aerial view of a town near a river and a power plant, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کوٹ ادو جنوبی پنجاب میں دریائے سندھ کے قریب ہے، اور اب ضلع کوٹ ادو کا صدر مقام ہے۔", "कोट अद्दू दक्षिणी पंजाब में दरियाए सिंध के क़रीब है, और अब ज़िला कोट अद्दू का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ بیالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख बयालीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "142,161", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً چودہ لاکھ ستاسی ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन चौदह लाख सत्तासी हज़ार।", "villages among fields, aerial", 0, {"stamp": "1,486,758"}),
  ("یاد رہے، مظفرگڑھ کی سیر ہم پہلے کر چکے ہیں۔ کوٹ ادو پہلے اسی ضلع کا حصہ تھا۔", "याद रहे, मुज़फ़्फ़रगढ़ की सैर हम पहले कर चुके हैं। कोट अद्दू पहले इसी ज़िले का हिस्सा था।", "MAP", 0, {}),
 ]),
 ("کوٹ ادو پاور پلانٹ", "epic", [
  ("واپڈا نے یہاں انیس سو پچاسی سے انیس سو چھیانوے کے بیچ پانچ مرحلوں میں ایک بڑا بجلی گھر بنایا۔", "वापडा ने यहाँ उन्नीस सौ पचासी से उन्नीस सौ छियानवे के बीच पाँच मरहलों में एक बड़ा बिजली घर बनाया।", "power plant under construction, sepia", 0, {"stamp": "1985–1996", "hit": True}),
  ("اس کی صلاحیت تقریباً سولہ سو میگاواٹ ہے، اور اس میں پندرہ یونٹ ہیں۔", "इसकी सलाहियत तक़रीबन सोलह सौ मेगावाट है, और इसमें पंद्रह यूनिट हैं।", "rows of gas turbines inside a power hall", 0, {"stamp": "~1,600 MW"}),
  ("انیس سو چھیانوے میں اسے نجکاری کے تحت ایک کمپنی کے حوالے کیا گیا، جو کیپکو کہلاتی ہے۔", "उन्नीस सौ छियानवे में इसे निजकारी के तहत एक कंपनी के हवाले किया गया, जो केपको कहलाती है।", "corporate building with a logo-free sign", 0, {"label": "KAPCO", "stamp": "1996"}),
 ]),
 ("دریا اور کھیت", "upbeat", [
  ("بجلی گھر کے علاوہ کوٹ ادو کھیتوں کا علاقہ ہے۔", "बिजली घर के अलावा कोट अद्दू खेतों का इलाक़ा है।", "cotton and wheat fields near a river, aerial", 0, {"hit": True}),
  ("دریائے سندھ کے کنارے کی زمین پر کپاس، گندم اور گنا اگتا ہے۔", "दरियाए सिंध के किनारे की ज़मीन पर कपास, गेहूँ और गन्ना उगता है।", "farmers seen from far picking cotton", 1, {}),
  ("شہر آس پاس کے گاؤں کا بازار اور ایک ریلوے جنکشن بھی ہے۔", "शहर आस पास के गाँव का बाज़ार और एक रेलवे जंक्शन भी है।", "railway junction with tracks branching", 0, {}),
 ]),
 ("خدا حافظ کوٹ ادو", "emotional", [
  ("ایک شہر جو کھیتوں کے بیچ سے ملک کے گھروں کو روشنی دیتا ہے۔", "एक शहर जो खेतों के बीच से मुल्क के घरों को रौशनी देता है।", "power plant lights at dusk", 0, {}),
  ("یہ تھا کوٹ ادو۔", "यह था कोट अद्दू।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "river road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kot Addu Power Company (WAPDA 1985–1996; 1996 privatisation)", "https://en.wikipedia.org/wiki/Kot_Addu_Power_Company"),
 ("PPIB, Kot Addu Power Company Limited", "https://ppib.gov.pk/kotaddu.html"),
 ("Wikipedia, Kot Addu (2023: 142,161)", "https://en.wikipedia.org/wiki/Kot_Addu"),
 ("Wikipedia, Kot Addu District (2023: 1,486,758)", "https://en.wikipedia.org/wiki/Kot_Addu_District"),
 ("MC Kot Addu, Brief", "https://mckotaddu.lgpunjab.org.pk/?p=629"),
]

build({"title": "Kot Addu ki Sair: Bijli ka Shehar | کوٹ ادو کی سیر: بجلی کا شہر",
       "title_ur": "کوٹ ادو کی سیر: بجلی کا شہر", "thumb_ur": "کوٹ ادو", "place": "Kot Addu, Pakistan"},
      ['30.47,70.97', 'کوٹ ادو', 'PAK', 'مظفرگڑھ@30.07,71.19', 'لیہ@30.96,70.94', 'ملتان@30.20,71.47'],
      chapters, sources, 'kotaddu.json')
