from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پانی سے لڑتا شہر", "mystery", [
  ("دریائے سندھ کے مغرب میں ایک نشیبی میدان۔ جب بڑا سیلاب آتا ہے، تو یہاں پانی جمع ہو جاتا ہے۔", "दरियाए सिंध के मग़रिब में एक नशेबी मैदान। जब बड़ा सैलाब आता है, तो यहाँ पानी जमा हो जाता है।", "flat low plain with standing water, morning", 0, S),
  ("اس میدان میں ایک شہر ہے، جو بار بار ڈوبا، اور ہر بار پھر سے کھڑا ہوا۔", "इस मैदान में एक शहर है, जो बार बार डूबा, और हर बार फिर से खड़ा हुआ।", "town with rebuilt houses", 0, {"hit": True}),
  ("آج ہم چلیں گے خیرپور ناتھن شاہ کی سیر پر۔", "आज हम चलेंगे ख़ैरपुर नाथन शाह की सैर पर।", "aerial view of a town on a flat plain, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("خیرپور ناتھن شاہ سندھ کے ضلع دادو کا ایک شہر، اور تعلقے کا صدر مقام ہے، دریائے سندھ کے مغرب میں۔", "ख़ैरपुर नाथन शाह सिंध के ज़िले दादू का एक शहर, और तअल्लुक़े का सदर मक़ाम है, दरियाए सिंध के मग़रिब में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً اکیاون ہزار تھی۔ دو ہزار سترہ میں یہ تقریباً اکتالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन इक्यावन हज़ार थी। दो हज़ार सत्रह में यह तक़रीबन इकतालीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "41,320 → 50,786", "hit": True}),
  ("اور پورے تعلقے کی آبادی تقریباً تین لاکھ اسی ہزار ہے۔", "और पूरे तअल्लुक़े की आबादी तक़रीबन तीन लाख अस्सी हज़ार है।", "villages on a plain, aerial", 0, {"stamp": "taluka 379,975"}),
  ("شہر کا نام ایک صوفی بزرگ ناتھن شاہ کے نام پر ہے۔", "शहर का नाम एक सूफ़ी बुज़ुर्ग नाथन शाह के नाम पर है।", "small white shrine dome", 0, {}),
 ]),
 ("سیلاب کے سال", "sad", [
  ("دو ہزار دس کے بڑے سیلاب میں یہ شہر پانی میں ڈوب گیا تھا۔", "दो हज़ार दस के बड़े सैलाब में यह शहर पानी में डूब गया था।", "flooded streets with water up to doorways, no people", 0, {"stamp": "2010", "hit": True}),
  ("پھر دو ہزار بائیس کی بارشوں اور سیلاب میں بھی شہر ڈوبا، اور خبروں کے مطابق ہزاروں لوگوں کو یہاں سے نکالنا پڑا۔", "फिर दो हज़ार बाईस की बारिशों और सैलाब में भी शहर डूबा, और ख़बरों के मुताबिक़ हज़ारों लोगों को यहाँ से निकालना पड़ा।", "boats on floodwater seen from far", 1, {"stamp": "2022"}),
  ("لیکن ہر بار پانی اترنے کے بعد لوگ لوٹے، اور شہر پھر سے بسا۔", "लेकिन हर बार पानी उतरने के बाद लोग लौटे, और शहर फिर से बसा।", "people seen from behind rebuilding a mud house", 1, {}),
 ]),
 ("آج کا شہر", "upbeat", [
  ("آج بھی یہ شہر آس پاس کے گاؤں کا بازار اور مرکز ہے۔", "आज भी यह शहर आस पास के गाँव का बाज़ार और मरकज़ है।", "market stalls in a small town", 0, {"hit": True}),
  ("یاد رہے، دادو، میہڑ اور سیہون کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, दादू, मेहड़ और सेहवन की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ خیرپور ناتھن شاہ", "emotional", [
  ("بار بار ڈوب کر بھی کھڑا ہونے والا ایک شہر۔", "बार बार डूब कर भी खड़ा होने वाला एक शहर।", "calm plain at sunset", 0, {}),
  ("یہ تھا خیرپور ناتھن شاہ۔", "यह था ख़ैरपुर नाथन शाह।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road across a plain at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Khairpur Nathan Shah (name; west of Indus)", "https://en.wikipedia.org/wiki/Khairpur_Nathan_Shah"),
 ("CityPopulation.de, Khairpur Nathan Shah (2017–2023)", "https://citypopulation.de/en/pakistan/sindh/dadu/8020302__khairpur_nathan_shāh"),
 ("CityPopulation.de, Khairpur Nathan Shah taluka (2023)", "https://citypopulation.de/en/pakistan/sindh/admin/dadu/80203__khairpur_nathan_shah"),
 ("Dawn, 2022 flood reports", "https://www.dawn.com/news/1708294"),
 ("Express Tribune, Watery Khairpur Nathan Shah (2010)", "https://tribune.com.pk/story/68103/watery-khairpur-nathan-shah-wants-action"),
]

build({"title": "Khairpur Nathan Shah ki Sair: Pani se Larta Shehar | خیرپور ناتھن شاہ کی سیر: پانی سے لڑتا شہر",
       "title_ur": "خیرپور ناتھن شاہ کی سیر: پانی سے لڑتا شہر", "thumb_ur": "خیرپور ناتھن شاہ", "place": "Khairpur Nathan Shah, Pakistan"},
      ['27.09,67.74', 'خیرپور ناتھن شاہ', 'PAK', 'دادو@26.73,67.78', 'میہڑ@27.18,67.82', 'جوہی@26.69,67.61'],
      chapters, sources, 'khairpurnathanshah.json')
