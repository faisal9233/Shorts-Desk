from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ٹوبہ سے منڈی تک", "mystery", [
  ("کبھی یہاں ایک چھوٹا سا تالاب اور چند گھر تھے۔ لوگ اسے ٹوبہ بدرو والا کہتے تھے۔", "कभी यहाँ एक छोटा सा तालाब और चंद घर थे। लोग इसे टोबा बदरू वाला कहते थे।", "small village pond with mud houses and trees, painting style", 0, {**S, "label": "ٹوبہ بدرو والا"}),
  ("پھر ایک نہر آئی، پھر ریل، اور پھر ایک منڈی۔", "फिर एक नहर आई, फिर रेल, और फिर एक मंडी।", "canal, railway line and grain market, sepia photograph look", 0, {"hit": True}),
  ("آج ہم چلیں گے ہارون آباد کی سیر پر۔", "आज हम चलेंगे हारूनाबाद की सैर पर।", "aerial view of a market town among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ہارون آباد جنوبی پنجاب کے ضلع بہاولنگر کی ایک تحصیل اور شہر ہے۔", "हारूनाबाद दक्षिणी पंजाब के ज़िले बहावलनगर की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ پچاس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख पचास हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "149,679", "hit": True}),
  ("انیس سو اٹھانوے میں یہ تقریباً تریسٹھ ہزار تھی، اور دو ہزار سترہ میں ایک لاکھ آٹھ ہزار۔", "उन्नीस सौ अट्ठानवे में यह तक़रीबन तिरसठ हज़ार थी, और दो हज़ार सत्रह में एक लाख आठ हज़ार।", "MAP", 0, {"stamp": "1998: 62,878"}),
  ("یاد رہے، اسی ضلع کے بہاولنگر اور چشتیاں کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी ज़िले के बहावलनगर और चिश्तियाँ की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("ستلج ویلی پروجیکٹ", "epic", [
  ("انیس سو دس کی دہائی میں ستلج ویلی پروجیکٹ کے تحت یہاں ایک منڈی والا قصبہ بنایا گیا۔", "उन्नीस सौ दस की दहाई में सतलज वैली प्रोजेक्ट के तहत यहाँ एक मंडी वाला क़स्बा बनाया गया।", "planned grain market with straight streets, sepia painting style", 0, {"label": "Sutlej Valley Project", "hit": True}),
  ("انیس سو ستائیس میں فورٹ عباس اور بہاولنگر کو ملانے والی ریلوے لائن یہاں سے گزری۔", "उन्नीस सौ सत्ताईस में फ़ोर्ट अब्बास और बहावलनगर को मिलाने वाली रेलवे लाइन यहाँ से गुज़री।", "small steam train on a branch line, sepia", 0, {"stamp": "1927"}),
  ("بعد میں قصبے کا نام ریاست بہاولپور کے ایک شہزادے کے نام پر ہارون آباد رکھ دیا گیا۔", "बाद में क़स्बे का नाम रियासत बहावलपुर के एक शहज़ादे के नाम पर हारूनाबाद रख दिया गया।", "royal portrait frame on a palace wall, painting style, no face detail", 0, {}),
  ("انیس سو سینتالیس میں بھارت سے آنے والے مہاجرین یہاں آباد ہوئے، اور آبادی تیزی سے بڑھی۔", "उन्नीस सौ सैंतालीस में भारत से आने वाले मुहाजिरीन यहाँ आबाद हुए, और आबादी तेज़ी से बढ़ी।", "refugees seen from far arriving by train, sepia", 1, {"stamp": "1947"}),
 ]),
 ("منڈی کا شہر", "upbeat", [
  ("آج ہارون آباد اناج اور فصلوں کی ایک بڑی منڈی ہے۔", "आज हारूनाबाद अनाज और फ़सलों की एक बड़ी मंडी है।", "grain market with sacks and traders seen from far", 1, {"hit": True}),
  ("آس پاس کے دیہات سے کسان یہاں گندم اور کپاس بیچنے آتے ہیں۔", "आस पास के देहात से किसान यहाँ गेहूँ और कपास बेचने आते हैं।", "tractor trolley loaded with cotton entering a market", 0, {}),
  ("ستلج کی نہروں نے اس علاقے کی ریتلی زمین کو کھیتوں میں بدل دیا۔", "सतलज की नहरों ने इस इलाक़े की रेतीली ज़मीन को खेतों में बदल दिया।", "canal flowing through farmland near sand dunes", 0, {}),
 ]),
 ("خدا حافظ ہارون آباد", "emotional", [
  ("ایک تالاب کے کنارے کا گاؤں، جو نہر اور ریل کے ساتھ ایک منڈی کا شہر بن گیا۔", "एक तालाब के किनारे का गाँव, जो नहर और रेल के साथ एक मंडी का शहर बन गया।", "canal at sunset with fields", 0, {}),
  ("یہ تھا ہارون آباد۔", "यह था हारूनाबाद।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "railway track at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Harunabad town, Bahawalnagar (Sutlej Valley Project; 1927 railway; Toba Badru Wala)", "https://en.wikipedia.org/wiki/Haroonabad,_Bahawalnagar"),
 ("CityPopulation.de, Harunabad (1998–2023)", "https://citypopulation.de/en/pakistan/punjab/bahawalnagar/7020304__hārūnābād"),
 ("Wikipedia, Harunabad Tehsil", "https://en.wikipedia.org/wiki/Haroonabad_Tehsil"),
 ("Graana, A guide to Harunabad", "https://www.graana.com/blog/a-guide-to-haroonabad"),
]

build({"title": "Harunabad ki Sair: Mandi ka Shehar | ہارون آباد کی سیر: منڈی کا شہر",
       "title_ur": "ہارون آباد کی سیر: منڈی کا شہر", "thumb_ur": "ہارون آباد", "place": "Harunabad, Pakistan"},
      ['29.61,73.14', 'ہارون آباد', 'PAK', 'بہاولنگر@29.99,73.25', 'فورٹ عباس@29.19,72.85', 'چشتیاں@29.80,72.86'],
      chapters, sources, 'harunabad.json')
