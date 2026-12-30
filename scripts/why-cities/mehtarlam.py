from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("اشوک کے کتبے", "mystery", [
  ("دریاؤں سے بھری سبز وادی، اور ایک چٹان پر بہت پرانی تحریر۔", "दरियाओं से भरी सब्ज़ वादी, और एक चट्टान पर बहुत पुरानी तहरीर।", "green river valley between rocky mountains, morning", 0, S),
  ("آج ہم چلیں گے مہترلام کی سیر پر۔", "आज हम चलेंगे मेहतरलाम की सैर पर।", "aerial view of a town in a green valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مہترلام افغانستان کے مشرق میں صوبہ لغمان کا صدر مقام ہے۔", "मेहतरलाम अफ़ग़ानिस्तान के मशरिक़ में सूबा लग़मान का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہاں علینگار اور علیشنگ کے دریا ملتے ہیں۔ آبادی کے پکے اعداد نہیں ملتے۔", "यहाँ अलीनगार और अलीशंग के दरिया मिलते हैं। आबादी के पक्के अदद नहीं मिलते।", "two mountain rivers joining, wide shot", 0, {"hit": True}),
 ]),
 ("پرانی تحریر", "epic", [
  ("لغمان میں چٹانوں پر شہنشاہ اشوک کے زمانے کے کتبے ملے، آرامی زبان میں۔", "लग़मान में चट्टानों पर शहंशाह अशोक के ज़माने के कतबे मिले, आरामी ज़बान में।", "ancient inscription carved on a boulder, close-up", 0, {"label": "Laghman inscriptions", "hit": True}),
  ("اشوک کے کتبے ہم مانسہرہ میں بھی دیکھ چکے ہیں۔", "अशोक के कतबे हम मानसेहरा में भी देख चुके हैं।", "MAP", 0, {}),
  ("لغمان کی وادیوں میں چاول، گنا اور مالٹے اگتے ہیں۔", "लग़मान की वादियों में चावल, गन्ना और माल्टे उगते हैं।", "rice terraces by a river, farmers seen from a distance", 1, {}),
 ]),
 ("خدا حافظ مہترلام", "emotional", [
  ("سبز وادی، دو دریا، اور پتھر پر لکھی تاریخ۔", "सब्ज़ वादी, दो दरिया, और पत्थर पर लिखी तारीख़।", "river valley at sunset", 0, {}),
  ("یہ تھا مہترلام۔", "यह था मेहतरलाम।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Mehtar Lam (Laghman capital; rivers)", "https://en.wikipedia.org/wiki/Mehtar_Lam"),
 ("Wikipedia, Laghman inscriptions (Ashoka, Aramaic)", "https://en.wikipedia.org/wiki/Laghman_inscriptions"),
 ("Wikipedia, Laghman Province (crops)", "https://en.wikipedia.org/wiki/Laghman_Province"),
]

build({"title": "Mehtarlam ki Sair: Ashok ke Katbe | مہترلام کی سیر: اشوک کے کتبے",
       "title_ur": "مہترلام کی سیر: اشوک کے کتبے", "thumb_ur": "مہترلام", "place": "Mehtar Lam, Afghanistan"},
      ['34.65,70.21', 'مہترلام', 'AFG', 'جلال آباد@34.44,70.44', 'کابل@34.53,69.17', 'مانسہرہ@34.33,73.20'],
      chapters, sources, 'mehtarlam.json')
