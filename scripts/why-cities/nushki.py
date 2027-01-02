from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سنہرے صحرا کا شہر", "mystery", [
  ("سنہری ریت کے ٹیلے، دور تک پھیلے ہوئے۔ اور ان کے کنارے ایک شہر۔", "सुनहरी रेत के टीले, दूर तक फैले हुए। और उनके किनारे एक शहर।", "golden sand dunes at the edge of a town, morning", 0, S),
  ("اسے سنہرے صحراؤں کا شہر بھی کہا جاتا ہے۔", "इसे सुनहरे सहराओं का शहर भी कहा जाता है।", "wind ripples on golden sand", 0, {"hit": True}),
  ("آج ہم چلیں گے نوشکی کی سیر پر۔", "आज हम चलेंगे नोशकी की सैर पर।", "aerial view of a desert town with mountains behind, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("نوشکی بلوچستان کا ایک شہر، اور ضلع نوشکی کا صدر مقام ہے، کوئٹہ کے مغرب میں۔", "नोशकी बलूचिस्तान का एक शहर, और ज़िला नोशकी का सदर मक़ाम है, क्वेटा के मग़रिब में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ساڑھے اڑتالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन साढ़े अड़तालीस हज़ार थी।", "desert town bazaar, people seen from far", 1, {"stamp": "48,572", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً دو لاکھ آٹھ ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन दो लाख आठ हज़ार।", "scattered villages in a desert, aerial", 0, {"stamp": "207,834"}),
  ("یاد رہے، کوئٹہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, क्वेटा की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("ایک تنہا ریل", "epic", [
  ("پندرہ نومبر انیس سو پانچ کو کوئٹہ سے نوشکی تک ریلوے لائن کھلی۔", "पंद्रह नवंबर उन्नीस सौ पाँच को क्वेटा से नोशकी तक रेलवे लाइन खुली।", "old steam train crossing a desert, sepia", 0, {"stamp": "15 Nov 1905", "hit": True}),
  ("بعد میں یہ لائن آگے تفتان، اور انیس سو چالیس سے ایران کے شہر زاہدان تک جانے لگی۔", "बाद में यह लाइन आगे तफ़्तान, और उन्नीस सौ चालीस से ईरान के शहर ज़ाहिदान तक जाने लगी।", "MAP", 0, {"label": "Quetta → Nushki → Taftan → Zahedan"}),
  ("ریل کے ایک پرانے بیان کے مطابق یہ راستہ لمبے صحراؤں سے گزرتا ہے، جہاں تیز کالے پتھر اور ریت ہی ریت ہے۔", "रेल के एक पुराने बयान के मुताबिक़ यह रास्ता लंबे सहराओं से गुज़रता है, जहाँ तेज़ काले पत्थर और रेत ही रेत है।", "railway track through black stony desert", 0, {}),
 ]),
 ("وسطی ایشیا کا دروازہ", "upbeat", [
  ("انگریز دور میں نوشکی وسطی ایشیا کی طرف جانے والی مہموں کا ایک نقطہ آغاز تھا۔", "अंग्रेज़ दौर में नोशकी वस्ती एशिया की तरफ़ जाने वाली मुहिमों का एक नुक़्ता-ए-आग़ाज़ था।", "old explorers' camel caravan in a desert, painting style", 0, {"hit": True}),
  ("آج بھی یہاں سے ایران کی طرف جانے والا راستہ گزرتا ہے۔", "आज भी यहाँ से ईरान की तरफ़ जाने वाला रास्ता गुज़रता है।", "long desert highway with trucks", 0, {}),
 ]),
 ("خدا حافظ نوشکی", "emotional", [
  ("سنہری ریت کے کنارے ایک شہر، جہاں سے صحرا کا لمبا سفر شروع ہوتا ہے۔", "सुनहरी रेत के किनारे एक शहर, जहाँ से सहरा का लंबा सफ़र शुरू होता है।", "golden dunes at sunset", 0, {}),
  ("یہ تھا نوشکی۔", "यह था नोशकी।", "desert town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Nushki (2023: 48,572; British exploration; golden deserts)", "https://en.wikipedia.org/wiki/Nushki"),
 ("Wikipedia, Nushki District (2023: 207,834)", "https://en.wikipedia.org/wiki/Nushki_District"),
 ("FIBIS, Trans-Baluchistan Railway (Quetta–Nushki opened 15 Nov 1905)", "https://wiki.fibis.org/w/Quetta-Zahidan_Railway"),
 ("IRFCA, As lonely a line can be: Nushki Extension Railway", "https://irfca.org/articles/lonely-line.html"),
 ("Wikipedia, Taftan, Pakistan (line to Zahedan since 1940)", "https://en.wikipedia.org/wiki/Taftan,_Pakistan"),
]

build({"title": "Nushki ki Sair: Sunehre Sehra ka Shehar | نوشکی کی سیر: سنہرے صحرا کا شہر",
       "title_ur": "نوشکی کی سیر: سنہرے صحرا کا شہر", "thumb_ur": "نوشکی", "place": "Nushki, Pakistan"},
      ['29.55,66.02', 'نوشکی', 'PAK', 'کوئٹہ@30.18,67.00', 'دالبندین@28.89,64.41', 'تفتان@28.96,61.60'],
      chapters, sources, 'nushki.json')
