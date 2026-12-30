from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پل کا شہر", "mystery", [
  ("ایک دریا، اس پر ایک پل، اور شمال جنوب کو ملاتی بڑی سڑک۔", "एक दरिया, उस पर एक पुल, और उत्तर दक्षिण को मिलाती बड़ी सड़क।", "bridge over a river in a valley with a highway, morning", 0, S),
  ("اس شہر کا نام ہی ایک پل کے نام پر ہے۔", "इस शहर का नाम ही एक पुल के नाम पर है।", "old stone bridge over a fast river", 0, {"hit": True}),
  ("آج ہم چلیں گے پل خمری کی سیر پر۔", "आज हम चलेंगे पुल-ए-ख़ुमरी की सैर पर।", "aerial view of a valley town along a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("پل خمری افغانستان کے شمال میں صوبہ بغلان کا صدر مقام ہے، دریائے قندوز کے کنارے۔", "पुल-ए-ख़ुमरी अफ़ग़ानिस्तान के उत्तर में सूबा बग़लान का सदर मक़ाम है, दरिया-ए-क़ुंदुज़ के किनारे।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "town street, people seen from behind", 1, {}),
 ]),
 ("بڑی سڑک", "upbeat", [
  ("کابل سے مزار شریف جانے والی سڑک سالنگ سے گزر کر یہیں سے ہو کر جاتی ہے۔", "काबुल से मज़ार-ए-शरीफ़ जाने वाली सड़क सालंग से गुज़र कर यहीं से हो कर जाती है।", "MAP", 0, {"hit": True}),
  ("یہاں سیمنٹ کا ایک بڑا کارخانہ اور دریا پر بجلی گھر بھی ہے۔", "यहाँ सीमेंट का एक बड़ा कारख़ाना और दरिया पर बिजली घर भी है।", "cement factory with silos beside a river", 0, {}),
 ]),
 ("کُشانوں کی یاد", "epic", [
  ("شہر کے شمال میں سرخ کوتل کے کُشان مندر کے کھنڈر ہیں، جن کا ذکر ہم بغلان میں کر چکے ہیں۔", "शहर के उत्तर में सुर्ख़ कोतल के कुशान मंदिर के खंडहर हैं, जिनका ज़िक्र हम बग़लान में कर चुके हैं।", "terraced ancient temple ruins on a hill", 0, {"label": "Surkh Kotal", "hit": True}),
 ]),
 ("خدا حافظ پل خمری", "emotional", [
  ("دریا، پل، اور شمال کی طرف جاتی سڑک۔", "दरिया, पुल, और उत्तर की तरफ़ जाती सड़क।", "river valley at sunset", 0, {}),
  ("یہ تھا پل خمری۔", "यह था पुल-ए-ख़ुमरी।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Pul-e Khumri (Baghlan capital; river; highway; cement; hydropower)", "https://en.wikipedia.org/wiki/Pul-e_Khumri"),
 ("Wikipedia, Surkh Kotal", "https://en.wikipedia.org/wiki/Surkh_Kotal"),
 ("Wikipedia, Salang Tunnel (Kabul to the north)", "https://en.wikipedia.org/wiki/Salang_Tunnel"),
]

build({"title": "Pul-e-Khumri ki Sair: Pul ka Shehar | پل خمری کی سیر: پل کا شہر",
       "title_ur": "پل خمری کی سیر: پل کا شہر", "thumb_ur": "پل خمری", "place": "Pol-e Khomri, Afghanistan"},
      ['35.95,68.70', 'پل خمری', 'AFG', 'بغلان@36.14,68.70', 'سالنگ@35.32,69.03', 'کابل@34.53,69.17'],
      chapters, sources, 'polekhomri.json')
