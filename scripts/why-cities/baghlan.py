from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("چینی اور کھنڈر", "mystery", [
  ("ایک پرانی چینی مل، اور اس کے پاس پہاڑی پر دو ہزار سال پرانا مندر۔", "एक पुरानी चीनी मिल, और उसके पास पहाड़ी पर दो हज़ार साल पुराना मंदिर।", "ruins of terraced stone steps on a dry hill, morning", 0, S),
  ("آج ہم چلیں گے بغلان کی سیر پر۔", "आज हम चलेंगे बग़लान की सैर पर।", "aerial view of a town in a green river valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بغلان افغانستان کے شمال میں صوبہ بغلان کا شہر ہے، دریائے قندوز کی وادی میں۔", "बग़लान अफ़ग़ानिस्तान के उत्तर में सूबा बग़लान का शहर है, दरिया-ए-क़ुंदुज़ की वादी में।", "MAP", 0, {}),
  ("صوبے کا صدر مقام یہ نہیں، بلکہ جنوب میں پل خمری ہے۔", "सूबे का सदर मक़ाम यह नहीं, बल्कि दक्षिण में पुल-ए-ख़ुमरी है।", "MAP", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "small market, people seen from behind", 1, {}),
 ]),
 ("چینی کا کارخانہ", "upbeat", [
  ("انیس سو چالیس کی دہائی میں یہاں چقندر سے چینی بنانے کا کارخانہ لگا۔", "उन्नीस सौ चालीस की दहाई में यहाँ चुक़ंदर से चीनी बनाने का कारख़ाना लगा।", "old sugar factory building with a tall chimney", 0, {"stamp": "1940s", "hit": True}),
  ("یہ ملک کے پہلے بڑے کارخانوں میں سے ایک تھا۔", "यह मुल्क के पहले बड़े कारख़ानों में से एक था।", "sugar beets piled in a field, close-up", 0, {}),
 ]),
 ("سرخ کوتل", "epic", [
  ("قریب ہی سرخ کوتل ہے، جہاں کُشان بادشاہوں کا ایک بڑا مندر ملا۔", "क़रीब ही सुर्ख़ कोतल है, जहाँ कुशान बादशाहों का एक बड़ा मंदिर मिला।", "ancient terraced temple ruins on a red hill", 0, {"label": "Surkh Kotal", "hit": True}),
  ("انیس سو ترانوے میں یہاں ایک کتبہ ملا، جس میں کُشان بادشاہ کنشک کا ذکر ہے۔", "उन्नीस सौ तिरानवे में यहाँ एक कतबा मिला, जिसमें कुशान बादशाह कनिष्क का ज़िक्र है।", "ancient stone tablet with carved script, close-up", 0, {"label": "Rabatak inscription", "stamp": "1993"}),
  ("یاد رہے، کنشک کا دور پشاور سے بھی جڑا ہے، جس کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, कनिष्क का दौर पेशावर से भी जुड़ा है, जिसकी सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ بغلان", "emotional", [
  ("چینی کا کارخانہ، اور پہاڑی پر کُشانوں کی یاد۔", "चीनी का कारख़ाना, और पहाड़ी पर कुशानों की याद।", "valley at sunset", 0, {}),
  ("یہ تھا بغلان۔", "यह था बग़लान।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Baghlan (city; sugar factory; Kunduz River)", "https://en.wikipedia.org/wiki/Baghlan"),
 ("Wikipedia, Surkh Kotal (Kushan temple near Baghlan)", "https://en.wikipedia.org/wiki/Surkh_Kotal"),
 ("Wikipedia, Rabatak inscription (found 1993; Kanishka)", "https://en.wikipedia.org/wiki/Rabatak_inscription"),
]

build({"title": "Baghlan ki Sair: Cheeni aur Khandar | بغلان کی سیر: چینی اور کھنڈر",
       "title_ur": "بغلان کی سیر: چینی اور کھنڈر", "thumb_ur": "بغلان", "place": "Baghlan, Afghanistan"},
      ['36.14,68.70', 'بغلان', 'AFG', 'پل خمری@35.95,68.70', 'قندوز@36.73,68.87', 'سرخ کوتل@36.05,68.60'],
      chapters, sources, 'baghlan.json')
