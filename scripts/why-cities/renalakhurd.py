from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہلا پن بجلی گھر", "mystery", [
  ("ایک نہر، ایک پرانی عمارت، اور اندر سو سال سے گھومتی مشینیں۔", "एक नहर, एक पुरानी इमारत, और अंदर सौ साल से घूमती मशीनें।", "old brick powerhouse on a canal, morning", 0, S),
  ("یہ پاکستان کا پہلا پن بجلی گھر کہا جاتا ہے۔", "यह पाकिस्तान का पहला पन बिजली घर कहा जाता है।", "old turbines inside a powerhouse", 0, {"hit": True}),
  ("آج ہم چلیں گے رینالہ خورد کی سیر پر۔", "आज हम चलेंगे रेनाला ख़ुर्द की सैर पर।", "aerial view of a town among orchards, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("رینالہ خورد پنجاب کے ضلع اوکاڑہ کی ایک تحصیل اور شہر ہے۔", "रेनाला ख़ुर्द पंजाब के ज़िले ओकाड़ा की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख थी।", "busy town bazaar, people seen from far", 1, {"stamp": "100,054", "hit": True}),
  ("یاد رہے، اسی علاقے کے حویلی لکھا کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी इलाक़े के हवेली लखा की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("سر گنگا رام کا بجلی گھر", "epic", [
  ("یہ بجلی گھر انجینئر سر گنگا رام نے بنوایا۔", "यह बिजली घर इंजीनियर सर गंगा राम ने बनवाया।", "early 20th century engineers seen from far at a canal, sepia", 0, {"label": "Sir Ganga Ram", "hit": True}),
  ("کام انیس سو بائیس میں شروع ہوا، اور بائیس مارچ انیس سو پچیس کو یہ چل پڑا۔", "काम उन्नीस सौ बाईस में शुरू हुआ, और बाईस मार्च उन्नीस सौ पच्चीस को यह चल पड़ा।", "old ribbon cutting at a powerhouse, sepia", 0, {"stamp": "22 March 1925"}),
  ("یہ نہر کے بہتے پانی سے چلتا ہے، اس میں پانچ یونٹ ہیں، اور اس کی کل صلاحیت تقریباً ایک اعشاریہ ایک میگاواٹ ہے۔", "यह नहर के बहते पानी से चलता है, इसमें पाँच यूनिट हैं, और इसकी कुल सलाहियत तक़रीबन एक दशमलव एक मेगावाट है।", "water rushing through canal gates", 0, {"stamp": "~1.1 MW"}),
  ("آج یہ واپڈا کے پاس ہے۔", "आज यह वापडा के पास है।", "powerhouse exterior with trees", 0, {}),
 ]),
 ("باغوں کا شہر", "upbeat", [
  ("یہ بجلی گھر اصل میں یہاں کے پھلوں کے بڑے باغات اور ان کے کارخانے کو بجلی دینے کے لیے بنا تھا۔", "यह बिजली घर असल में यहाँ के फलों के बड़े बाग़ात और उनके कारख़ाने को बिजली देने के लिए बना था।", "citrus orchard rows, aerial", 0, {"hit": True}),
  ("آج بھی لوئر باری دوآب نہر اور ملتان روڈ کے بیچ امرود اور کینو کے باغ پھیلے ہیں۔", "आज भी लोअर बारी दोआब नहर और मुल्तान रोड के बीच अमरूद और किन्नू के बाग़ फैले हैं।", "guava and kinnow orchard with fruit, close up", 0, {"label": "امرود · کینو"}),
  ("اور یہاں کا جام اور مربہ ملک بھر میں جاتا ہے۔", "और यहाँ का जैम और मुरब्बा मुल्क भर में जाता है।", "jars of fruit jam on a shelf", 0, {}),
 ]),
 ("خدا حافظ رینالہ خورد", "emotional", [
  ("ایک شہر جہاں سو سال پہلے نہر کے پانی سے بجلی بنی، اور آج بھی باغ مہکتے ہیں۔", "एक शहर जहाँ सौ साल पहले नहर के पानी से बिजली बनी, और आज भी बाग़ महकते हैं।", "orchard at sunset", 0, {}),
  ("یہ تھا رینالہ خورد۔", "यह था रेनाला ख़ुर्द।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Renala Khurd Hydropower Plant (1925; Sir Ganga Ram; WAPDA)", "https://en.wikipedia.org/wiki/Renala_Khurd_Hydropower_Plant"),
 ("Wikipedia, Renala Khurd (orchards between LBDC and Multan Road)", "https://en.wikipedia.org/wiki/Renala_Khurd"),
 ("CityPopulation.de, Renala Khurd (2023: 100,054)", "https://www.citypopulation.de/en/pakistan/punjab/okara/7240205__renala_khurd"),
 ("Wikipedia, Renala Khurd Tehsil", "https://en.wikipedia.org/wiki/Renala_Khurd_Tehsil"),
]

build({"title": "Renala Khurd ki Sair: Pakistan ka Pehla Pan Bijli Ghar | رینالہ خورد کی سیر: پہلا پن بجلی گھر",
       "title_ur": "رینالہ خورد کی سیر: پہلا پن بجلی گھر", "thumb_ur": "رینالہ خورد", "place": "Renala Khurd, Pakistan"},
      ['30.88,73.60', 'رینالہ خورد', 'PAK', 'اوکاڑہ@30.81,73.45', 'پتوکی@31.02,73.85', 'حویلی لکھا@30.45,73.70'],
      chapters, sources, 'renalakhurd.json')
