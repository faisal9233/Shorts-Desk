from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کابل کے پاس", "mystery", [
  ("کابل سے نکلتے ہی ایک کھلی وادی، اور جنوب کی طرف جاتی بڑی سڑک۔", "काबुल से निकलते ही एक खुली वादी, और दक्षिण की तरफ़ जाती बड़ी सड़क।", "highway through an open mountain valley, morning", 0, S),
  ("آج ہم چلیں گے میدان شہر کی سیر پر۔", "आज हम चलेंगे मैदान शहर की सैर पर।", "aerial view of a small town in a wide valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("میدان شہر صوبہ میدان وردک کا صدر مقام ہے، کابل سے کچھ ہی دور مغرب میں۔", "मैदान शहर सूबा मैदान वरदक का सदर मक़ाम है, काबुल से कुछ ही दूर मग़रिब में।", "MAP", 0, {}),
  ("یہ کابل اور قندھار کو ملانے والی شاہراہ کے پاس ہے۔", "यह काबुल और कंधार को मिलाने वाली शाहराह के पास है।", "MAP", 0, {"hit": True}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small market, people seen from behind", 1, {}),
 ]),
 ("پہاڑی کھیت", "upbeat", [
  ("وردک کے پہاڑی دیہات میں سیب، خوبانی اور گندم اگائی جاتی ہے۔", "वरदक के पहाड़ी देहात में सेब, ख़ूबानी और गेहूँ उगाई जाती है।", "apple orchard below bare mountains, farmers seen from a distance", 1, {"hit": True}),
 ]),
 ("خدا حافظ میدان شہر", "emotional", [
  ("کھلی وادی، اور جنوب کو جاتی سڑک۔", "खुली वादी, और दक्षिण को जाती सड़क।", "valley at sunset", 0, {}),
  ("یہ تھا میدان شہر۔", "यह था मैदान शहर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Maidan Shar (Wardak capital; near Kabul; highway)", "https://en.wikipedia.org/wiki/Maidan_Shar"),
 ("Wikipedia, Maidan Wardak Province (agriculture)", "https://en.wikipedia.org/wiki/Maidan_Wardak_Province"),
]

build({"title": "Maidan Shehar ki Sair: Kabul ke Paas | میدان شہر کی سیر: کابل کے پاس",
       "title_ur": "میدان شہر کی سیر: کابل کے پاس", "thumb_ur": "میدان شہر", "place": "Mayda Shahr, Afghanistan"},
      ['34.40,68.87', 'میدان شہر', 'AFG', 'کابل@34.53,69.17', 'غزنی@33.55,68.42', 'بامیان@34.82,67.82'],
      chapters, sources, 'maydashahr.json')
