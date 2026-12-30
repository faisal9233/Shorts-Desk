from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ایک بزرگ کا نام", "mystery", [
  ("جی ٹی روڈ پر ملتان کی طرف چلتے ہوئے ایک شہر آتا ہے، جس کا نام ایک صوفی بزرگ کے نام پر ہے۔", "जी टी रोड पर मुल्तान की तरफ़ चलते हुए एक शहर आता है, जिसका नाम एक सूफ़ी बुज़ुर्ग के नाम पर है।", "long highway through green punjab fields with a small shrine, morning", 0, S),
  ("وہ بزرگ یہیں رہے، اور یہیں دفن ہوئے۔", "वह बुज़ुर्ग यहीं रहे, और यहीं दफ़न हुए।", "small old shrine with a green dome under trees", 0, {"hit": True}),
  ("آج ہم چلیں گے میاں چنوں کی سیر پر۔", "आज हम चलेंगे मियाँ चन्नूँ की सैर पर।", "aerial view of a town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("میاں چنوں پنجاب کے ضلع خانیوال کی ایک تحصیل اور شہر ہے۔", "मियाँ चन्नूँ पंजाब के ज़िले ख़ानेवाल की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ چالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख चालीस हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "140,112", "hit": True}),
  ("دو ہزار سترہ میں یہ صرف تقریباً نوے ہزار تھی۔ یعنی چھ سال میں پچاس ہزار کا اضافہ۔", "दो हज़ार सत्रह में यह सिर्फ़ तक़रीबन नब्बे हज़ार थी। यानी छह साल में पचास हज़ार का इज़ाफ़ा।", "new houses at the edge of a town, aerial", 0, {"stamp": "2017: 90,157"}),
 ]),
 ("بابا میاں چنوں", "warm", [
  ("یہ شہر بابا میاں چنوں کے نام پر ہے، جو ایک صوفی بزرگ تھے، اور اسی علاقے میں رہتے تھے۔", "यह शहर बाबा मियाँ चन्नूँ के नाम पर है, जो एक सूफ़ी बुज़ुर्ग थे, और इसी इलाक़े में रहते थे।", "quiet shrine courtyard with lamps at dusk", 0, {"label": "بابا میاں چنوں", "hit": True}),
  ("ان کے بارے میں کئی لوک کہانیاں بھی سنائی جاتی ہیں، جو تاریخ سے زیادہ روایت ہیں۔", "उनके बारे में कई लोक कहानियाँ भी सुनाई जाती हैं, जो तारीख़ से ज़्यादा रिवायत हैं।", "old storyteller seen from behind sitting under a tree with listeners", 1, {}),
 ]),
 ("ملتان سے خانیوال تک", "epic", [
  ("ایک صدی سے زیادہ میاں چنوں ضلع ملتان کا حصہ رہا۔", "एक सदी से ज़्यादा मियाँ चन्नूँ ज़िला मुल्तान का हिस्सा रहा।", "MAP", 0, {"hit": True}),
  ("یکم جولائی انیس سو پچاسی کو خانیوال نیا ضلع بنا، اور میاں چنوں تحصیل اس کا حصہ بن گئی۔", "पहली जुलाई उन्नीस सौ पचासी को ख़ानेवाल नया ज़िला बना, और मियाँ चन्नूँ तहसील उसका हिस्सा बन गई।", "MAP", 0, {"stamp": "1 July 1985"}),
  ("اسی تحصیل میں تلمبہ کا قدیم قصبہ بھی ہے، جس کی آبادی تقریباً پینتیس ہزار ہے۔", "इसी तहसील में तुलंबा का क़दीम क़स्बा भी है, जिसकी आबादी तक़रीबन पैंतीस हज़ार है।", "old mud mound with ruins near a small town", 0, {"label": "تلمبہ", "stamp": "35,069"}),
  ("یاد رہے، ملتان کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, मुल्तान की सैर हम पहले कर चुके हैं।", "old shrine domes in multan at sunset", 0, {}),
 ]),
 ("کھیتوں کی منڈی", "upbeat", [
  ("میاں چنوں کے آس پاس کپاس اور گندم کے کھیت ہیں، اور شہر ان کی منڈی ہے۔", "मियाँ चन्नूँ के आस पास कपास और गेहूँ के खेत हैं, और शहर इनकी मंडी है।", "cotton field with workers seen from far", 1, {"hit": True}),
  ("جی ٹی روڈ اور ریل پر ہونے کی وجہ سے یہاں سے مال آسانی سے دوسرے شہروں تک جاتا ہے۔", "जी टी रोड और रेल पर होने की वजह से यहाँ से माल आसानी से दूसरे शहरों तक जाता है।", "train and trucks on parallel lines through fields", 0, {}),
 ]),
 ("خدا حافظ میاں چنوں", "emotional", [
  ("ایک شہر جو ایک بزرگ کے نام سے پہچانا جاتا ہے، اور تیزی سے بڑھ رہا ہے۔", "एक शहर जो एक बुज़ुर्ग के नाम से पहचाना जाता है, और तेज़ी से बढ़ रहा है।", "shrine and fields at sunset", 0, {}),
  ("یہ تھا میاں چنوں۔", "यह था मियाँ चन्नूँ।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Mian Channu (Baba Mian Channu; 1985; 2023: 140,112)", "https://en.wikipedia.org/wiki/Mian_Channu"),
 ("CityPopulation.de, Mian Channu (1998–2023)", "https://citypopulation.de/en/pakistan/punjab/khanewal/7140302__miān_channū"),
 ("CityPopulation.de, Tulamba (2023: 35,069)", "https://www.citypopulation.de/en/pakistan/punjab/khanewal/7140306__tulamba"),
 ("Dawn, Khanewal: Sweet Waters II", "https://www.dawn.com/news/1050807/khanewal-sweet-waters-ii"),
 ("Wikipedia, Mian Channu Tehsil", "https://en.wikipedia.org/wiki/Mian_Channu_Tehsil"),
]

build({"title": "Mian Channun ki Sair: Buzurg ka Shehar | میاں چنوں کی سیر: بزرگ کا شہر",
       "title_ur": "میاں چنوں کی سیر: بزرگ کا شہر", "thumb_ur": "میاں چنوں", "place": "Mian Channun, Pakistan"},
      ['30.44,72.35', 'میاں چنوں', 'PAK', 'خانیوال@30.30,71.93', 'ملتان@30.20,71.47', 'تلمبہ@30.53,72.24'],
      chapters, sources, 'mianchannun.json')
