from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کپاس اور دریا", "mystery", [
  ("سفید کپاس کے کھیت، ایک سبز وادی، اور شمال میں ایک بڑا دریا۔", "सफ़ेद कपास के खेत, एक सब्ज़ वादी, और उत्तर में एक बड़ा दरिया।", "cotton fields in a green valley, morning light", 0, S),
  ("یہاں کبھی افغانستان کی ایک بڑی کپاس کمپنی بنی تھی۔", "यहाँ कभी अफ़ग़ानिस्तान की एक बड़ी कपास कंपनी बनी थी।", "old factory buildings with chimneys, dusty light", 0, {"hit": True}),
  ("آج ہم چلیں گے قندوز کی سیر پر۔", "आज हम चलेंगे क़ुंदुज़ की सैर पर।", "aerial view of a farming city by a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("قندوز افغانستان کے شمال میں، صوبہ قندوز کا صدر مقام ہے، اور دریائے قندوز اس کے پاس سے گزرتا ہے۔", "क़ुंदुज़ अफ़ग़ानिस्तान के उत्तर में, सूबा क़ुंदुज़ का सदर मक़ाम है, और दरिया-ए-क़ुंदुज़ इसके पास से गुज़रता है।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے، اس لیے ہم کوئی عدد نہیں بتا رہے۔", "आबादी के पक्के अदद नहीं मिलते, इसलिए हम कोई अदद नहीं बता रहे।", "market street, people seen from behind", 1, {}),
 ]),
 ("سپین زر", "epic", [
  ("انیس سو تیس کی دہائی میں یہاں سپین زر نام کی کپاس کمپنی بنی۔", "उन्नीस सौ तीस की दहाई में यहाँ स्पिन ज़र नाम की कपास कंपनी बनी।", "vintage cotton gin machinery, close-up", 0, {"label": "Spinzar", "stamp": "1930s", "hit": True}),
  ("اسی کمپنی کے ساتھ قندوز ایک چھوٹے قصبے سے بڑا شہر بنتا گیا۔", "इसी कंपनी के साथ क़ुंदुज़ एक छोटे क़स्बे से बड़ा शहर बनता गया।", "old town streets with trees, wide shot", 0, {}),
 ]),
 ("آمو کا پل", "upbeat", [
  ("شمال میں شیر خان بندر پر دریائے آمو کے اوپر ایک پل ہے، جو تاجکستان سے ملاتا ہے۔", "उत्तर में शेर ख़ान बंदर पर दरिया-ए-आमू के ऊपर एक पुल है, जो ताजिकिस्तान से मिलाता है।", "long modern bridge over a wide river, wide shot", 0, {"label": "Shir Khan Bandar", "hit": True}),
  ("یہ پل دو ہزار سات میں کھلا۔", "यह पुल दो हज़ार सात में खुला।", "MAP", 0, {"stamp": "2007"}),
  ("وادی کے کھیتوں میں گندم، چاول اور کپاس اگتی ہے۔", "वादी के खेतों में गेहूँ, चावल और कपास उगती है।", "farmers in rice fields seen from a distance", 1, {}),
 ]),
 ("خدا حافظ قندوز", "emotional", [
  ("کپاس کے کھیت، اور دریا کی طرف جاتی سڑک۔", "कपास के खेत, और दरिया की तरफ़ जाती सड़क।", "river valley at sunset", 0, {}),
  ("یہ تھا قندوز۔", "यह था क़ुंदुज़।", "farming town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Kunduz (province capital; Kunduz River; Spinzar; agriculture)", "https://en.wikipedia.org/wiki/Kunduz"),
 ("Wikipedia, Spinzar Cotton Company (founded in the 1930s in Kunduz)", "https://en.wikipedia.org/wiki/Spinzar_Cotton_Company"),
 ("Wikipedia, Tajik–Afghan Friendship Bridge (Sher Khan Bandar, opened 2007)", "https://en.wikipedia.org/wiki/Tajik%E2%80%93Afghan_Friendship_Bridge"),
]

build({"title": "Kunduz ki Sair: Kapaas aur Darya | قندوز کی سیر: کپاس اور دریا",
       "title_ur": "قندوز کی سیر: کپاس اور دریا", "thumb_ur": "قندوز", "place": "Kondoz, Afghanistan"},
      ['36.73,68.87', 'قندوز', 'AFG', 'شیر خان بندر@37.18,68.62', 'کابل@34.53,69.17', 'مزار شریف@36.70,67.11'],
      chapters, sources, 'kondoz.json')
