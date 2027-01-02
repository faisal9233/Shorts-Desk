from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ریت میں چنے", "mystery", [
  ("دور تک پھیلی ریت، اور اس ریت میں سبز پودوں کی قطاریں۔", "दूर तक फैली रेत, और इस रेत में सब्ज़ पौधों की क़तारें।", "rows of green chickpea plants growing in sandy desert soil, morning", 0, S),
  ("یہ چنے کے پودے ہیں، جو بارش کے بھروسے اگتے ہیں۔", "यह चने के पौधे हैं, जो बारिश के भरोसे उगते हैं।", "chickpea pods on a plant, close up", 0, {"label": "چنا", "hit": True}),
  ("آج ہم چلیں گے بھکر کی سیر پر۔", "आज हम चलेंगे भक्कर की सैर पर।", "aerial view of a town between a river and desert, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بھکر پنجاب کے ضلع بھکر کا صدر مقام ہے، تھل کے صحرا اور دریائے سندھ کے بیچ۔", "भक्कर पंजाब के ज़िले भक्कर का सदर मक़ाम है, थल के सहरा और दरियाए सिंध के बीच।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ بتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख बत्तीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "131,658", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً انیس لاکھ ستاون ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन उन्नीस लाख सत्तावन हज़ार।", "villages in sandy land with green patches, aerial", 0, {"stamp": "1,957,470"}),
  ("انیس سو بیاسی میں اسے میانوالی سے الگ کر کے نیا ضلع بنایا گیا۔", "उन्नीस सौ बयासी में इसे मियाँवाली से अलग कर के नया ज़िला बनाया गया।", "MAP", 0, {"stamp": "1982"}),
  ("یہاں کے تقریباً اناسی فیصد لوگوں کی پہلی زبان سرائیکی ہے۔", "यहाँ के तक़रीबन उनासी फ़ीसद लोगों की पहली ज़बान सराइकी है।", "men seen from far talking at a village tea stall", 1, {"stamp": "~79%", "label": "سرائیکی"}),
 ]),
 ("بکھر خان کا شہر", "epic", [
  ("ایک ذریعے کے مطابق یہ شہر شاید پندرہویں صدی کے آخر میں بسا، اور اس کا نام بکھر خان سے نکلا۔", "एक ज़रिये के मुताबिक़ यह शहर शायद पंद्रहवीं सदी के आख़िर में बसा, और इसका नाम बखर ख़ान से निकला।", "early settlers seen from far building mud houses near a river, painting style", 0, {"hit": True}),
  ("کہا جاتا ہے کہ اسے دریا کے پار سے آنے والے لوگوں نے آباد کیا۔", "कहा जाता है कि इसे दरिया के पार से आने वाले लोगों ने आबाद किया।", "people seen from far crossing a river by boat, painting style", 1, {}),
  ("مغل دور میں ہمایوں نے اسے خان خاناں کی گورنری میں دیا۔", "मुग़ल दौर में हुमायूँ ने इसे ख़ान ख़ानाँ की गवर्नरी में दिया।", "mughal court seen from far, painting style", 0, {}),
  ("یاد رہے، اسی تھل کے لیہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी थल के लैया की सैर हम पहले कर चुके हैं।", "sand dunes with sparse bushes", 0, {}),
 ]),
 ("تھل کی دالیں", "upbeat", [
  ("بھکر تھل کے صحرا اور یہاں اگنے والے چنے اور مونگ کے لیے مشہور ہے۔", "भक्कर थल के सहरा और यहाँ उगने वाले चने और मूँग के लिए मशहूर है।", "heaps of chickpeas and mung beans in a market", 0, {"label": "چنا · مونگ", "hit": True}),
  ("لیکن ڈان کے مطابق پچھلے کچھ برسوں میں بے ترتیب بارشوں کی وجہ سے چنے کی پیداوار کو بہت نقصان ہوا ہے۔", "लेकिन डॉन के मुताबिक़ पिछले कुछ बरसों में बेतरतीब बारिशों की वजह से चने की पैदावार को बहुत नुक़सान हुआ है।", "dry cracked sandy field with wilted plants", 0, {}),
  ("یہاں کے کسانوں کے لیے بارش ہی سب کچھ ہے۔", "यहाँ के किसानों के लिए बारिश ही सब कुछ है।", "farmer seen from far looking at clouds over a sandy field", 1, {}),
 ]),
 ("خدا حافظ بھکر", "emotional", [
  ("ایک شہر جہاں ریت اور بارش مل کر کسانوں کی قسمت لکھتے ہیں۔", "एक शहर जहाँ रेत और बारिश मिल कर किसानों की क़िस्मत लिखते हैं।", "desert at sunset with green crops", 0, {}),
  ("یہ تھا بھکر۔", "यह था भक्कर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Bhakkar (founding; Bakhar Khan; 2023: 131,658)", "https://en.wikipedia.org/wiki/Bhakkar"),
 ("Wikipedia, Bhakkar District (1982; 2023: 1,957,470; Saraiki)", "https://en.wikipedia.org/wiki/Bhakkar_District"),
 ("Dawn, Bhakkar chickpea growers and climate", "https://dawn.com/news/1623034"),
 ("Bhakkar District Government, Our History", "https://bhakkar.punjab.gov.pk/node/65"),
 ("CityPopulation.de, Bhakkar", "https://citypopulation.de/en/pakistan/punjab/bhakkar/7040304__bhakkar"),
]

build({"title": "Bhakkar ki Sair: Thal ke Chane | بھکر کی سیر: تھل کے چنے",
       "title_ur": "بھکر کی سیر: تھل کے چنے", "thumb_ur": "بھکر", "place": "Bhakkar, Pakistan"},
      ['31.63,71.06', 'بھکر', 'PAK', 'لیہ@30.96,70.94', 'میانوالی@32.58,71.54', 'خوشاب@32.30,72.35'],
      chapters, sources, 'bhakkar.json')
