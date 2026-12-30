from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑوں کا دروازہ", "mystery", [
  ("دنیا کا دوسرا سب سے اونچا پہاڑ، کے ٹو، یہاں سے کئی دن کے پیدل سفر کے فاصلے پر ہے۔", "दुनिया का दूसरा सबसे ऊँचा पहाड़, के टू, यहाँ से कई दिन के पैदल सफ़र के फ़ासले पर है।", "massive snowy pyramid shaped mountain peak above glaciers, dramatic light", 0, S),
  ("مگر اس سفر کا پہلا قدم ایک وادی سے شروع ہوتا ہے، جہاں دریائے سندھ ریت اور پہاڑوں کے بیچ بہتا ہے۔", "मगर इस सफ़र का पहला क़दम एक वादी से शुरू होता है, जहाँ दरियाए सिंध रेत और पहाड़ों के बीच बहता है।", "wide river flowing through a valley with sand dunes and high mountains", 0, {"hit": True}),
  ("یہاں ایک ہی وادی میں ریگستان بھی ہے، جھیلیں بھی، اور برف پوش چوٹیاں بھی۔", "यहाँ एक ही वादी में रेगिस्तान भी है, झीलें भी, और बर्फ़पोश चोटियाँ भी।", "sand dunes with snowy mountains behind, clear blue sky", 0, {}),
  ("آج ہم چلیں گے اسکردو کی سیر پر۔", "आज हम चलेंगे स्कर्दू की सैर पर।", "aerial view of a mountain valley town beside a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("اسکردو گلگت بلتستان میں بلتستان علاقے کا سب سے بڑا شہر ہے۔", "स्कर्दू गिलगित बल्तिस्तान में बल्तिस्तान इलाक़े का सबसे बड़ा शहर है।", "MAP", 0, {}),
  ("یہ دریائے سندھ کے کنارے ایک کھلی وادی میں ہے، اور چاروں طرف اونچے پہاڑ ہیں۔", "यह दरियाए सिंध के किनारे एक खुली वादी में है, और चारों तरफ़ ऊँचे पहाड़ हैं।", "river bend in a broad valley surrounded by mountains, aerial", 0, {"label": "دریائے سندھ"}),
  ("یہاں کی زبان بلتی ہے، جو تبتی زبانوں کے خاندان سے تعلق رکھتی ہے۔", "यहाँ की ज़बान बल्ती है, जो तिब्बती ज़बानों के ख़ानदान से तअल्लुक़ रखती है।", "mountain village men seen from far in woolen caps talking", 1, {"label": "بلتی"}),
  ("کے ٹو بیس کیمپ اور بلتورو گلیشیئر کا سفر عام طور پر اسکردو سے ہی شروع ہوتا ہے۔", "के टू बेस कैंप और बल्तोरो ग्लेशियर का सफ़र आम तौर पर स्कर्दू से ही शुरू होता है।", "trekkers seen from far with porters walking on a glacier", 1, {"label": "K2 Base Camp", "hit": True}),
 ]),
 ("مقپون اور کھرپوچو", "epic", [
  ("صدیوں تک یہاں مقپون خاندان کی حکومت رہی۔ کہا جاتا ہے کہ اس خاندان نے تقریباً سات سو سال راج کیا۔", "सदियों तक यहाँ मक़पून ख़ानदान की हुकूमत रही। कहा जाता है कि इस ख़ानदान ने तक़रीबन सात सौ साल राज किया।", "old himalayan royal court with wooden pillars, painting style", 0, {"label": "مقپون"}),
  ("اس کی شروعات کے بارے میں روایتیں الگ الگ ہیں، مگر سب اسکردو کو اس سلطنت کا مرکز بتاتی ہیں۔", "इसकी शुरुआत के बारे में रिवायतें अलग अलग हैं, मगर सब स्कर्दू को इस सल्तनत का मरकज़ बताती हैं।", "old manuscript with a hand drawn mountain map, close up", 0, {}),
  ("شہر کے اوپر ایک چٹان پر کھرپوچو قلعہ ہے، جسے اسکردو قلعہ بھی کہتے ہیں۔ کھرپوچو کا مطلب بتایا جاتا ہے، قلعوں کا بادشاہ۔", "शहर के ऊपर एक चट्टान पर खरपोचो क़िला है, जिसे स्कर्दू क़िला भी कहते हैं। खरपोचो का मतलब बताया जाता है, क़िलों का बादशाह।", "ancient stone fort on top of a rocky ridge above a valley", 0, {"label": "کھرپوچو", "hit": True}),
  ("یہ قلعہ مقپون حکمران علی شیر خان انچن سے جوڑا جاتا ہے، جو بلتستان کے سب سے مشہور بادشاہ مانے جاتے ہیں۔", "यह क़िला मक़पून हुक्मरान अली शेर ख़ान अंचन से जोड़ा जाता है, जो बल्तिस्तान के सबसे मशहूर बादशाह माने जाते हैं।", "old fort walls with wooden windows, afternoon light", 0, {}),
  ("قلعہ کب بنا، اس پر ذرائع میں فرق ہے۔ اندازے پندرہ سو سے سولہ سو کے بیچ کے ہیں۔", "क़िला कब बना, इस पर ज़राए में फ़र्क़ है। अंदाज़े पंद्रह सौ से सोलह सौ के बीच के हैं।", "MAP", 0, {"stamp": "~1500–1600"}),
  ("اٹھارہ سو انتالیس میں ڈوگرہ فوج نے بلتی فوج کو شکست دی اور قلعے پر قبضہ کر لیا۔", "अठारह सौ उनतालीस में डोगरा फ़ौज ने बल्ती फ़ौज को शिकस्त दी और क़िले पर क़ब्ज़ा कर लिया।", "historic mountain battle scene, painting style, no gore", 0, {"stamp": "1839"}),
 ]),
 ("جھیلیں اور میدان", "upbeat", [
  ("شہر سے تقریباً آٹھ کلومیٹر دور ست پارہ جھیل ہے، جس کے صاف پانی میں برفیلے پہاڑوں کا عکس نظر آتا ہے۔", "शहर से तक़रीबन आठ किलोमीटर दूर सत पारा झील है, जिसके साफ़ पानी में बर्फ़ीले पहाड़ों का अक्स नज़र आता है।", "clear blue mountain lake reflecting snowy peaks", 0, {"label": "ست پارہ", "stamp": "~8 km"}),
  ("کچورا جھیل کے کنارے شنگریلا ریزورٹ ہے، جو اسکردو کی مشہور تصویروں میں سے ایک ہے۔", "कचूरा झील के किनारे शंगरीला रिज़ॉर्ट है, जो स्कर्दू की मशहूर तस्वीरों में से एक है।", "lakeside resort with red roofed cottages and trees, morning", 0, {"label": "شنگریلا"}),
  ("ان جھیلوں میں ٹراؤٹ مچھلی پائی جاتی ہے۔", "इन झीलों में ट्राउट मछली पाई जाती है।", "angler seen from far fishing at a calm mountain lake", 1, {}),
  ("کٹپنا میں ریت کے سنہری ٹیلے ہیں۔ اسے ٹھنڈا ریگستان کہا جاتا ہے، کیونکہ سردیوں میں یہاں ریت پر برف بھی گر جاتی ہے۔", "कटपना में रेत के सुनहरे टीले हैं। इसे ठंडा रेगिस्तान कहा जाता है, क्योंकि सर्दियों में यहाँ रेत पर बर्फ़ भी गिर जाती है।", "golden sand dunes with snowy mountains behind, cold clear morning", 0, {"label": "Cold Desert", "hit": True}),
  ("اور قریب ہی دیوسائی کا میدان ہے، تقریباً چار ہزار ایک سو میٹر اونچا۔ کہا جاتا ہے کہ یہ دنیا کے سب سے اونچے میدانوں میں سے ایک ہے۔", "और क़रीब ही देवसाई का मैदान है, तक़रीबन चार हज़ार एक सौ मीटर ऊँचा। कहा जाता है कि यह दुनिया के सबसे ऊँचे मैदानों में से एक है।", "vast high alpine plain with wildflowers and distant peaks", 0, {"label": "دیوسائی", "stamp": "~4,114 m"}),
 ]),
 ("خدا حافظ اسکردو", "emotional", [
  ("ایک شہر جو بادشاہوں کے قلعے، ریت کے ٹیلوں، نیلی جھیلوں اور دنیا کے بلند ترین پہاڑوں کے بیچ بسا ہے۔", "एक शहर जो बादशाहों के क़िले, रेत के टीलों, नीली झीलों और दुनिया के बुलंद तरीन पहाड़ों के बीच बसा है।", "fort on a ridge at sunset above a river valley", 0, {}),
  ("یہ تھا اسکردو۔", "यह था स्कर्दू।", "valley town lights at dusk under mountains, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn along a river, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Skardu (Maqpon; Indus; Balti)", "https://en.wikipedia.org/wiki/Skardu"),
 ("Wikipedia, Skardu Fort (Kharpocho; Ali Sher Khan Anchan; 1839)", "https://en.wikipedia.org/wiki/Skardu_Fort"),
 ("Department of Archaeology and Museums, Kharpocho Fort", "https://doam.gov.pk/public/sites/8178"),
 ("Wikivoyage, Skardu (Satpara 8 km; Kachura; trout)", "https://en.wikivoyage.org/wiki/Skardu"),
 ("Wikivoyage, K2 base camp trek (from Skardu)", "https://en.wikivoyage.org/wiki/K2_base_camp_trek"),
 ("Wikipedia, Baltoro Glacier", "https://en.wikipedia.org/wiki/Baltoro_Glacier"),
 ("Pakistan Tourism, Guide Map (Katpana cold desert)", "https://tourism.gov.pk/publications/Guide Map.pdf"),
 ("Gilgit-Baltistan Tourism Department", "https://tourismdept.gbit.gov.pk/tour/id/7"),
]

build({"title": "Skardu ki Sair: Paharon ka Darwaza | اسکردو کی سیر: پہاڑوں کا دروازہ",
       "title_ur": "اسکردو کی سیر: پہاڑوں کا دروازہ", "thumb_ur": "اسکردو: کے ٹو کا دروازہ", "place": "Skardu, Pakistan"},
      ['35.30,75.63', 'اسکردو', 'PAK', 'گلگت@35.92,74.31', 'دیوسائی@35.03,75.43', 'کے ٹو@35.88,76.51'],
      chapters, sources, 'skardu.json')
