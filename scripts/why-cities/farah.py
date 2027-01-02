from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("صحرا کا دریا", "mystery", [
  ("ایک خشک صحرا، اور اس کے بیچ ایک دریا کے کنارے سبز پٹی۔", "एक ख़ुश्क सहरा, और उसके बीच एक दरिया के किनारे सब्ज़ पट्टी।", "green strip along a river through a dry desert, morning", 0, S),
  ("آج ہم چلیں گے فراہ کی سیر پر۔", "आज हम चलेंगे फ़राह की सैर पर।", "aerial view of a desert town by a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("فراہ افغانستان کے مغرب میں صوبہ فراہ کا صدر مقام ہے، ایران کی سرحد کے قریب۔", "फ़राह अफ़ग़ानिस्तान के मग़रिब में सूबा फ़राह का सदर मक़ाम है, ईरान की सरहद के क़रीब।", "MAP", 0, {}),
  ("شہر دریائے فراہ کے کنارے بسا ہے۔", "शहर दरिया-ए-फ़राह के किनारे बसा है।", "river with reeds and mud houses on the bank", 0, {"hit": True}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "dusty street, people seen from behind", 1, {}),
 ]),
 ("پرانا قلعہ", "epic", [
  ("شہر کے پاس مٹی کے ایک بہت بڑے پرانے قلعے کے کھنڈر ہیں۔", "शहर के पास मिट्टी के एक बहुत बड़े पुराने क़िले के खंडहर हैं।", "huge ruined mud brick fortress walls in a desert", 0, {"hit": True}),
  ("یہ علاقہ صدیوں سے ہرات اور قندھار کے بیچ کے راستے پر رہا ہے۔", "यह इलाक़ा सदियों से हेरात और कंधार के बीच के रास्ते पर रहा है।", "MAP", 0, {}),
 ]),
 ("گرم موسم", "upbeat", [
  ("یہاں گرمیاں بہت گرم اور خشک ہوتی ہیں، اور کھیتی دریا کے پانی پر چلتی ہے۔", "यहाँ गर्मियाँ बहुत गर्म और ख़ुश्क होती हैं, और खेती दरिया के पानी पर चलती है।", "irrigated wheat fields next to desert, farmers seen from a distance", 1, {"hit": True}),
 ]),
 ("خدا حافظ فراہ", "emotional", [
  ("صحرا، دریا، اور مٹی کا پرانا قلعہ۔", "सहरा, दरिया, और मिट्टी का पुराना क़िला।", "desert at sunset", 0, {}),
  ("یہ تھا فراہ۔", "यह था फ़राह।", "desert town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Farah, Afghanistan (province capital; Farah River; old citadel; climate)", "https://en.wikipedia.org/wiki/Farah,_Afghanistan"),
 ("Wikipedia, Farah Province (near Iran; agriculture)", "https://en.wikipedia.org/wiki/Farah_Province"),
]

build({"title": "Farah ki Sair: Sehra ka Darya | فراہ کی سیر: صحرا کا دریا",
       "title_ur": "فراہ کی سیر: صحرا کا دریا", "thumb_ur": "فراہ", "place": "Farah, Afghanistan"},
      ['32.37,62.11', 'فراہ', 'AFG', 'ہرات@34.35,62.20', 'قندھار@31.61,65.70', 'زرنج@30.96,61.86'],
      chapters, sources, 'farah.json')
