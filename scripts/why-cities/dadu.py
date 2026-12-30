from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("آگ اور برف", "mystery", [
  ("مئی دو ہزار چھبیس۔ ایک شہر میں پارہ اکیاون اعشاریہ پانچ ڈگری تک پہنچ گیا، اور دس سال پرانا ریکارڈ ٹوٹ گیا۔", "मई दो हज़ार छब्बीस। एक शहर में पारा इक्यावन दशमलव पाँच डिग्री तक पहुँच गया, और दस साल पुराना रिकॉर्ड टूट गया।", "thermometer at extreme temperature under a blazing sun, close up", 0, {**S, "stamp": "51.5°C"}),
  ("مگر اسی ضلع کے پہاڑوں پر سردیوں میں کبھی کبھی برف بھی گرتی ہے۔", "मगर इसी ज़िले के पहाड़ों पर सर्दियों में कभी कभी बर्फ़ भी गिरती है।", "light snow on a rocky mountain top with a lone tree", 0, {"hit": True}),
  ("آج ہم چلیں گے دادو کی سیر پر۔", "आज हम चलेंगे दादू की सैर पर।", "aerial view of a city in flat land with mountains far away, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("دادو سندھ میں دریائے سندھ کے مغربی کنارے کے قریب، ضلع دادو کا صدر مقام ہے۔", "दादू सिंध में दरियाए सिंध के मग़रिबी किनारे के क़रीब, ज़िला दादू का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ اٹھاسی ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख अठासी हज़ार थी।", "busy town bazaar with shops, people seen from far", 1, {"stamp": "188,317", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً سترہ لاکھ بیالیس ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन सत्रह लाख बयालीस हज़ार।", "villages and fields between a river and mountains, aerial", 0, {"stamp": "1,742,307"}),
  ("ضلع کے مغرب میں کھیرتھر کے پہاڑ ہیں، جو سندھ اور بلوچستان کے بیچ دیوار کی طرح کھڑے ہیں۔", "ज़िले के मग़रिब में खीरथर के पहाड़ हैं, जो सिंध और बलूचिस्तान के बीच दीवार की तरह खड़े हैं।", "long brown mountain range rising from a flat plain", 0, {"label": "کھیرتھر"}),
 ]),
 ("گرمی کا ریکارڈ", "sad", [
  ("دادو کا شمار پاکستان کے سب سے گرم شہروں میں ہوتا ہے۔", "दादू का शुमार पाकिस्तान के सबसे गर्म शहरों में होता है।", "heat haze over an empty road at noon", 0, {"hit": True}),
  ("محکمہ موسمیات کے مطابق مئی دو ہزار چھبیس میں یہاں اکیاون اعشاریہ پانچ ڈگری درجہ حرارت ریکارڈ ہوا۔", "महकमा ए मौसमियात के मुताबिक़ मई दो हज़ार छब्बीस में यहाँ इक्यावन दशमलव पाँच डिग्री दर्जा ए हरारत रिकॉर्ड हुआ।", "weather station instruments in harsh sunlight", 0, {"stamp": "05.2026: 51.5°C"}),
  ("اس سے پہلے کا ریکارڈ اٹھارہ مئی دو ہزار سولہ کا تھا، اکیاون اعشاریہ چار ڈگری۔", "इससे पहले का रिकॉर्ड अठारह मई दो हज़ार सोलह का था, इक्यावन दशमलव चार डिग्री।", "MAP", 0, {"stamp": "2016: 51.4°C"}),
 ]),
 ("دو ہزار بائیس کا سیلاب", "sad", [
  ("دو ہزار بائیس کے بڑے سیلاب میں دادو شہر چاروں طرف سے پانی میں گھر گیا۔", "दो हज़ार बाईस के बड़े सैलाब में दादू शहर चारों तरफ़ से पानी में घिर गया।", "town surrounded by floodwater, aerial", 0, {"stamp": "2022", "hit": True}),
  ("ایک طرف دریائے سندھ تھا، اور دوسری طرف منچھر جھیل، جو پاکستان کی سب سے بڑی میٹھے پانی کی جھیل ہے۔", "एक तरफ़ दरियाए सिंध था, और दूसरी तरफ़ मंछर झील, जो पाकिस्तान की सबसे बड़ी मीठे पानी की झील है।", "huge lake overflowing into farmland, aerial", 0, {"label": "منچھر"}),
  ("منچھر جھیل بھر کر بہنے لگی، اور اس کے پشتوں میں کٹ لگانے پڑے۔", "मंछर झील भर कर बहने लगी, और इसके पुश्तों में कट लगाने पड़े।", "water rushing through a breach in an earthen embankment", 0, {}),
  ("میہڑ کے آس پاس کئی ہفتے بعد بھی دس سے بارہ فٹ پانی کھڑا تھا۔", "मेहड़ के आस पास कई हफ़्ते बाद भी दस से बारह फ़ुट पानी खड़ा था।", "villagers seen from far on a raised road surrounded by flood water", 1, {"stamp": "10–12 ft"}),
 ]),
 ("سندھ کا مری", "upbeat", [
  ("دادو شہر سے تقریباً چورانوے کلومیٹر شمال مغرب میں، کھیرتھر کے پہاڑوں پر گورکھ ہل ہے۔", "दादू शहर से तक़रीबन चौरानवे किलोमीटर उत्तर पच्छिम में, खीरथर के पहाड़ों पर गोरख हिल है।", "winding mountain road up to a plateau with clouds", 0, {"label": "گورکھ ہل", "stamp": "~94 km", "hit": True}),
  ("اسے سندھ کا مری کہا جاتا ہے۔ یہ پانچ ہزار فٹ سے زیادہ اونچا ہے، اور گرمیوں میں بھی یہاں ٹھنڈک ہوتی ہے۔", "इसे सिंध का मरी कहा जाता है। यह पाँच हज़ार फ़ुट से ज़्यादा ऊँचा है, और गर्मियों में भी यहाँ ठंडक होती है।", "cool mountain plateau with mist at sunrise", 0, {"label": "سندھ کا مری"}),
  ("یہ پہاڑ سندھ اور بلوچستان کی سرحد پر ہے، اور یہاں سے دور تک پھیلے میدان نظر آتے ہیں۔", "यह पहाड़ सिंध और बलूचिस्तान की सरहद पर है, और यहाँ से दूर तक फैले मैदान नज़र आते हैं।", "view from a mountain edge over endless plains below", 0, {}),
  ("سندھ حکومت دادو سے گورکھ ہل تک نئی سڑک بنا رہی ہے، تاکہ سیاح آسانی سے پہنچ سکیں۔", "सिंध हुकूमत दादू से गोरख हिल तक नई सड़क बना रही है, ताकि सय्याह आसानी से पहुँच सकें।", "new mountain road with hairpin bends", 0, {}),
 ]),
 ("خدا حافظ دادو", "emotional", [
  ("ایک شہر جو گرمی کے ریکارڈ بھی توڑتا ہے، سیلاب بھی جھیلتا ہے، اور جس کے پہاڑوں پر برف بھی گرتی ہے۔", "एक शहर जो गर्मी के रिकॉर्ड भी तोड़ता है, सैलाब भी झेलता है, और जिसके पहाड़ों पर बर्फ़ भी गिरती है।", "sunset over a plain with mountains behind", 0, {}),
  ("یہ تھا دادو۔", "यह था दादू।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road toward mountains at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Dadu, Sindh (2023: 188,317)", "https://en.wikipedia.org/wiki/Dadu,_Sindh"),
 ("Wikipedia, Dadu District (2023: 1,742,307)", "https://en.wikipedia.org/wiki/Dadu_District"),
 ("Dawn, Dadu sets new maximum temperature record as mercury climbs to 51.5C", "https://www.dawn.com/news/2003568"),
 ("NASA Earth Observatory, Lake Manchar is overflowing", "https://science.nasa.gov/earth/earth-observatory/lake-manchar-is-overflowing-150306/"),
 ("Dawn, Parts of Dadu's Mehar submerged in 10-12ft of floodwater", "https://www.dawn.com/news/1710067"),
 ("Wikipedia, Gorakh Hill (~94 km NW of Dadu; new road)", "https://en.wikipedia.org/wiki/Gorakh_Hill"),
 ("Dawn, The 'Murree' of Sindh: the magical Gorakh Hills", "https://www.dawn.com/news/1237814"),
]

build({"title": "Dadu ki Sair: Garmi, Pani aur Pahar | دادو کی سیر: گرمی، پانی اور پہاڑ",
       "title_ur": "دادو کی سیر: گرمی، پانی اور پہاڑ", "thumb_ur": "دادو: 51.5°C", "place": "Dadu, Pakistan"},
      ['26.73,67.78', 'دادو', 'PAK', 'گورکھ ہل@26.86,67.14', 'منچھر@26.42,67.67', 'لاڑکانہ@27.56,68.21'],
      chapters, sources, 'dadu.json')
