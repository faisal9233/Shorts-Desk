from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("اونچی وادی", "mystery", [
  ("سرد ہوا، اونچے پہاڑ، اور ایک ٹیلے پر مٹی کا پرانا قلعہ۔", "सर्द हवा, ऊँचे पहाड़, और एक टीले पर मिट्टी का पुराना क़िला।", "old mud fort on a mound in a high mountain valley, morning", 0, S),
  ("آج ہم چلیں گے گردیز کی سیر پر۔", "आज हम चलेंगे गर्देज़ की सैर पर।", "aerial view of a highland town, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("گردیز افغانستان کے مشرق میں صوبہ پکتیا کا صدر مقام ہے۔", "गर्देज़ अफ़ग़ानिस्तान के मशरिक़ में सूबा पकतिया का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ سمندر سے تقریباً دو ہزار تین سو میٹر کی اونچائی پر ہے، اس لیے سردیاں بہت سخت ہوتی ہیں۔", "यह समंदर से तक़रीबन दो हज़ार तीन सौ मीटर की ऊँचाई पर है, इसलिए सर्दियाँ बहुत सख़्त होती हैं।", "snow covered fields and mud houses", 0, {"stamp": "~2,300 m", "hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "town street, people seen from behind", 1, {}),
 ]),
 ("بالا حصار", "epic", [
  ("شہر کے بیچ میں ایک پرانا قلعہ ہے، جسے یہاں بھی بالا حصار کہتے ہیں۔", "शहर के बीच में एक पुराना क़िला है, जिसे यहाँ भी बाला हिसार कहते हैं।", "large mud brick fortress with towers", 0, {"label": "Bala Hissar", "hit": True}),
  ("گردیز صدیوں سے کابل اور جنوب کے علاقوں کے بیچ راستے پر رہا ہے۔", "गर्देज़ सदियों से काबुल और दक्षिण के इलाक़ों के बीच रास्ते पर रहा है।", "MAP", 0, {}),
 ]),
 ("پہاڑی زندگی", "upbeat", [
  ("آس پاس کے دیہات میں گندم، آلو اور پھل اگائے جاتے ہیں۔", "आस पास के देहात में गेहूँ, आलू और फल उगाए जाते हैं।", "terraced fields below mountains, farmers seen from a distance", 1, {"hit": True}),
 ]),
 ("خدا حافظ گردیز", "emotional", [
  ("سرد ہوا، اونچے پہاڑ، اور پرانا قلعہ۔", "सर्द हवा, ऊँचे पहाड़, और पुराना क़िला।", "mountains at sunset", 0, {}),
  ("یہ تھا گردیز۔", "यह था गर्देज़।", "highland town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Gardez (Paktia capital; elevation; fortress)", "https://en.wikipedia.org/wiki/Gardez"),
 ("Wikipedia, Paktia Province (agriculture)", "https://en.wikipedia.org/wiki/Paktia_Province"),
]

build({"title": "Gardez ki Sair: Oonchi Wadi | گردیز کی سیر: اونچی وادی",
       "title_ur": "گردیز کی سیر: اونچی وادی", "thumb_ur": "گردیز", "place": "Gardiz, Afghanistan"},
      ['33.60,69.22', 'گردیز', 'AFG', 'کابل@34.53,69.17', 'غزنی@33.55,68.42', 'خوست@33.34,69.92'],
      chapters, sources, 'gardiz.json')
