from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("وادی کا سرا", "mystery", [
  ("بلوچستان کے خشک پہاڑوں کے بیچ ایک تنگ وادی ہے۔ اس کے سرے پر، تقریباً بارہ سو میٹر کی بلندی پر، ایک پرانا شہر بسا ہے۔", "बलूचिस्तान के ख़ुश्क पहाड़ों के बीच एक तंग वादी है। इसके सिरे पर, तक़रीबन बारह सौ मीटर की बुलंदी पर, एक पुराना शहर बसा है।", "narrow valley between dry brown mountains with a town at its head", 0, {**S, "stamp": "1,237 m"}),
  ("تقریباً تیرہ سو سال پہلے یہ ایک پورے صوبے کا دارالحکومت تھا۔", "तक़रीबन तेरह सौ साल पहले यह एक पूरे सूबे का दारुल हुकूमत था।", "ancient mud city walls in a mountain valley, painting style", 0, {"hit": True}),
  ("آج ہم چلیں گے خضدار کی سیر پر۔", "आज हम चलेंगे ख़ुज़दार की सैर पर।", "aerial view of a town in a wide mountain valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("خضدار بلوچستان کا ایک بڑا شہر اور ضلع خضدار کا صدر مقام ہے۔", "ख़ुज़दार बलूचिस्तान का एक बड़ा शहर और ज़िला ख़ुज़दार का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ کوئٹہ اور کراچی کے بیچ بڑی شاہراہ پر ہے، اسی لیے یہ ایک اہم پڑاؤ ہے۔", "यह क्वेटा और कराची के बीच बड़ी शाहराह पर है, इसी लिए यह एक अहम पड़ाव है।", "highway winding through dry mountains with trucks", 0, {"hit": True}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ اٹھارہ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख अठारह हज़ार थी।", "town bazaar with shops and pickup trucks, people seen from far", 1, {"stamp": "218,112"}),
  ("اور خضدار تحصیل کی آبادی تقریباً تین لاکھ انسٹھ ہزار۔", "और ख़ुज़दार तहसील की आबादी तक़रीबन तीन लाख उनसठ हज़ार।", "scattered villages in a mountain valley, aerial", 0, {"stamp": "359,358"}),
  ("یہ ایک ڈویژن کا مرکز بھی ہے، جس کی آبادی ستائیس لاکھ سے زیادہ ہے۔", "यह एक डिवीज़न का मरकज़ भी है, जिसकी आबादी सत्ताईस लाख से ज़्यादा है।", "MAP", 0, {"stamp": "2,719,964"}),
 ]),
 ("طوران اور قصدار", "epic", [
  ("پرانی کتابوں میں اس شہر کا نام قصدار لکھا ملتا ہے۔", "पुरानी किताबों में इस शहर का नाम क़ुसदार लिखा मिलता है।", "old arabic manuscript map with a city marked, close up", 0, {"label": "قصدار", "hit": True}),
  ("اموی دور میں یہ طوران نام کے صوبے کا دارالحکومت تھا۔ یہ صوبہ اس سے بھی پہلے ساسانی سلطنت کا حصہ تھا۔", "उमवी दौर में यह तूरान नाम के सूबे का दारुल हुकूमत था। यह सूबा इससे भी पहले सासानी सल्तनत का हिस्सा था।", "ancient caravan crossing mountains, painting style", 0, {"label": "طوران"}),
  ("بعد میں یہ خانیت قلات کے جھالاوان صوبے کا مرکزی شہر بنا۔", "बाद में यह ख़ानियत क़लात के झालावान सूबे का मरकज़ी शहर बना।", "old stone fort in a dry mountain landscape", 0, {"label": "جھالاوان"}),
  ("پاکستان بننے کے بعد یہ قلات ضلع کا حصہ رہا، اور انیس سو چوہتر میں اسے الگ ضلع بنا دیا گیا۔", "पाकिस्तान बनने के बाद यह क़लात ज़िले का हिस्सा रहा, और उन्नीस सौ चौहत्तर में इसे अलग ज़िला बना दिया गया।", "MAP", 0, {"stamp": "1974"}),
 ]),
 ("پہاڑوں کا راز", "upbeat", [
  ("خضدار ضلع میں پہاڑوں کے بیچ مولا چھٹوک نام کی ایک جگہ ہے، جو شہر سے تقریباً ایک سو پانچ کلومیٹر دور ہے۔", "ख़ुज़दार ज़िले में पहाड़ों के बीच मूला छटोक नाम की एक जगह है, जो शहर से तक़रीबन एक सौ पाँच किलोमीटर दूर है।", "hidden canyon with turquoise water pools between rocks", 0, {"label": "مولا چھٹوک", "stamp": "~105 km", "hit": True}),
  ("خشک پہاڑوں کے بیچ پانی کی یہ جگہ سیاحوں کو حیران کر دیتی ہے۔", "ख़ुश्क पहाड़ों के बीच पानी की यह जगह सय्याहों को हैरान कर देती है।", "small waterfall falling into a green pool in a rocky gorge", 0, {}),
  ("آس پاس کے علاقے میں لوگ مویشی پالتے ہیں، اور جہاں پانی ہو وہاں کھیتی کرتے ہیں۔", "आस पास के इलाक़े में लोग मवेशी पालते हैं, और जहाँ पानी हो वहाँ खेती करते हैं।", "herder seen from far with goats on a mountain slope", 1, {}),
 ]),
 ("خدا حافظ خضدار", "emotional", [
  ("ایک شہر جو کبھی طوران کا دارالحکومت تھا، اور آج بھی بلوچستان کے راستوں کا ایک بڑا پڑاؤ ہے۔", "एक शहर जो कभी तूरान का दारुल हुकूमत था, और आज भी बलूचिस्तान के रास्तों का एक बड़ा पड़ाव है।", "mountains at sunset over a valley", 0, {}),
  ("یہ تھا خضدار۔", "यह था ख़ुज़दार।", "valley town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Khuzdar (1,237 m; 2023: 218,112; Turan; Jhalawan)", "https://en.wikipedia.org/wiki/Khuzdar"),
 ("Wikipedia, Khuzdar District (created 1974)", "https://en.wikipedia.org/wiki/Khuzdar_District"),
 ("Wikipedia, Khuzdar Tehsil (2023: 359,358)", "https://en.wikipedia.org/wiki/Khuzdar_Tehsil"),
 ("Wikipedia, Khuzdar Division (2023: 2,719,964)", "https://en.wikipedia.org/wiki/Khuzdar_Division"),
 ("Balochistan High Court, Khuzdar district history", "https://bhc.gov.pk/district-judiciary/khuzdar/introduction/history"),
 ("Wikipedia, Moola Chotok", "https://en.wikipedia.org/wiki/Moola_Chotok"),
]

build({"title": "Khuzdar ki Sair: Turan ka Darul Hukumat | خضدار کی سیر: طوران کا دارالحکومت",
       "title_ur": "خضدار کی سیر: طوران کا دارالحکومت", "thumb_ur": "خضدار", "place": "Khuzdar, Pakistan"},
      ['27.80,66.61', 'خضدار', 'PAK', 'قلات@29.03,66.59', 'کوئٹہ@30.18,67.00', 'کراچی@24.86,67.01'],
      chapters, sources, 'khuzdar.json')
