from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کھڈیاں اور کھٹائی", "mystery", [
  ("ایک گلی میں کھڈیوں کی آواز، اور دوسری گلی میں تازہ بسکٹوں کی خوشبو۔", "एक गली में खड्डियों की आवाज़, और दूसरी गली में ताज़ा बिस्कुटों की ख़ुशबू।", "narrow lane with a loom workshop and a bakery, warm light", 0, S),
  ("یہ قصبہ کپڑے اور کھٹائی، دونوں کے لیے مشہور ہے۔", "यह क़स्बा कपड़े और खटाई, दोनों के लिए मशहूर है।", "plate of round crumbly nankhatai biscuits, close up", 0, {"label": "کھٹائی", "hit": True}),
  ("آج ہم چلیں گے جلالپور جٹاں کی سیر پر۔", "आज हम चलेंगे जलालपुर जट्टाँ की सैर पर।", "aerial view of a punjab town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جلالپور جٹاں پنجاب کے ضلع گجرات کا ایک شہر ہے۔", "जलालपुर जट्टाँ पंजाब के ज़िले गुजरात का एक शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں اس کی آبادی تقریباً ایک لاکھ سینتالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में इसकी आबादी तक़रीबन एक लाख सैंतालीस हज़ार थी।", "busy town bazaar with shops, people seen from far", 1, {"stamp": "146,743", "hit": True}),
  ("انیس سو اکاون میں یہ صرف تقریباً اٹھارہ ہزار تھی، اور دو ہزار سترہ میں چھیانوے ہزار۔", "उन्नीस सौ इक्यावन में यह सिर्फ़ तक़रीबन अठारह हज़ार थी, और दो हज़ार सत्रह में छियानवे हज़ार।", "MAP", 0, {"stamp": "1951: 18,138"}),
  ("یعنی صرف چھ سال میں پچاس ہزار کا اضافہ۔", "यानी सिर्फ़ छह साल में पचास हज़ार का इज़ाफ़ा।", "new houses at the edge of a town, aerial", 0, {"stamp": "+50,000"}),
 ]),
 ("پرانی میونسپلٹی", "epic", [
  ("جلالپور جٹاں انیس سو آٹھ میں میونسپلٹی بنا۔", "जलालपुर जट्टाँ उन्नीस सौ आठ में म्युनिसिपैलिटी बना।", "old colonial municipal building with a clock, sepia", 0, {"stamp": "1908", "hit": True}),
  ("ایک ذریعے کے مطابق دو ہزار سولہ میں اسے تحصیل بنانے کا اعلان ہوا۔", "एक ज़रिये के मुताबिक़ दो हज़ार सोलह में इसे तहसील बनाने का ऐलान हुआ।", "MAP", 0, {"stamp": "2016"}),
  ("یہاں ایک فوجی چھاؤنی بھی ہے۔", "यहाँ एक फ़ौजी छावनी भी है।", "cantonment road with trees and neat buildings", 0, {}),
 ]),
 ("کپڑا اور مٹھاس", "upbeat", [
  ("جلالپور جٹاں کپڑے کی گھریلو صنعت کے لیے مشہور ہے۔", "जलालपुर जट्टाँ कपड़े की घरेलू सनअत के लिए मशहूर है।", "cloth being woven on a power loom, close up", 0, {"hit": True}),
  ("یہاں کے بنے ہوئے اونی اور سوتی کپڑے ملک کے دوسرے شہروں تک جاتے ہیں۔", "यहाँ के बने हुए ऊनी और सूती कपड़े मुल्क के दूसरे शहरों तक जाते हैं।", "folded wool and cotton fabric in a shop", 0, {}),
  ("اور یہاں کی کھٹائی، یعنی خستہ بسکٹ، بھی بہت مشہور ہے۔", "और यहाँ की खटाई, यानी ख़स्ता बिस्कुट, भी बहुत मशहूर है।", "baker seen from behind taking biscuits out of an oven", 1, {}),
 ]),
 ("خدا حافظ جلالپور جٹاں", "emotional", [
  ("ایک شہر جہاں کھڈیوں کی آواز اور کھٹائی کی خوشبو ساتھ ساتھ چلتی ہیں۔", "एक शहर जहाँ खड्डियों की आवाज़ और खटाई की ख़ुशबू साथ साथ चलती हैं।", "town lane at sunset", 0, {}),
  ("یہ تھا جلالپور جٹاں۔", "यह था जलालपुर जट्टाँ।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jalalpur Jattan (2023: 146,743; textile cottage industry; Khatai; 1908)", "https://en.wikipedia.org/wiki/Jalalpur_Jattan"),
 ("CityPopulation.de, Jalalpur Jattan (1951–2023)", "https://citypopulation.de/en/pakistan/punjab/gujrat/7090110__jalālpur_jattān/"),
 ("Wikipedia, Jalalpur Jattan Tehsil", "https://en.wikipedia.org/wiki/Jalalpur_Jattan_Tehsil"),
 ("GlobalSecurity, Jalal Pur Jattan cantonment", "https://www.globalsecurity.org/military/world/pakistan/cantt-jpj.htm"),
]

build({"title": "Jalalpur Jattan ki Sair: Khaddiyan aur Khatai | جلالپور جٹاں کی سیر: کھڈیاں اور کھٹائی",
       "title_ur": "جلالپور جٹاں کی سیر: کھڈیاں اور کھٹائی", "thumb_ur": "جلالپور جٹاں", "place": "Jalalpur Jattan, Pakistan"},
      ['32.64,74.21', 'جلالپور جٹاں', 'PAK', 'گجرات@32.57,74.08', 'سیالکوٹ@32.49,74.53', 'وزیرآباد@32.44,74.12'],
      chapters, sources, 'jalalpurjattan.json')
