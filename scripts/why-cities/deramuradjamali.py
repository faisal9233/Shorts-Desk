from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ٹیمپل ڈیرہ", "mystery", [
  ("یہاں کے پرانے لوگ آج بھی اس شہر کو ایک عجیب نام سے پکارتے ہیں: ٹِپُل۔", "यहाँ के पुराने लोग आज भी इस शहर को एक अजीब नाम से पुकारते हैं: टिपुल।", "old man seen from behind on a charpoy in a dusty town street", 1, {**S, "label": "ٹِپُل"}),
  ("یہ لفظ دراصل ایک انگریز افسر کے نام کی بگڑی ہوئی شکل ہے۔", "यह लफ़्ज़ दरअसल एक अंग्रेज़ अफ़सर के नाम की बिगड़ी हुई शक्ल है।", "colonial era officer's tent in flat land, sepia", 0, {"hit": True}),
  ("آج ہم چلیں گے ڈیرہ مراد جمالی کی سیر پر، بلوچستان میں۔", "आज हम चलेंगे डेरा मुराद जमाली की सैर पर, बलूचिस्तान में।", "aerial view of a town among green rice fields in flat land, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ڈیرہ مراد جمالی بلوچستان کے ضلع نصیرآباد کا صدر مقام ہے۔", "डेरा मुराद जमाली बलूचिस्तान के ज़िले नसीराबाद का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ سات ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख सात हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "106,952", "hit": True}),
  ("اور پورے نصیرآباد ضلع کی آبادی تقریباً ساڑھے پانچ لاکھ ہے۔", "और पूरे नसीराबाद ज़िले की आबादी तक़रीबन साढ़े पाँच लाख है।", "villages among fields, aerial", 0, {"stamp": "~565,000"}),
  ("یاد رہے، سندھ کی سرحد کے پار جیکب آباد کی سیر ہم پہلے کر چکے ہیں۔ یہ دونوں شہر سخت گرمی کے لیے جانے جاتے ہیں۔", "याद रहे, सिंध की सरहद के पार जैकबाबाद की सैर हम पहले कर चुके हैं। यह दोनों शहर सख़्त गर्मी के लिए जाने जाते हैं।", "heat haze over a flat plain", 0, {}),
 ]),
 ("نام کی کہانی", "epic", [
  ("اس شہر کا پرانا نام ٹیمپل ڈیرہ تھا، کیپٹن ٹیمپل نام کے ایک انگریز افسر کے نام پر۔", "इस शहर का पुराना नाम टेंपल डेरा था, कैप्टन टेंपल नाम के एक अंग्रेज़ अफ़सर के नाम पर।", "old colonial map with town names, sepia", 0, {"label": "Temple Dera", "hit": True}),
  ("مقامی لوگوں کی زبان میں ٹیمپل بگڑ کر ٹِپُل بن گیا۔", "मक़ामी लोगों की ज़बान में टेंपल बिगड़ कर टिपुल बन गया।", "MAP", 0, {"label": "Temple → ٹِپُل"}),
  ("یہ علاقہ پہلے قلات ضلع کا حصہ تھا۔ انیس سو چوہتر میں نصیرآباد ضلع بنا۔", "यह इलाक़ा पहले क़लात ज़िले का हिस्सा था। उन्नीस सौ चौहत्तर में नसीराबाद ज़िला बना।", "MAP", 0, {"stamp": "1974"}),
  ("انیس سو ستاسی سے انیس سو نوے تک اس ضلع کا نام تھوڑے عرصے کے لیے تمبو ضلع بھی رہا۔", "उन्नीस सौ सत्तासी से उन्नीस सौ नब्बे तक इस ज़िले का नाम थोड़े अरसे के लिए तंबू ज़िला भी रहा।", "MAP", 0, {"stamp": "1987–1990"}),
 ]),
 ("بلوچستان کا کھیت", "upbeat", [
  ("نصیرآباد ڈویژن کو بلوچستان کی واحد آبپاشی اور زرعی ڈویژن کہا جاتا ہے۔", "नसीराबाद डिवीज़न को बलूचिस्तान की वाहिद आबपाशी और ज़रई डिवीज़न कहा जाता है।", "green irrigated fields in an otherwise dry land, aerial", 0, {"hit": True}),
  ("یہاں پٹ فیڈر نہر سندھ کے گڈو بیراج سے پانی لاتی ہے۔", "यहाँ पट फ़ीडर नहर सिंध के गुड्डू बैराज से पानी लाती है।", "wide canal flowing through flat farmland", 0, {"label": "پٹ فیڈر"}),
  ("اسی پانی سے یہاں چاول، گندم اور کپاس اگتی ہے۔", "इसी पानी से यहाँ चावल, गेहूँ और कपास उगती है।", "rice paddies with farmers seen from far", 1, {}),
 ]),
 ("خدا حافظ ڈیرہ مراد جمالی", "emotional", [
  ("ایک شہر جس کا ایک نام کاغذوں میں ہے، اور ایک لوگوں کی زبان پر۔", "एक शहर जिसका एक नाम काग़ज़ों में है, और एक लोगों की ज़बान पर।", "rice fields at sunset", 0, {}),
  ("یہ تھا ڈیرہ مراد جمالی۔", "यह था डेरा मुराद जमाली।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Dera Murad Jamali (Temple Dera; Tipul; 2023: 106,952)", "https://en.wikipedia.org/wiki/Dera_Murad_Jamali"),
 ("Wikipedia, Nasirabad District (1974; Tamboo 1987–1990)", "https://en.wikipedia.org/wiki/Nasirabad_District"),
 ("Wikipedia, Nasirabad Division (irrigation and agricultural division)", "https://en.wikipedia.org/wiki/Nasirabad_Division"),
 ("Balochistan High Court, Dera Murad Jamali district history", "https://bhc.gov.pk/district-judiciary/dera-murad-jamali/introduction/history"),
 ("Wikipedia, Pat Feeder Canal", "https://en.wikipedia.org/wiki/Pat_Feeder_Canal"),
]

build({"title": "Dera Murad Jamali ki Sair: Temple Dera ki Kahani | ڈیرہ مراد جمالی کی سیر: ٹیمپل ڈیرہ کی کہانی",
       "title_ur": "ڈیرہ مراد جمالی کی سیر: ٹیمپل ڈیرہ کی کہانی", "thumb_ur": "ڈیرہ مراد جمالی", "place": "Dera Murad Jamali, Pakistan"},
      ['28.55,68.22', 'ڈیرہ مراد جمالی', 'PAK', 'جیکب آباد@28.28,68.44', 'سبی@29.54,67.88', 'ڈیرہ اللہ یار@28.37,68.35'],
      chapters, sources, 'deramuradjamali.json')
