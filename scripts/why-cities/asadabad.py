from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو دریا، گھنے جنگل", "mystery", [
  ("سبز پہاڑ، دیودار کے جنگل، اور دو دریا جو یہاں آ کر ملتے ہیں۔", "सब्ज़ पहाड़, देवदार के जंगल, और दो दरिया जो यहाँ आ कर मिलते हैं।", "forested mountains with two rivers meeting in a valley, morning mist", 0, S),
  ("آج ہم چلیں گے اسد آباد کی سیر پر۔", "आज हम चलेंगे असदाबाद की सैर पर।", "aerial view of a town at a river junction in green mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("اسد آباد افغانستان کے مشرق میں صوبہ کنڑ کا صدر مقام ہے۔", "असदाबाद अफ़ग़ानिस्तान के मशरिक़ में सूबा कुनड़ का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ دریائے کنڑ اور دریائے پیچ کے سنگم پر ہے۔", "यह दरिया-ए-कुनड़ और दरिया-ए-पेच के संगम पर है।", "MAP", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "small town street, people seen from behind", 1, {}),
 ]),
 ("جنگلوں کا صوبہ", "upbeat", [
  ("کنڑ افغانستان کے ان چند علاقوں میں ہے جہاں گھنے جنگل ہیں۔", "कुनड़ अफ़ग़ानिस्तान के उन चंद इलाक़ों में है जहाँ घने जंगल हैं।", "dense cedar forest on steep slopes", 0, {"hit": True}),
  ("مشرق میں پہاڑوں کے پار پاکستان ہے، اور دریائے کنڑ آگے جا کر جلال آباد کے پاس دریائے کابل سے ملتا ہے۔", "मशरिक़ में पहाड़ों के पार पाकिस्तान है, और दरिया-ए-कुनड़ आगे जा कर जलालाबाद के पास दरिया-ए-काबुल से मिलता है।", "MAP", 0, {}),
 ]),
 ("خدا حافظ اسد آباد", "emotional", [
  ("دو دریا، اور دیودار کے جنگل۔", "दो दरिया, और देवदार के जंगल।", "river valley at sunset", 0, {}),
  ("یہ تھا اسد آباد۔", "यह था असदाबाद।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Asadabad, Kunar (capital; Kunar and Pech confluence)", "https://en.wikipedia.org/wiki/Asadabad,_Kunar"),
 ("Wikipedia, Kunar Province (forests; border with Pakistan)", "https://en.wikipedia.org/wiki/Kunar_Province"),
]

build({"title": "Asadabad ki Sair: Do Darya, Ghane Jangal | اسد آباد کی سیر: دو دریا، گھنے جنگل",
       "title_ur": "اسد آباد کی سیر: دو دریا، گھنے جنگل", "thumb_ur": "اسد آباد", "place": "Asadabad, Afghanistan"},
      ['34.87,71.15', 'اسد آباد', 'AFG', 'جلال آباد@34.44,70.44', 'چترال@35.85,71.79', 'باجوڑ@34.78,71.52'],
      chapters, sources, 'asadabad.json')
