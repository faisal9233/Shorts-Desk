from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کنول کا شہر", "mystery", [
  ("کھیتوں کے بیچ مٹی کا ایک اونچا ٹیلا ہے۔ پہلی نظر میں عام سا۔", "खेतों के बीच मिट्टी का एक ऊँचा टीला है। पहली नज़र में आम सा।", "large earthen archaeological mound among green fields, morning mist", 0, S),
  ("لیکن اس کی تہوں میں تقریباً پچاس سے زیادہ ادوار کی بستیاں دبی ہیں۔", "लेकिन इसकी तहों में तक़रीबन पचास से ज़्यादा अदवार की बस्तियाँ दबी हैं।", "excavation trench showing many soil layers, close up", 0, {"stamp": "52 layers", "hit": True}),
  ("یہ کبھی گندھارا کا دارالحکومت تھا۔", "यह कभी गंधारा का दारुल हुकूमत था।", "ancient gandhara city reconstruction, painting style", 0, {}),
  ("آج ہم چلیں گے چارسدہ کی سیر پر۔", "आज हम चलेंगे चारसद्दा की सैर पर।", "aerial view of a town among green fields and rivers, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چارسدہ خیبر پختونخوا میں پشاور کے شمال مشرق میں، ضلع چارسدہ کا صدر مقام ہے۔", "चारसद्दा ख़ैबर पख़्तूनख़्वा में पेशावर के शुमाल मशरिक़ में, ज़िला चारसद्दा का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ بیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख बीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "120,170", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً اٹھارہ لاکھ چھتیس ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन अठारह लाख छत्तीस हज़ार।", "villages among green fields, aerial", 0, {"stamp": "1,835,504"}),
  ("یہاں تقریباً سب لوگ پشتو بولتے ہیں۔", "यहाँ तक़रीबन सब लोग पश्तो बोलते हैं।", "men seen from far talking in a village hujra", 1, {"stamp": "99.7%", "label": "پشتو"}),
  ("یاد رہے، اسی علاقے کے تور ڈھیر کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी इलाक़े के तोर ढेर की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("پشکلاوتی", "epic", [
  ("چارسدہ کا پرانا نام پشکلاوتی تھا، جس کا مطلب بتایا جاتا ہے کنول کا شہر۔", "चारसद्दा का पुराना नाम पुष्कलावती था, जिसका मतलब बताया जाता है कमल का शहर।", "lotus flowers on a pond, close up", 0, {"label": "پشکلاوتی", "hit": True}),
  ("یہ تقریباً ڈھائی ہزار سال پہلے سے لے کر تقریباً اٹھارہ سو سال پہلے تک گندھارا کا دارالحکومت رہا۔", "यह तक़रीबन ढाई हज़ार साल पहले से ले कर तक़रीबन अठारह सौ साल पहले तक गंधारा का दारुल हुकूमत रहा।", "MAP", 0, {"stamp": "~2,500 سال"}),
  ("یہاں کے بالا حصار ٹیلے پر سب سے پرانی بستی کے آثار تقریباً تین ہزار سال سے بھی پرانے ہیں۔", "यहाँ के बाला हिसार टीले पर सबसे पुरानी बस्ती के आसार तक़रीबन तीन हज़ार साल से भी पुराने हैं।", "archaeologists seen from far working on a mound", 1, {"label": "بالا حصار"}),
  ("کھدائی میں باون ثقافتی تہیں ملیں، جو ہزاروں سال سے لے کر سولہویں صدی تک کی ہیں۔", "खुदाई में बावन सक़ाफ़ती तहें मिलीं, जो हज़ारों साल से ले कर सोलहवीं सदी तक की हैं।", "pottery shards and old coins in a tray, close up", 0, {"stamp": "52"}),
 ]),
 ("چارسدہ کی چپل", "upbeat", [
  ("آج چارسدہ اپنی چمڑے کی چپل کے لیے پورے ملک میں مشہور ہے۔", "आज चारसद्दा अपनी चमड़े की चप्पल के लिए पूरे मुल्क में मशहूर है।", "handmade leather sandals on display, close up", 0, {"label": "چارسدہ چپل", "hit": True}),
  ("چھوٹے چھوٹے کارخانوں میں کاریگر ہاتھ سے چپلیں سیتے ہیں۔", "छोटे छोटे कारख़ानों में कारीगर हाथ से चप्पलें सीते हैं।", "craftsman seen from behind stitching a leather sandal", 1, {}),
  ("عید سے پہلے یہاں کے بازاروں میں چپل خریدنے والوں کا رش لگ جاتا ہے۔", "ईद से पहले यहाँ के बाज़ारों में चप्पल ख़रीदने वालों का रश लग जाता है।", "busy footwear market before a festival, people seen from far", 1, {}),
  ("دریاؤں سے سیراب زمین پر گنا اور گندم بھی خوب اگتی ہے۔", "दरियाओं से सैराब ज़मीन पर गन्ना और गेहूँ भी ख़ूब उगती है।", "sugarcane field near a river", 0, {}),
 ]),
 ("خدا حافظ چارسدہ", "emotional", [
  ("ایک شہر جو کبھی گندھارا کا دارالحکومت تھا، اور آج اپنی چپل سے پہچانا جاتا ہے۔", "एक शहर जो कभी गंधारा का दारुल हुकूमत था, और आज अपनी चप्पल से पहचाना जाता है।", "ancient mound at sunset", 0, {}),
  ("یہ تھا چارسدہ۔", "यह था चारसद्दा।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Pushkalavati (Gandhara capital; Bala Hisar; 52 layers)", "https://en.wikipedia.org/wiki/Pushkalavati"),
 ("University of Cambridge, Bala Hisar Charsadda project", "https://www.arch.cam.ac.uk/research/projects/balar-hisar"),
 ("Wikipedia, Charsadda (2023: 120,170)", "https://en.wikipedia.org/wiki/Charsadda"),
 ("Wikipedia, Charsadda District (2023: 1,835,504; Pashto)", "https://en.wikipedia.org/wiki/Charsadda_District,_Pakistan"),
 ("Daily Times, Charsadda chappal attracts Eid shoppers", "https://dailytimes.com.pk/927483/charssadda-chappal-attracts-eid-shoppers-in-droves"),
]

build({"title": "Charsadda ki Sair: Gandhara ka Darul Hukumat | چارسدہ کی سیر: گندھارا کا دارالحکومت",
       "title_ur": "چارسدہ کی سیر: گندھارا کا دارالحکومت", "thumb_ur": "چارسدہ: پشکلاوتی", "place": "Charsadda, Pakistan"},
      ['34.15,71.73', 'چارسدہ', 'PAK', 'پشاور@34.01,71.58', 'مردان@34.20,72.04', 'نوشہرہ@34.02,71.98'],
      chapters, sources, 'charsadda.json')
