from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سردیوں کا گرم شہر", "mystery", [
  ("کابل میں برف پڑ رہی ہوتی ہے، اور یہاں مالٹے پک رہے ہوتے ہیں۔", "काबुल में बर्फ़ पड़ रही होती है, और यहाँ माल्टे पक रहे होते हैं।", "orange trees with ripe fruit in winter sunshine", 0, S),
  ("دو دریاؤں کے پاس بسا یہ شہر ایک مغل بادشاہ کے نام پر ہے۔", "दो दरियाओं के पास बसा यह शहर एक मुग़ल बादशाह के नाम पर है।", "two rivers meeting in a green valley", 0, {"hit": True}),
  ("آج ہم چلیں گے جلال آباد کی سیر پر۔", "आज हम चलेंगे जलालाबाद की सैर पर।", "aerial view of a green valley city, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جلال آباد افغانستان کے مشرق میں صوبہ ننگرہار کا صدر مقام ہے۔", "जलालाबाद अफ़ग़ानिस्तान के मशरिक़ में सूबा नंगरहार का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ دریائے کابل اور دریائے کنڑ کے ملنے کی جگہ کے قریب ہے۔", "यह दरिया-ए-काबुल और दरिया-ए-कुनड़ के मिलने की जगह के क़रीब है।", "MAP", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے، اس لیے ہم کوئی عدد نہیں بتا رہے۔", "आबादी के पक्के अदद नहीं मिलते, इसलिए हम कोई अदद नहीं बता रहे।", "market street, people seen from behind", 1, {}),
 ]),
 ("اکبر کا شہر", "epic", [
  ("یہ شہر سولہویں صدی میں مغل دور میں بسایا گیا۔", "यह शहर सोलहवीं सदी में मुग़ल दौर में बसाया गया।", "old mughal style garden walls, morning", 0, {"stamp": "16th century", "hit": True}),
  ("اس کا نام بادشاہ اکبر کے نام، جلال الدین، سے لیا گیا ہے۔", "इसका नाम बादशाह अकबर के नाम, जलालुद्दीन, से लिया गया है।", "ornate mughal arch, close-up", 0, {}),
  ("گرم سردیوں کی وجہ سے افغان بادشاہ سردیاں یہاں گزارا کرتے تھے۔", "गर्म सर्दियों की वजह से अफ़ग़ान बादशाह सर्दियाँ यहाँ गुज़ारा करते थे।", "palm trees and gardens in soft winter light", 0, {}),
 ]),
 ("ہڈہ", "suspense", [
  ("شہر کے جنوب میں ہڈہ ہے، جہاں قدیم بدھ خانقاہوں کے کھنڈر ملے۔", "शहर के दक्षिण में हड्डा है, जहाँ क़दीम बुद्ध ख़ानक़ाहों के खंडहर मिले।", "ancient stupa ruins on a dry hillside", 0, {"label": "Hadda", "hit": True}),
  ("یہاں سے ملنے والے مجسموں میں یونانی اور ہندوستانی فن ایک ساتھ نظر آتا ہے، بالکل ٹیکسلا کی طرح۔", "यहाँ से मिलने वाले मुजस्समों में यूनानी और हिंदुस्तानी फ़न एक साथ नज़र आता है, बिल्कुल टैक्सिला की तरह।", "weathered stone sculpture heads in a museum, close-up", 0, {}),
 ]),
 ("طورخم کا راستہ", "upbeat", [
  ("جلال آباد سے طورخم اور پھر درہ خیبر کے راستے پشاور، یہ صدیوں پرانا راستہ ہے۔", "जलालाबाद से तोरख़म और फिर दर्रा-ए-ख़ैबर के रास्ते पेशावर, यह सदियों पुराना रास्ता है।", "MAP", 0, {"hit": True}),
  ("اس کے کھیتوں میں گنا، مالٹے اور چاول اگائے جاتے ہیں۔", "इसके खेतों में गन्ना, माल्टे और चावल उगाए जाते हैं।", "sugarcane fields beside a river, farmers seen from a distance", 1, {}),
 ]),
 ("خدا حافظ جلال آباد", "emotional", [
  ("دو دریا، مالٹوں کے باغ، اور سردیوں کی دھوپ۔", "दो दरिया, माल्टों के बाग़, और सर्दियों की धूप।", "river valley at sunset", 0, {}),
  ("یہ تھا جلال آباد۔", "यह था जलालाबाद।", "valley city at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Jalalabad (Nangarhar capital; Mughal founding; named after Akbar; winter capital; crops)", "https://en.wikipedia.org/wiki/Jalalabad"),
 ("Wikipedia, Hadda (Greco-Buddhist site south of Jalalabad)", "https://en.wikipedia.org/wiki/Hadda,_Afghanistan"),
 ("Wikipedia, Kunar River (joins the Kabul River near Jalalabad)", "https://en.wikipedia.org/wiki/Kunar_River"),
]

build({"title": "Jalalabad ki Sair: Sardiyon ka Garm Shehar | جلال آباد کی سیر: سردیوں کا گرم شہر",
       "title_ur": "جلال آباد کی سیر: سردیوں کا گرم شہر", "thumb_ur": "جلال آباد", "place": "Jalalabad, Afghanistan"},
      ['34.44,70.44', 'جلال آباد', 'AFG', 'کابل@34.53,69.17', 'طورخم@34.10,71.09', 'پشاور@34.01,71.58'],
      chapters, sources, 'jalalabad.json')
