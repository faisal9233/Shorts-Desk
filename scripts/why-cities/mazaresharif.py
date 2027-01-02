from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("نیلی مسجد کا شہر", "mystery", [
  ("نیلی ٹائلوں کی ایک عمارت، اور اس کے صحن میں سینکڑوں سفید کبوتر۔", "नीली टाइलों की एक इमारत, और उसके सहन में सैकड़ों सफ़ेद कबूतर।", "white pigeons flying over a courtyard of a blue tiled mosque", 0, S),
  ("یہ شہر اسی عمارت کے گرد بسا ہے۔", "यह शहर इसी इमारत के गिर्द बसा है।", "blue domes above city rooftops, morning", 0, {"hit": True}),
  ("آج ہم چلیں گے مزار شریف کی سیر پر۔", "आज हम चलेंगे मज़ार-ए-शरीफ़ की सैर पर।", "aerial view of a flat city with a blue mosque in the center, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مزار شریف افغانستان کے شمال میں صوبہ بلخ کا صدر مقام ہے۔", "मज़ार-ए-शरीफ़ अफ़ग़ानिस्तान के उत्तर में सूबा बल्ख़ का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ ملک کے بڑے شہروں میں سے ایک ہے۔ آبادی کے پکے اعداد نہیں ملتے۔", "यह मुल्क के बड़े शहरों में से एक है। आबादी के पक्के अदद नहीं मिलते।", "wide street with traffic, people seen from behind", 1, {"hit": True}),
 ]),
 ("روضہ", "epic", [
  ("شہر کا نام ہی اس کی پہچان ہے: مزار شریف، یعنی ایک مقدس مزار۔", "शहर का नाम ही उसकी पहचान है: मज़ार-ए-शरीफ़, यानी एक मुक़द्दस मज़ार।", "blue tiled shrine entrance, close-up of tile patterns", 0, {"hit": True}),
  ("یہ نیلی مسجد پندرہویں صدی میں بنی، اور بعد میں کئی بار سنواری گئی۔", "यह नीली मस्जिद पंद्रहवीं सदी में बनी, और बाद में कई बार सँवारी गई।", "blue mosque at golden hour, wide shot", 0, {"label": "Blue Mosque", "stamp": "15th century"}),
  ("اس کے صحن کے سفید کبوتر بہت مشہور ہیں۔", "इसके सहन के सफ़ेद कबूतर बहुत मशहूर हैं।", "flock of white pigeons on marble paving", 0, {}),
 ]),
 ("نوروز", "upbeat", [
  ("یہاں نوروز، یعنی بہار کا نیا سال، بڑے میلے کے ساتھ منایا جاتا ہے۔", "यहाँ नौरोज़, यानी बहार का नया साल, बड़े मेले के साथ मनाया जाता है।", "crowd at a spring festival seen from far behind, flags", 1, {"hit": True}),
  ("آس پاس کے میدانوں میں بہار میں سرخ گل لالہ کھلتے ہیں۔", "आस पास के मैदानों में बहार में सुर्ख़ गुल-ए-लाला खिलते हैं।", "field of wild red tulips on green hills", 0, {}),
 ]),
 ("دریا کی سرحد", "suspense", [
  ("شمال میں دریائے آمو کے پار ازبکستان ہے، اور حیرتان میں دونوں کو ایک پل ملاتا ہے۔", "उत्तर में दरिया-ए-आमू के पार उज़्बेकिस्तान है, और हैरतान में दोनों को एक पुल मिलाता है।", "MAP", 0, {"hit": True}),
  ("اور مغرب میں قدیم شہر بلخ ہے، جس کی سیر ہم جلد کریں گے۔", "और मग़रिब में क़दीम शहर बल्ख़ है, जिसकी सैर हम जल्द करेंगे।", "MAP", 0, {}),
 ]),
 ("خدا حافظ مزار شریف", "emotional", [
  ("نیلی ٹائلیں، سفید کبوتر، اور سرخ گل لالہ۔", "नीली टाइलें, सफ़ेद कबूतर, और सुर्ख़ गुल-ए-लाला।", "blue mosque at dusk with pigeons", 0, {}),
  ("یہ تھا مزار شریف۔", "यह था मज़ार-ए-शरीफ़।", "city at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Mazar-i-Sharif (Balkh capital; name; Nowruz; Hairatan bridge)", "https://en.wikipedia.org/wiki/Mazar-i-Sharif"),
 ("Wikipedia, Blue Mosque, Mazar-i-Sharif (15th century; white pigeons)", "https://en.wikipedia.org/wiki/Blue_Mosque,_Mazar-i-Sharif"),
 ("Wikipedia, Afghanistan–Uzbekistan Friendship Bridge (Hairatan)", "https://en.wikipedia.org/wiki/Afghanistan%E2%80%93Uzbekistan_Friendship_Bridge"),
]

build({"title": "Mazar-e-Sharif ki Sair: Neeli Masjid ka Shehar | مزار شریف کی سیر: نیلی مسجد کا شہر",
       "title_ur": "مزار شریف کی سیر: نیلی مسجد کا شہر", "thumb_ur": "مزار شریف", "place": "Mazar-e Sharif, Afghanistan"},
      ['36.70,67.11', 'مزار شریف', 'AFG', 'بلخ@36.76,66.90', 'حیرتان@37.22,67.42', 'کابل@34.53,69.17'],
      chapters, sources, 'mazaresharif.json')
