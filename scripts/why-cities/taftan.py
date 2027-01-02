from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پاکستان کا مغربی دروازہ", "mystery", [
  ("بلوچستان کا سنسان صحرا، دور تک ریت اور پتھر، اور آخر میں ایران کی سرحد۔", "बलूचिस्तान का सुनसान सहरा, दूर तक रेत और पत्थर, और आख़िर में ईरान की सरहद।", "vast empty desert with a road to the horizon, morning", 0, S),
  ("یہاں پاکستان کا سب سے مغربی ریلوے اسٹیشن ہے۔", "यहाँ पाकिस्तान का सबसे मग़रिबी रेलवे स्टेशन है।", "lonely railway station in the desert", 0, {"hit": True}),
  ("آج ہم چلیں گے تفتان کی سیر پر۔", "आज हम चलेंगे तफ़्तान की सैर पर।", "aerial view of a desert border town, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("تفتان بلوچستان کے ضلع چاغی کا ایک سڑک اور ریل کا قصبہ ہے، اور ایران کے ساتھ پاکستان کی ایک سرحدی گزرگاہ۔", "तफ़्तान बलूचिस्तान के ज़िले चाग़ी का एक सड़क और रेल का क़स्बा है, और ईरान के साथ पाकिस्तान की एक सरहदी गुज़रगाह।", "MAP", 0, {}),
  ("سرحد کے اس پار ایران کا قصبہ میرجاوہ ہے۔", "सरहद के उस पार ईरान का क़स्बा मीरजावा है।", "MAP", 0, {"hit": True}),
  ("ایک ذریعہ اس کی آبادی تقریباً ساڑھے اٹھارہ ہزار بتاتا ہے، لیکن یہ کس سال کی ہے، یہ واضح نہیں۔", "एक ज़रिया इसकी आबादी तक़रीबन साढ़े अठारह हज़ार बताता है, लेकिन यह किस साल की है, यह वाज़ेह नहीं।", "border town street, people seen from far", 1, {"stamp": "~18,510"}),
 ]),
 ("ریل کی آخری منزل", "epic", [
  ("کوہ تفتان ریلوے اسٹیشن پاکستان کا سب سے مغربی اسٹیشن، اور ایران کی سرحد سے پہلے آخری اسٹیشن ہے۔", "कोहे तफ़्तान रेलवे स्टेशन पाकिस्तान का सबसे मग़रिबी स्टेशन, और ईरान की सरहद से पहले आख़िरी स्टेशन है।", "railway tracks disappearing into desert", 0, {"label": "Koh-e-Taftan station", "hit": True}),
  ("کوئٹہ تفتان لائن انیس سو چالیس سے ایران کے شہر زاہدان تک جاتی ہے۔", "क्वेटा तफ़्तान लाइन उन्नीस सौ चालीस से ईरान के शहर ज़ाहिदान तक जाती है।", "old train crossing desert, sepia", 0, {"stamp": "1940"}),
  ("یاد رہے، نوکنڈی کی سیر ہم پہلے کر چکے ہیں، جو اسی لائن پر ہے۔", "याद रहे, नोकुंडी की सैर हम पहले कर चुके हैं, जो इसी लाइन पर है।", "MAP", 0, {}),
 ]),
 ("دھواں دیتا پہاڑ", "upbeat", [
  ("قصبے کا نام ایران کے ایک آتش فشاں پہاڑ کوہ تفتان سے جڑا ہے، جو سرحد کے اس پار تقریباً باسٹھ کلومیٹر دور ہے۔", "क़स्बे का नाम ईरान के एक आतिश फ़िशाँ पहाड़ कोहे तफ़्तान से जुड़ा है, जो सरहद के उस पार तक़रीबन बासठ किलोमीटर दूर है।", "distant volcano with steam plumes over desert", 0, {"stamp": "62 km", "hit": True}),
  ("اس پہاڑ سے بھاپ نکلتی رہتی ہے، جو دور سے نظر آتی ہے۔", "इस पहाड़ से भाप निकलती रहती है, जो दूर से नज़र आती है।", "volcano summit with fumaroles", 0, {}),
 ]),
 ("خدا حافظ تفتان", "emotional", [
  ("صحرا کے آخر میں، پاکستان کا مغربی دروازہ۔", "सहरा के आख़िर में, पाकिस्तान का मग़रिबी दरवाज़ा।", "desert at sunset", 0, {}),
  ("یہ تھا تفتان۔", "यह था तफ़्तान।", "border town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Taftan, Pakistan (Chagai; border crossing)", "https://en.wikipedia.org/wiki/Taftan,_Pakistan"),
 ("Wikipedia, Koh-e-Taftan railway station (westernmost)", "https://en.wikipedia.org/wiki/Koh-e-Taftan_railway_station"),
 ("Wikipedia, Quetta–Taftan Railway Line (to Zahedan since 1940)", "https://en.wikipedia.org/wiki/Quetta%E2%80%93Taftan_Railway_Line"),
 ("Smithsonian Global Volcanism Program, Taftan", "https://volcano.si.edu/volcano.cfm?vn=232050"),
]

build({"title": "Taftan ki Sair: Pakistan ka Maghribi Darwaza | تفتان کی سیر: پاکستان کا مغربی دروازہ",
       "title_ur": "تفتان کی سیر: پاکستان کا مغربی دروازہ", "thumb_ur": "تفتان", "place": "Taftan, Pakistan"},
      ['28.95,61.59', 'تفتان', 'PAK', 'نوکنڈی@28.82,62.75', 'زاہدان@29.50,60.86', 'میرجاوہ@29.02,61.45'],
      chapters, sources, 'taftan.json')
