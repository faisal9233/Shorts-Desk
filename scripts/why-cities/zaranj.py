from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سیستان کا شہر", "mystery", [
  ("ریت کے طوفان، ایک بہت پرانی سرزمین، اور سرحد کے اس پار ایران۔", "रेत के तूफ़ान, एक बहुत पुरानी सरज़मीन, और सरहद के उस पार ईरान।", "dust storm over a flat desert town, hazy sun", 0, S),
  ("آج ہم چلیں گے زرنج کی سیر پر۔", "आज हम चलेंगे ज़रंज की सैर पर।", "aerial view of a desert border town, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("زرنج افغانستان کے جنوب مغرب میں صوبہ نیمروز کا صدر مقام ہے، بالکل ایران کی سرحد پر۔", "ज़रंज अफ़ग़ानिस्तान के दक्षिण पश्चिम में सूबा नीमरोज़ का सदर मक़ाम है, बिल्कुल ईरान की सरहद पर।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "dusty market, people seen from behind", 1, {}),
 ]),
 ("پرانا نام", "epic", [
  ("زرنج بہت پرانا نام ہے۔ صدیوں پہلے یہ سیستان کے علاقے کا مرکزی شہر تھا۔", "ज़रंज बहुत पुराना नाम है। सदियों पहले यह सीस्तान के इलाक़े का मरकज़ी शहर था।", "ancient ruined mud cities in a desert", 0, {"hit": True}),
  ("دریائے ہلمند کا پانی اسی علاقے میں ہامون جھیلوں میں جا کر ختم ہوتا ہے۔", "दरिया-ए-हेलमंद का पानी इसी इलाक़े में हामून झीलों में जा कर ख़त्म होता है।", "shallow lake with reeds in a desert", 0, {"label": "Hamun lakes"}),
 ]),
 ("نئی سڑک", "upbeat", [
  ("دو ہزار نو میں زرنج سے دلارام تک ایک نئی سڑک بنی، جو اسے ملک کی بڑی شاہراہ سے ملاتی ہے۔", "दो हज़ार नौ में ज़रंज से दिलाराम तक एक नई सड़क बनी, जो इसे मुल्क की बड़ी शाहराह से मिलाती है।", "MAP", 0, {"stamp": "2009", "hit": True}),
  ("اسی لیے یہ سرحدی تجارت کا ایک اہم شہر ہے۔", "इसी लिए यह सरहदी तिजारत का एक अहम शहर है।", "trucks on a desert highway", 0, {}),
 ]),
 ("خدا حافظ زرنج", "emotional", [
  ("صحرا، جھیلیں، اور سرحد کا شہر۔", "सहरा, झीलें, और सरहद का शहर।", "desert at sunset", 0, {}),
  ("یہ تھا زرنج۔", "यह था ज़रंज।", "border town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Zaranj (Nimruz capital; history; border with Iran)", "https://en.wikipedia.org/wiki/Zaranj"),
 ("Wikipedia, Zaranj–Delaram Highway (2009)", "https://en.wikipedia.org/wiki/Zaranj%E2%80%93Delaram_Highway"),
 ("Wikipedia, Hamun Lake (Helmand ends here)", "https://en.wikipedia.org/wiki/Hamun_Lake"),
]

build({"title": "Zaranj ki Sair: Seestan ka Shehar | زرنج کی سیر: سیستان کا شہر",
       "title_ur": "زرنج کی سیر: سیستان کا شہر", "thumb_ur": "زرنج", "place": "Zaranj, Afghanistan"},
      ['30.96,61.86', 'زرنج', 'AFG', 'دلارام@32.16,63.42', 'لشکر گاہ@31.58,64.36', 'فراہ@32.37,62.11'],
      chapters, sources, 'zaranj.json')
