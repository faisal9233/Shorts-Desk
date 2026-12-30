from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("گنا، آم اور کیلا", "mystery", [
  ("سندھ کے بیچوں بیچ، ہرے کھیتوں اور باغوں کا ایک علاقہ۔", "सिंध के बीचों बीच, हरे खेतों और बाग़ों का एक इलाक़ा।", "sugarcane fields and mango orchards, morning", 0, S),
  ("یہاں کی مٹی گنا، آم اور کیلا اگاتی ہے۔", "यहाँ की मिट्टी गन्ना, आम और केला उगाती है।", "banana plants with bunches, close up", 0, {"hit": True}),
  ("آج ہم چلیں گے سکرنڈ کی سیر پر۔", "आज हम चलेंगे सकरंड की सैर पर।", "aerial view of a town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("سکرنڈ سندھ کے ضلع شہید بینظیر آباد کا ایک قصبہ اور تعلقہ ہے، نواب شاہ شہر سے تقریباً اٹھارہ کلومیٹر دور۔", "सकरंड सिंध के ज़िले शहीद बेनज़ीराबाद का एक क़स्बा और तअल्लुक़ा है, नवाबशाह शहर से तक़रीबन अठारह किलोमीटर दूर।", "MAP", 0, {"stamp": "~18 km"}),
  ("ایک ذریعے کے مطابق دو ہزار تئیس میں قصبے کی آبادی تقریباً بہتر ہزار تھی۔", "एक ज़रिये के मुताबिक़ दो हज़ार तेईस में क़स्बे की आबादी तक़रीबन बहत्तर हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "~72,040", "hit": True}),
  ("اور پورے تعلقے کی آبادی تقریباً چار لاکھ اٹھائیس ہزار۔", "और पूरे तअल्लुक़े की आबादी तक़रीबन चार लाख अट्ठाईस हज़ार।", "villages among fields, aerial", 0, {"stamp": "427,669"}),
 ]),
 ("تاریخ", "epic", [
  ("ایک ذریعے کے مطابق انگریز حکومت نے اٹھارہ سو اٹھاون میں یہ تعلقہ قائم کیا۔", "एक ज़रिये के मुताबिक़ अंग्रेज़ हुकूमत ने अठारह सौ अट्ठावन में यह तअल्लुक़ा क़ायम किया।", "colonial revenue office, sepia", 0, {"stamp": "1858", "hit": True}),
  ("یکم نومبر انیس سو بارہ کو جب نواب شاہ ضلع بنا، تو سکرنڈ اس میں شامل ہوا۔", "यकुम नवंबर उन्नीस सौ बारह को जब नवाबशाह ज़िला बना, तो सकरंड उसमें शामिल हुआ।", "MAP", 0, {"stamp": "1 Nov 1912"}),
  ("کہا جاتا ہے کہ پہلے یہ نواب شاہ کا ایک سب ڈویژن ہیڈکوارٹر بھی تھا۔", "कहा जाता है कि पहले यह नवाबशाह का एक सब डिवीज़न हेडक्वार्टर भी था।", "old government building, sepia", 0, {}),
 ]),
 ("کھیتی اور مویشی", "upbeat", [
  ("یہ علاقہ کھیتی باڑی کا مرکز ہے، اور ایک ذریعے کے مطابق یہاں ضلع کی سب سے بڑی مویشی منڈی لگتی ہے۔", "यह इलाक़ा खेती बाड़ी का मरकज़ है, और एक ज़रिये के मुताबिक़ यहाँ ज़िले की सबसे बड़ी मवेशी मंडी लगती है।", "cattle market with cows and buffaloes, people seen from far", 1, {"hit": True}),
  ("یہاں کسانوں کی تربیت کے لیے ایک زرعی تربیتی ادارہ بھی ہے۔", "यहाँ किसानों की तरबियत के लिए एक ज़रई तरबियती इदारा भी है।", "agricultural training farm with demonstration plots", 0, {"label": "Agricultural Training Institute"}),
  ("یاد رہے، اسی علاقے کے مورو کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी इलाक़े के मोरो की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ سکرنڈ", "emotional", [
  ("ایک قصبہ جس کی مٹی میٹھی ہے، گنے کی طرح۔", "एक क़स्बा जिसकी मिट्टी मीठी है, गन्ने की तरह।", "sugarcane field at sunset", 0, {}),
  ("یہ تھا سکرنڈ۔", "यह था सकरंड।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Sakrand Taluka (18 km from Nawabshah; 1858; 1912; crops; cattle market)", "https://en.wikipedia.org/wiki/Sakrand_Taluka"),
 ("CityPopulation.de, Sakrand taluka (2023: 427,669)", "https://citypopulation.de/en/pakistan/sindh/admin/shaheed_benazir_abad/81504__sakrand"),
 ("CityPopulation.de, Sakrand town", "https://www.citypopulation.de/en/pakistan/sindh/shaheed_benazir_abad/8150403__sakrand/"),
]

build({"title": "Sakrand ki Sair: Ganna, Aam aur Kela | سکرنڈ کی سیر: گنا، آم اور کیلا",
       "title_ur": "سکرنڈ کی سیر: گنا، آم اور کیلا", "thumb_ur": "سکرنڈ", "place": "Sakrand, Pakistan"},
      ['26.14,68.27', 'سکرنڈ', 'PAK', 'نواب شاہ@26.24,68.41', 'مورو@26.66,68.00', 'حیدرآباد@25.40,68.37'],
      chapters, sources, 'sakrand.json')
