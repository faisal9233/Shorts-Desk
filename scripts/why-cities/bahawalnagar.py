from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("روجھاں والی", "mystery", [
  ("اٹھارہ سو چورانوے کے آس پاس صحرا کے کنارے ایک ریلوے سٹیشن کھلا۔ نام تھا، روجھاں والی۔", "अठारह सौ चौरानवे के आस पास सहरा के किनारे एक रेलवे स्टेशन खुला। नाम था, रोझाँ वाली।", "small old railway station in dry desert land, sepia photograph look", 0, {**S, "label": "روجھاں والی"}),
  ("آس پاس ایک چھوٹی سی بستی تھی، اور سامنے دور تک ریت۔", "आस पास एक छोटी सी बस्ती थी, और सामने दूर तक रेत।", "tiny village of mud houses at the edge of sand dunes", 0, {"hit": True}),
  ("پھر ایک دن ایک نواب یہاں آیا، اور اس بستی کا نام ہمیشہ کے لیے بدل گیا۔", "फिर एक दिन एक नवाब यहाँ आया, और इस बस्ती का नाम हमेशा के लिए बदल गया।", "royal procession with camels arriving at a desert town, painting style", 0, {}),
  ("آج ہم چلیں گے بہاولنگر کی سیر پر۔", "आज हम चलेंगे बहावलनगर की सैर पर।", "aerial view of a town between green fields and desert, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بہاولنگر جنوبی پنجاب میں ضلع بہاولنگر کا صدر مقام ہے، بھارت کی سرحد کے قریب۔", "बहावलनगर दक्षिणी पंजाब में ज़िला बहावलनगर का सदर मक़ाम है, भारत की सरहद के क़रीब।", "MAP", 0, {}),
  ("دریائے ستلج شہر کے شمال میں تقریباً چھ میل کے فاصلے سے گزرتا ہے۔", "दरियाए सतलज शहर के उत्तर में तक़रीबन छह मील के फ़ासले से गुज़रता है।", "wide river with sandbanks and fields, morning haze", 0, {"label": "دریائے ستلج"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ بیالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख बयालीस हज़ार थी।", "busy town bazaar with shops and rickshaws, people seen from far", 1, {"stamp": "241,873", "hit": True}),
  ("اور پورے ضلع کی آبادی پینتیس لاکھ سے زیادہ ہے۔", "और पूरे ज़िले की आबादी पैंतीस लाख से ज़्यादा है।", "villages and fields stretching to the horizon, aerial", 0, {"stamp": "3,550,342"}),
 ]),
 ("نواب کا نام", "epic", [
  ("ریاست بہاولپور کے نواب بہاول خان پنجم انیس سو چار میں یہاں آئے۔", "रियासत बहावलपुर के नवाब बहावल ख़ान पंजुम उन्नीस सौ चार में यहाँ आए।", "nawab in royal attire seen from far on a decorated balcony, painting style", 0, {"stamp": "1904", "hit": True}),
  ("ایک روایت کے مطابق لوگوں نے نواب سے اجازت مانگی کہ شہر کا نام ان کے نام پر رکھ دیا جائے، اور انہوں نے مان لیا۔", "एक रिवायत के मुताबिक़ लोगों ने नवाब से इजाज़त माँगी कि शहर का नाम उनके नाम पर रख दिया जाए, और उन्होंने मान लिया।", "crowd seen from far welcoming a royal guest with garlands, painting style", 1, {}),
  ("یوں روجھاں والی بن گیا بہاولنگر، یعنی بہاول کا شہر۔", "यूँ रोझाँ वाली बन गया बहावलनगर, यानी बहावल का शहर।", "old station signboard being changed, sepia close up", 0, {"label": "بہاول + نگر"}),
  ("ریلوے سٹیشن کا نام بھی بدلا اور یہ بہاولنگر جنکشن کہلایا۔ اس کی تاریخ پر ذرائع میں تھوڑا فرق ہے۔", "रेलवे स्टेशन का नाम भी बदला और यह बहावलनगर जंक्शन कहलाया। इसकी तारीख़ पर ज़राए में थोड़ा फ़र्क़ है।", "steam train at a junction station, sepia", 0, {}),
  ("ضلع کی سرکاری ویب سائٹ کے مطابق سترہ سو تئیس سے انیس سو سینتالیس تک یہ علاقہ ریاست بہاولپور کا حصہ رہا۔", "ज़िले की सरकारी वेबसाइट के मुताबिक़ सत्रह सौ तेईस से उन्नीस सौ सैंतालीस तक यह इलाक़ा रियासत बहावलपुर का हिस्सा रहा।", "MAP", 0, {"stamp": "1723–1947"}),
 ]),
 ("ریت اور نہریں", "upbeat", [
  ("ضلع کا ایک حصہ چولستان کے صحرا میں ہے، جہاں ریت کے ٹیلے اور اونٹ نظر آتے ہیں۔", "ज़िले का एक हिस्सा चोलिस्तान के सहरा में है, जहाँ रेत के टीले और ऊँट नज़र आते हैं।", "camels walking across golden sand dunes at sunset", 0, {"label": "چولستان", "hit": True}),
  ("دوسری طرف ستلج کی نہروں نے زمین کو ہرا بھرا کر دیا ہے۔", "दूसरी तरफ़ सतलज की नहरों ने ज़मीन को हरा भरा कर दिया है।", "canal flowing between green fields, aerial", 0, {}),
  ("یہاں کے زیادہ تر لوگ کھیتی باڑی سے جڑے ہیں، اور گندم اور کپاس یہاں کی بڑی فصلیں ہیں۔", "यहाँ के ज़्यादा तर लोग खेती बाड़ी से जुड़े हैं, और गेहूँ और कपास यहाँ की बड़ी फ़सलें हैं।", "wheat field and cotton field side by side, morning", 0, {}),
  ("ایک ہی ضلع میں صحرا اور سبزہ، دونوں ساتھ ساتھ۔", "एक ही ज़िले में सहरा और सब्ज़ा, दोनों साथ साथ।", "line where green fields meet sand dunes, aerial", 0, {}),
 ]),
 ("خدا حافظ بہاولنگر", "emotional", [
  ("ایک شہر جو ریلوے سٹیشن سے شروع ہوا، اور ایک نواب کے نام سے پہچانا گیا۔", "एक शहर जो रेलवे स्टेशन से शुरू हुआ, और एक नवाब के नाम से पहचाना गया।", "railway tracks into the desert at sunset", 0, {}),
  ("یہ تھا بہاولنگر۔", "यह था बहावलनगर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Bahawalnagar (Rojhanwali; 1904; 2023: 241,873; Sutlej)", "https://en.wikipedia.org/wiki/Bahawalnagar"),
 ("Wikipedia, Bahawalnagar District (2023: 3,550,342)", "https://en.wikipedia.org/wiki/Bahawalnagar_District"),
 ("District Government Bahawalnagar, Our history (1723–1947)", "https://bahawalnagar.punjab.gov.pk/node/68"),
 ("Pride of Pakistan, Bahawalnagar was originally known as Rojhanwali", "https://www.prideofpakistan.com/pakistan-city-details/Do-you-know-Bahawalnagar-was-originally-known-as-Rojhanwali/30"),
]

build({"title": "Bahawalnagar ki Sair: Nawab ka Shehar | بہاولنگر کی سیر: نواب کا شہر",
       "title_ur": "بہاولنگر کی سیر: نواب کا شہر", "thumb_ur": "بہاولنگر", "place": "Bahawalnagar, Pakistan"},
      ['29.99,73.25', 'بہاولنگر', 'PAK', 'بہاولپور@29.39,71.68', 'فورٹ عباس@29.19,72.85', 'پاکپتن@30.34,73.39'],
      chapters, sources, 'bahawalnagar.json')
