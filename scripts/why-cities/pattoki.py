from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پھولوں کا شہر", "mystery", [
  ("سڑک کے دونوں طرف قطاروں میں گملے، پودے اور رنگ برنگے پھول۔ میلوں تک۔", "सड़क के दोनों तरफ़ क़तारों में गमले, पौधे और रंग बिरंगे फूल। मीलों तक।", "rows of potted flowering plants along a road, bright morning", 0, S),
  ("یہ کسی باغ کا منظر نہیں، یہ ایک شہر کی پہچان ہے۔", "यह किसी बाग़ का मंज़र नहीं, यह एक शहर की पहचान है।", "plant nursery with colorful flowers, aerial", 0, {"label": "City of Flowers", "hit": True}),
  ("آج ہم چلیں گے پتوکی کی سیر پر۔", "आज हम चलेंगे पत्तोकी की सैर पर।", "aerial view of a punjab town with green nurseries around it, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("پتوکی پنجاب کے ضلع قصور کی چار تحصیلوں میں سے ایک کا صدر مقام ہے۔", "पत्तोकी पंजाब के ज़िले क़सूर की चार तहसीलों में से एक का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ چودہ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख चौदह हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "113,735", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً اٹھاسی ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन अट्ठासी हज़ार थी।", "MAP", 0, {"stamp": "2017: 87,757"}),
  ("یاد رہے، اسی ضلع کے پھول نگر کی سیر ہم ابھی کر چکے ہیں۔ دونوں نام پھولوں والے، دونوں قومی شاہراہ پر۔", "याद रहे, इसी ज़िले के फूल नगर की सैर हम अभी कर चुके हैं। दोनों नाम फूलों वाले, दोनों क़ौमी शाहराह पर।", "highway with flower stalls", 0, {}),
 ]),
 ("نرسریوں کی دنیا", "upbeat", [
  ("پتوکی کو پھولوں کا شہر کہا جاتا ہے، کیونکہ یہاں طرح طرح کے پھول دار پودے اگائے جاتے ہیں۔", "पत्तोकी को फूलों का शहर कहा जाता है, क्योंकि यहाँ तरह तरह के फूलदार पौधे उगाए जाते हैं।", "close up of roses, marigolds and bougainvillea in pots", 0, {"hit": True}),
  ("شہر کے آس پاس پودوں کی بہت سی نرسریاں ہیں۔", "शहर के आस पास पौधों की बहुत सी नर्सरियाँ हैं।", "gardener seen from behind watering rows of saplings", 1, {"label": "نرسریاں"}),
  ("یہاں سے پودے لاہور اور پنجاب کے دوسرے شہروں کے گھروں اور باغوں تک جاتے ہیں۔", "यहाँ से पौधे लाहौर और पंजाब के दूसरे शहरों के घरों और बाग़ों तक जाते हैं।", "truck loaded with potted plants on a highway", 0, {}),
  ("بہت سے لوگ شاہراہ پر رک کر یہاں سے گملے اور پودے خریدتے ہیں۔", "बहुत से लोग शाहराह पर रुक कर यहाँ से गमले और पौधे ख़रीदते हैं।", "family seen from far choosing plants at a roadside nursery", 1, {}),
 ]),
 ("کھیت اور سڑک", "warm", [
  ("پتوکی لاہور ملتان قومی شاہراہ پر ہے، اور یہاں سے ریل بھی گزرتی ہے۔", "पत्तोकी लाहौर मुल्तान क़ौमी शाहराह पर है, और यहाँ से रेल भी गुज़रती है।", "train passing beside green fields", 0, {"hit": True}),
  ("آس پاس کے کھیتوں میں گندم، چاول اور سبزیاں بھی اگتی ہیں۔", "आस पास के खेतों में गेहूँ, चावल और सब्ज़ियाँ भी उगती हैं।", "farmers seen from far in a vegetable field", 1, {}),
 ]),
 ("خدا حافظ پتوکی", "emotional", [
  ("ایک شہر جو پورے پنجاب کے آنگنوں میں پھول کھلاتا ہے۔", "एक शहर जो पूरे पंजाब के आँगनों में फूल खिलाता है।", "flower nursery at sunset", 0, {}),
  ("یہ تھا پتوکی۔", "यह था पत्तोकी।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Pattoki (City of Flowers; 2023: 113,735)", "https://en.wikipedia.org/wiki/Pattoki"),
 ("CityPopulation.de, Pattoki (2017–2023)", "https://citypopulation.de/en/pakistan/punjab/kasur/7130305__pattoki"),
 ("Wikipedia, Pattoki Tehsil", "https://en.wikipedia.org/wiki/Pattoki_Tehsil"),
 ("Wikipedia, Kasur District", "https://en.wikipedia.org/wiki/Kasur_District"),
]

build({"title": "Pattoki ki Sair: Phoolon ka Shehar | پتوکی کی سیر: پھولوں کا شہر",
       "title_ur": "پتوکی کی سیر: پھولوں کا شہر", "thumb_ur": "پتوکی: پھولوں کا شہر", "place": "Pattoki, Pakistan"},
      ['31.02,73.85', 'پتوکی', 'PAK', 'لاہور@31.55,74.34', 'پھول نگر@31.20,73.94', 'اوکاڑہ@30.81,73.45'],
      chapters, sources, 'pattoki.json')
