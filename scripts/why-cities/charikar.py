from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("انگوروں کا میدان", "mystery", [
  ("انگوروں کی بیلیں، ایک کھلا میدان، اور پیچھے برفیلے پہاڑ۔", "अंगूरों की बेलें, एक खुला मैदान, और पीछे बर्फ़ीले पहाड़।", "vineyards on a wide plain with snowy mountains behind, morning", 0, S),
  ("آج ہم چلیں گے چاریکار کی سیر پر۔", "आज हम चलेंगे चारीकार की सैर पर।", "aerial view of a town at the foot of mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چاریکار کابل کے شمال میں صوبہ پروان کا صدر مقام ہے۔", "चारीकार काबुल के उत्तर में सूबा परवान का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ شمالی میدان کے کنارے پر ہے، جو اپنے انگوروں کے لیے مشہور ہے۔", "यह शमाली मैदान के किनारे पर है, जो अपने अंगूरों के लिए मशहूर है।", "bunches of green grapes on the vine, close-up", 0, {"label": "Shomali Plain", "hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "town street, people seen from behind", 1, {}),
 ]),
 ("بگرام کا خزانہ", "epic", [
  ("قریب ہی بگرام ہے، جو کُشان دور میں کاپیسا نام کا بڑا شہر تھا۔", "क़रीब ही बगराम है, जो कुशान दौर में कापिसा नाम का बड़ा शहर था।", "MAP", 0, {"hit": True}),
  ("انیس سو سینتیس میں یہاں سے ہاتھی دانت کے نقش، شیشے کے برتن اور کانسی کی چیزیں ملیں، جو کئی ملکوں سے آئی تھیں۔", "उन्नीस सौ सैंतीस में यहाँ से हाथी दाँत के नक़्श, शीशे के बर्तन और काँसे की चीज़ें मिलीं, जो कई मुल्कों से आई थीं।", "ancient carved ivory panels and roman glass, museum close-up", 0, {"label": "Begram treasure", "stamp": "1937"}),
 ]),
 ("پہاڑوں کا دروازہ", "upbeat", [
  ("چاریکار سے آگے سڑک سالنگ کی طرف چڑھتی ہے، اور ہندوکش پار کر کے شمال کو جاتی ہے۔", "चारीकार से आगे सड़क सालंग की तरफ़ चढ़ती है, और हिंदूकुश पार कर के उत्तर को जाती है।", "mountain road climbing toward snowy peaks", 0, {"hit": True}),
 ]),
 ("خدا حافظ چاریکار", "emotional", [
  ("انگوروں کے باغ، اور پہاڑوں کا دروازہ۔", "अंगूरों के बाग़, और पहाड़ों का दरवाज़ा।", "vineyards at sunset", 0, {}),
  ("یہ تھا چاریکار۔", "यह था चारीकार।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Charikar (Parwan capital; Shomali Plain)", "https://en.wikipedia.org/wiki/Charikar"),
 ("Wikipedia, Shomali Plain (grapes)", "https://en.wikipedia.org/wiki/Shomali_Plain"),
 ("Wikipedia, Begram (Kapisa; treasure found 1937)", "https://en.wikipedia.org/wiki/Begram"),
]

build({"title": "Charikar ki Sair: Angooron ka Maidan | چاریکار کی سیر: انگوروں کا میدان",
       "title_ur": "چاریکار کی سیر: انگوروں کا میدان", "thumb_ur": "چاریکار", "place": "Charikar, Afghanistan"},
      ['35.02,69.17', 'چاریکار', 'AFG', 'کابل@34.53,69.17', 'بگرام@34.95,69.26', 'سالنگ@35.32,69.03'],
      chapters, sources, 'charikar.json')
