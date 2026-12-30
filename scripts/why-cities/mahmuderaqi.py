from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کاپیسا کا مرکز", "mystery", [
  ("کابل کے شمال مشرق میں، پہاڑوں کے دامن میں ہرے بھرے باغ۔", "काबुल के उत्तर पूर्व में, पहाड़ों के दामन में हरे भरे बाग़।", "orchards at the foot of mountains, morning", 0, S),
  ("آج ہم چلیں گے محمود راقی کی سیر پر۔", "आज हम चलेंगे महमूद राक़ी की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("محمود راقی صوبہ کاپیسا کا صدر مقام ہے، جو افغانستان کا رقبے میں سب سے چھوٹا صوبہ ہے۔", "महमूद राक़ी सूबा कापिसा का सदर मक़ाम है, जो अफ़ग़ानिस्तान का रक़बे में सबसे छोटा सूबा है।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("پرانا نام", "epic", [
  ("کاپیسا بہت پرانا نام ہے۔ کُشان دور میں یہ ایک بڑے شہر کا نام تھا، جس کا ذکر ہم چاریکار میں کر چکے ہیں۔", "कापिसा बहुत पुराना नाम है। कुशान दौर में यह एक बड़े शहर का नाम था, जिसका ज़िक्र हम चारीकार में कर चुके हैं।", "ancient ruins on a plain under mountains", 0, {"hit": True}),
  ("آج اس علاقے کے باغوں میں انگور اور دوسرے پھل اگتے ہیں۔", "आज इस इलाक़े के बाग़ों में अंगूर और दूसरे फल उगते हैं।", "grape vines on mud walls, close-up", 0, {}),
 ]),
 ("خدا حافظ محمود راقی", "emotional", [
  ("پہاڑ، باغ، اور ایک پرانا نام۔", "पहाड़, बाग़, और एक पुराना नाम।", "hills at sunset", 0, {}),
  ("یہ تھا محمود راقی۔", "यह था महमूद राक़ी।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Mahmud-i-Raqi (Kapisa capital)", "https://en.wikipedia.org/wiki/Mahmud-i-Raqi"),
 ("Wikipedia, Kapisa Province (smallest province; name; orchards)", "https://en.wikipedia.org/wiki/Kapisa_Province"),
]

build({"title": "Mahmud Raqi ki Sair: Kapisa ka Markaz | محمود راقی کی سیر: کاپیسا کا مرکز",
       "title_ur": "محمود راقی کی سیر: کاپیسا کا مرکز", "thumb_ur": "محمود راقی", "place": "Mahmud-E Eraqi, Afghanistan"},
      ['35.02,69.33', 'محمود راقی', 'AFG', 'چاریکار@35.02,69.17', 'کابل@34.53,69.17', 'بگرام@34.95,69.26'],
      chapters, sources, 'mahmuderaqi.json')
