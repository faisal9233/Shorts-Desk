from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("قالینوں کا قصبہ", "mystery", [
  ("سرخ قالین، قراقلی ٹوپیاں، اور سرحد کے پاس ایک پرانا بازار۔", "सुर्ख़ क़ालीन, क़राक़ुली टोपियाँ, और सरहद के पास एक पुराना बाज़ार।", "red handmade carpets hanging in a market", 0, S),
  ("آج ہم چلیں گے اندخوئی کی سیر پر۔", "आज हम चलेंगे अंदख़ुई की सैर पर।", "aerial view of a flat town on a plain, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("اندخوئی افغانستان کے شمال میں، صوبہ فاریاب میں، ترکمانستان کی سرحد کے قریب ہے۔", "अंदख़ुई अफ़ग़ानिस्तान के उत्तर में, सूबा फ़ारयाब में, तुर्कमानिस्तान की सरहद के क़रीब है।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {}),
 ]),
 ("قراقلی", "epic", [
  ("یہ قصبہ قراقلی کھال کی تجارت کے لیے مشہور رہا ہے۔", "यह क़स्बा क़राक़ुली खाल की तिजारत के लिए मशहूर रहा है।", "curly grey karakul fur, close-up", 0, {"hit": True}),
  ("اسی کھال سے وہ ٹوپی بنتی ہے جسے ہم جناح کیپ یا قراقلی ٹوپی کہتے ہیں۔", "इसी खाल से वह टोपी बनती है जिसे हम जिन्ना कैप या क़राक़ुली टोपी कहते हैं।", "grey karakul hat on a wooden stand", 0, {}),
  ("اور یہاں کے ترکمن قالین بھی دور دور تک جاتے ہیں۔", "और यहाँ के तुर्कमन क़ालीन भी दूर दूर तक जाते हैं।", "hands weaving a carpet on a loom, close-up", 1, {"hit": True}),
 ]),
 ("خدا حافظ اندخوئی", "emotional", [
  ("سرحد کے پاس، قالینوں اور کھالوں کا بازار۔", "सरहद के पास, क़ालीनों और खालों का बाज़ार।", "plain at sunset", 0, {}),
  ("یہ تھا اندخوئی۔", "यह था अंदख़ुई।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Andkhoy (Faryab; near Turkmenistan; karakul and carpets)", "https://en.wikipedia.org/wiki/Andkhoy"),
 ("Wikipedia, Karakul hat (Jinnah cap)", "https://en.wikipedia.org/wiki/Karakul_hat"),
]

build({"title": "Andkhoy ki Sair: Qaleenon ka Qasba | اندخوئی کی سیر: قالینوں کا قصبہ",
       "title_ur": "اندخوئی کی سیر: قالینوں کا قصبہ", "thumb_ur": "اندخوئی", "place": "Andkhvoy, Afghanistan"},
      ['36.93,65.10', 'اندخوئی', 'AFG', 'شبرغان@36.66,65.74', 'میمنہ@35.93,64.77', 'مزار شریف@36.70,67.11'],
      chapters, sources, 'andkhvoy.json')
