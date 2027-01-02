from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دیودار کے بیچ ایک جھیل", "mystery", [
  ("دیودار کے اونچے درخت، ٹھنڈی ہوا، اور بیچ میں ایک خاموش جھیل جس میں پہاڑوں کا عکس۔", "देवदार के ऊँचे दरख़्त, ठंडी हवा, और बीच में एक ख़ामोश झील जिसमें पहाड़ों का अक्स।", "calm lake surrounded by tall pine trees, morning mist", 0, S),
  ("یہ جھیل ایک پہاڑی شہر سے کچھ ہی دور ہے۔", "यह झील एक पहाड़ी शहर से कुछ ही दूर है।", "mountain town on a green plateau", 0, {"hit": True}),
  ("آج ہم چلیں گے راولا کوٹ کی سیر پر۔", "आज हम चलेंगे रावलाकोट की सैर पर।", "aerial view of a town in a green mountain valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("راولا کوٹ آزاد کشمیر کے ضلع پونچھ کا صدر مقام ہے، پیر پنجال کے پہاڑی سلسلے میں۔", "रावलाकोट आज़ाद कश्मीर के ज़िले पुंछ का सदर मक़ाम है, पीर पंजाल के पहाड़ी सिलसिले में।", "MAP", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں شہر کی آبادی تقریباً چھپن ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में शहर की आबादी तक़रीबन छप्पन हज़ार थी।", "busy hill town bazaar, people seen from far", 1, {"stamp": "2017: 56,006", "hit": True}),
  ("اور اسی سال پورے ضلع پونچھ کی آبادی تقریباً پانچ لاکھ تھی۔", "और उसी साल पूरे ज़िले पुंछ की आबादी तक़रीबन पाँच लाख थी।", "villages on green hillsides, aerial", 0, {"stamp": "500,571"}),
 ]),
 ("بنجوسہ جھیل", "upbeat", [
  ("شہر سے تقریباً اٹھارہ بیس کلومیٹر دور بنجوسہ جھیل ہے۔ یہ ایک مصنوعی جھیل ہے، تقریباً انیس سو اکیاسی میٹر کی بلندی پر۔", "शहर से तक़रीबन अठारह बीस किलोमीटर दूर बंजोसा झील है। यह एक मसनूई झील है, तक़रीबन उन्नीस सौ इक्यासी मीटर की बुलंदी पर।", "lake with small boats among pine forest", 0, {"label": "Banjosa Lake", "stamp": "1,981 m", "hit": True}),
  ("گرمیوں میں یہاں سیاح کشتی چلانے اور ٹھنڈی ہوا کے لیے آتے ہیں۔", "गर्मियों में यहाँ सय्याह कश्ती चलाने और ठंडी हवा के लिए आते हैं।", "tourists seen from far walking along a lakeside path", 1, {}),
 ]),
 ("تولی پیر", "epic", [
  ("راولا کوٹ سے کچھ اوپر تولی پیر کی چوٹی ہے، تقریباً نو ہزار فٹ اونچی۔", "रावलाकोट से कुछ ऊपर तोली पीर की चोटी है, तक़रीबन नौ हज़ार फ़ुट ऊँची।", "grassy mountain top above the clouds", 0, {"label": "Toli Pir", "stamp": "~9,000 ft", "hit": True}),
  ("یہاں سے عباس پور، باغ اور دریائے پونچھ کا نظارہ ہوتا ہے۔", "यहाँ से अब्बासपुर, बाग़ और दरियाए पुंछ का नज़ारा होता है।", "view of valleys and a winding river from a high meadow", 0, {}),
  ("یاد رہے، مظفرآباد کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, मुज़फ़्फ़राबाद की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ راولا کوٹ", "emotional", [
  ("ایک پہاڑی شہر، جو جھیلوں اور چوٹیوں سے گھرا ہے۔", "एक पहाड़ी शहर, जो झीलों और चोटियों से घिरा है।", "mountains at sunset over a valley", 0, {}),
  ("یہ تھا راولا کوٹ۔", "यह था रावलाकोट।", "hill town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Rawalakot (Poonch capital; Pir Panjal; 2017: 56,006)", "https://en.wikipedia.org/wiki/Rawalakot"),
 ("Wikipedia, Poonch District, Pakistan (2017: 500,571)", "https://en.wikipedia.org/wiki/Poonch_District,_Pakistan"),
 ("Wikipedia, Banjosa Lake (artificial; 1,981 m)", "https://en.wikipedia.org/wiki/Banjosa_Lake,_Rawalakot"),
 ("Wikipedia, Tolipir (elevation; views)", "https://en.wikipedia.org/wiki/Tolipir"),
]

build({"title": "Rawalakot ki Sair: Deodar ke Beech Ek Jheel | راولا کوٹ کی سیر: دیودار کے بیچ ایک جھیل",
       "title_ur": "راولا کوٹ کی سیر: دیودار کے بیچ ایک جھیل", "thumb_ur": "راولا کوٹ", "place": "Rawalakot, Pakistan"},
      ['33.86,73.76', 'راولا کوٹ', 'PAK', 'مظفرآباد@34.37,73.47', 'باغ@33.98,73.78', 'تولی پیر@33.90,73.90'],
      chapters, sources, 'rawalakot.json')
