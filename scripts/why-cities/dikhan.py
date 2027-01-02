from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دریا کا دوسرا وار", "mystery", [
  ("دریائے سندھ کا مغربی کنارہ۔ ایک پرانا شہر، جسے ایک بلوچ سردار نے بسایا تھا۔", "दरियाए सिंध का मग़रिबी किनारा। एक पुराना शहर, जिसे एक बलूच सरदार ने बसाया था।", "old riverside town with mud houses and boats on a wide river, painting style", 0, S),
  ("مگر دریا نے یہ شہر بہا دیا، اور لوگوں کو اسے نئی جگہ پر دوبارہ بسانا پڑا۔", "मगर दरिया ने यह शहर बहा दिया, और लोगों को इसे नई जगह पर दोबारा बसाना पड़ा।", "flood waters washing over a riverside town, dramatic, painting style", 0, {"hit": True}),
  ("اور اسی دریا کے کنارے ایک پہاڑی پر ہزار سال پرانے مندروں کے کھنڈر آج بھی کھڑے ہیں۔", "और इसी दरिया के किनारे एक पहाड़ी पर हज़ार साल पुराने मंदिरों के खंडर आज भी खड़े हैं।", "ancient stone temple ruins on a ridge above a river, golden light", 0, {}),
  ("آج ہم چلیں گے ڈیرہ اسماعیل خان کی سیر پر۔", "आज हम चलेंगे डेरा इस्माइल ख़ान की सैर पर।", "aerial view of a city on a river plain with date palms, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ڈیرہ اسماعیل خان خیبر پختونخوا کے جنوب میں، دریائے سندھ کے مغربی کنارے پر ہے۔", "डेरा इस्माइल ख़ान ख़ैबर पख़्तूनख़्वा के जुनूब में, दरियाए सिंध के मग़रिबी किनारे पर है।", "MAP", 0, {}),
  ("یہ خیبر پختونخوا کے جنوبی کونے میں ہے، اور پنجاب کی سرحد اس کے بالکل پاس ہے۔", "यह ख़ैबर पख़्तूनख़्वा के जुनूबी कोने में है, और पंजाब की सरहद इसके बिल्कुल पास है।", "MAP", 0, {}),
  ("لوگ اسے مختصر طور پر ڈی آئی خان یا صرف ڈیرہ کہتے ہیں۔", "लोग इसे मुख़्तसर तौर पर डी आई ख़ान या सिर्फ़ डेरा कहते हैं।", "city signboard with abbreviated name on a highway, afternoon", 0, {"label": "D.I. Khan"}),
  ("یہ اپنے ڈویژن کا صدر مقام بھی ہے، اور آس پاس کے دیہات کے لیے بڑی منڈی۔", "यह अपने डिवीज़न का सदर मक़ाम भी है, और आस पास के देहात के लिए बड़ी मंडी।", "wholesale grain market with sacks and traders seen from far, morning", 1, {}),
  ("دو ہزار تئیس کی مردم شماری میں ڈیرہ اسماعیل خان تحصیل کی آبادی تقریباً سات لاکھ اڑسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में डेरा इस्माइल ख़ान तहसील की आबादी तक़रीबन सात लाख अड़सठ हज़ार थी।", "busy bazaar street with shops and rickshaws, people seen from far, afternoon", 1, {"stamp": "767,979"}),
  ("یہاں سرائیکی، پشتو اور اردو تینوں زبانیں عام بولی جاتی ہیں۔", "यहाँ सराइकी, पश्तो और उर्दू तीनों ज़बानें आम बोली जाती हैं।", "men seen from far talking at a tea stall with charpais, evening", 1, {}),
  ("شہر میں ایک فوجی چھاؤنی بھی ہے، اور یہ جنوبی وزیرستان جانے والے راستوں کا دروازہ سمجھا جاتا ہے۔", "शहर में एक फ़ौजी छावनी भी है, और यह जुनूबी वज़ीरिस्तान जाने वाले रास्तों का दरवाज़ा समझा जाता है।", "road leading from plains toward distant mountains, morning haze", 0, {}),
 ]),
 ("بلوچ سردار کا ڈیرہ", "epic", [
  ("پندرہویں صدی میں ملک سہراب دودائی نام کا ایک بلوچ سردار اس علاقے میں آیا۔", "पंद्रहवीं सदी में मलिक सोहराब दोदाई नाम का एक बलूच सरदार इस इलाक़े में आया।", "baloch chieftain seen from far on horseback with followers by a river, painting style", 1, {}),
  ("اس کے بیٹے نے دریا کے کنارے ایک بستی بسائی، اور یہ بستی اسی بیٹے کے نام پر مشہور ہوئی۔", "उसके बेटे ने दरिया के किनारे एक बस्ती बसाई, और यह बस्ती उसी बेटे के नाम पर मशहूर हुई।", "camp of tents and mud houses on a river bank, painting style", 1, {"hit": True}),
  ("مظفر گڑھ کے گزیٹیئر کے مطابق یہ چودہ سو انہتر کے قریب ہوا۔", "मुज़फ़्फ़रगढ़ के गज़ेटियर के मुताबिक़ यह चौदह सौ उनहत्तर के क़रीब हुआ।", "old printed gazetteer book open on a table, sepia close up", 0, {"stamp": "~1469"}),
  ("اس کی نسل کے نو سردار یہاں حکمران رہے۔", "इसकी नस्ल के नौ सरदार यहाँ हुक्मरान रहे।", "old mud fort with a watch tower at sunset, painting style", 0, {}),
  ("ڈیرہ کا مطلب ہے پڑاؤ یا ٹھکانہ۔ یعنی یہ نام اسی بلوچ سردار کے بیٹے کا ٹھکانہ بتاتا ہے۔", "डेरा का मतलब है पड़ाव या ठिकाना। यानी यह नाम उसी बलूच सरदार के बेटे का ठिकाना बताता है।", "nomad camp with tents and cattle at dusk, painting style", 0, {"label": "ڈیرہ = پڑاؤ"}),
  ("یاد رہے، اسی دور میں دریا کے دوسری طرف ڈیرہ غازی خان بھی بسا، جس کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी दौर में दरिया के दूसरी तरफ़ डेरा ग़ाज़ी ख़ान भी बसा, जिसकी सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("بہا ہوا شہر", "sad", [
  ("مگر دریائے سندھ کا مزاج بدلتا رہتا تھا۔", "मगर दरियाए सिंध का मिज़ाज बदलता रहता था।", "wide braided river with shifting sand bars, aerial, grey sky", 0, {}),
  ("ہر سال برسات اور پہاڑوں کی برف پگھلنے سے دریا پھیلتا، اور کنارے کی زمین کاٹ لیتا۔", "हर साल बरसात और पहाड़ों की बर्फ़ पिघलने से दरिया फैलता, और किनारे की ज़मीन काट लेता।", "river bank eroding with soil falling into water, close up", 0, {}),
  ("انیسویں صدی کے شروع میں دریا نے پرانا ڈیرہ اسماعیل خان بہا دیا۔", "उन्नीसवीं सदी के शुरू में दरिया ने पुराना डेरा इस्माइल ख़ान बहा दिया।", "ruined houses half in water after a flood, sad mood", 0, {"hit": True}),
  ("اٹھارہ سو تئیس میں نیا شہر نئی جگہ پر بسایا گیا۔", "अठारह सौ तेईस में नया शहर नई जगह पर बसाया गया।", "planned old town with straight streets and gates, sepia painting style", 1, {"stamp": "1823"}),
  ("نئے شہر کو دریا سے کچھ ہٹ کر بسایا گیا، تاکہ اگلا سیلاب اسے نہ بہا سکے۔", "नए शहर को दरिया से कुछ हट कर बसाया गया, ताकि अगला सैलाब इसे न बहा सके।", "embankment along a river with a town behind it, morning", 0, {}),
  ("یوں ڈیرہ غازی خان کی طرح، ڈیرہ اسماعیل خان بھی دریا سے ہار کر دوبارہ کھڑا ہوا۔", "यूँ डेरा ग़ाज़ी ख़ान की तरह, डेरा इस्माइल ख़ान भी दरिया से हार कर दोबारा खड़ा हुआ।", "sunrise over a river with a town on the bank, hopeful mood", 0, {}),
  ("آج بھی دریا کے کنارے کشتیاں چلتی ہیں، اور شام کو لوگ پانی کے پاس ہوا کھانے آتے ہیں۔", "आज भी दरिया के किनारे कश्तियाँ चलती हैं, और शाम को लोग पानी के पास हवा खाने आते हैं।", "wooden boats on a wide river at sunset, people seen from far on the bank", 1, {}),
 ]),
 ("کافر کوٹ کے مندر", "mystery", [
  ("ڈیرہ اسماعیل خان ضلع میں، چشمہ بیراج کے قریب، ایک پہاڑی پر پتھر کا ایک پرانا قلعہ اور مندر ہیں۔ کافر کوٹ۔", "डेरा इस्माइल ख़ान ज़िले में, चश्मा बैराज के क़रीब, एक पहाड़ी पर पत्थर का एक पुराना क़िला और मंदिर हैं। काफ़िर कोट।", "stone fort walls and temple towers on a ridge above the indus, aerial", 0, {"label": "کافر کوٹ"}),
  ("یہاں پانچ مندروں کے کھنڈر اور ایک بڑا قلعہ ہے۔", "यहाँ पाँच मंदिरों के खंडर और एक बड़ा क़िला है।", "ruined stone temple with a curved tower, close up, side light", 0, {"stamp": "5 مندر", "hit": True}),
  ("مندروں کی دیواروں پر پتھر کی باریک نقاشی ہے، اور ان کی اونچی چوٹیاں دور سے نظر آتی ہیں۔", "मंदिरों की दीवारों पर पत्थर की बारीक नक़्क़ाशी है, और इनकी ऊँची चोटियाँ दूर से नज़र आती हैं।", "tall curved stone temple spire with carved niches, golden light", 0, {}),
  ("کچھ لوگ اسے بدھ مت کی جگہ سمجھتے تھے، مگر محکمہ آثار قدیمہ کی تحقیق کے مطابق یہ ہندو دور کے مندر ہیں۔", "कुछ लोग इसे बुद्ध मत की जगह समझते थे, मगर महकमा ए आसार ए क़दीमा की तहक़ीक़ के मुताबिक़ यह हिंदू दौर के मंदिर हैं।", "archaeologist seen from behind examining carved stones with notes", 1, {}),
  ("ایک ذریعے کے مطابق یہ ساتویں سے دسویں صدی کے بیچ آباد رہے۔", "एक ज़रिये के मुताबिक़ यह सातवीं से दसवीं सदी के बीच आबाद रहे।", "MAP", 0, {"stamp": "7th–10th c."}),
  ("یہاں تک پہنچنے کے لیے پتھریلی پہاڑی پر چڑھنا پڑتا ہے، اور اوپر سے پورا علاقہ نظر آتا ہے۔", "यहाँ तक पहुँचने के लिए पथरीली पहाड़ी पर चढ़ना पड़ता है, और ऊपर से पूरा इलाक़ा नज़र आता है।", "rocky path climbing to hilltop ruins, visitors seen from far", 1, {}),
  ("کہا جاتا ہے کہ اس دور میں یہاں ہندو شاہی حکمرانوں کا اثر تھا۔", "कहा जाता है कि उस दौर में यहाँ हिंदू शाही हुक्मरानों का असर था।", "ancient carved stone blocks with floral motifs, close up", 0, {}),
  ("صدیوں تک یہ کھنڈر ویران رہے، مگر اب صوبائی حکومت انہیں بچانے کی کوشش کر رہی ہے۔", "सदियों तक यह खंडर वीरान रहे, मगर अब सूबाई हुकूमत इन्हें बचाने की कोशिश कर रही है।", "workers seen from far restoring old stone walls, sunny", 1, {}),
  ("یہاں سے دریائے سندھ کا منظر بہت خوبصورت نظر آتا ہے۔", "यहाँ से दरियाए सिंध का मंज़र बहुत ख़ूबसूरत नज़र आता है।", "view from a hilltop ruin over a wide river at sunset", 0, {}),
 ]),
 ("کھجور اور علم", "warm", [
  ("ڈیرہ اسماعیل خان کی کھجوریں مشہور ہیں، خاص طور پر ڈھکی کی کھجور۔", "डेरा इस्माइल ख़ान की खजूरें मशहूर हैं, ख़ास तौर पर ढक्की की खजूर।", "large plump dates on a plate, close up, warm light", 0, {"label": "ڈھکی", "hit": True}),
  ("یہ کھجور پہاڑپور تحصیل کے گاؤں ڈھکی سے آتی ہے، اور اپنے بڑے سائز اور مٹھاس کے لیے جانی جاتی ہے۔", "यह खजूर पहाड़पुर तहसील के गाँव ढक्की से आती है, और अपने बड़े साइज़ और मिठास के लिए जानी जाती है।", "village among date palms with mud houses, aerial, morning", 0, {}),
  ("کہا جاتا ہے کہ یہ پاکستان کا پہلا پھل ہے جسے جغرافیائی شناخت، یعنی جی آئی کا درجہ ملا۔", "कहा जाता है कि यह पाकिस्तान का पहला फल है जिसे जुग़राफ़ियाई शनाख़्त, यानी जी आई का दर्जा मिला।", "box of premium dates with a quality label, close up", 0, {"stamp": "GI"}),
  ("گرمیوں کے آخر میں باغوں میں کھجوریں پکتی ہیں، اور ان کی خوشبو بازاروں تک پہنچتی ہے۔", "गर्मियों के आख़िर में बाग़ों में खजूरें पकती हैं, और उनकी ख़ुशबू बाज़ारों तक पहुँचती है।", "date palm orchard with hanging clusters, golden hour", 0, {}),
  ("کچھ کھجوروں کو بڑی کڑاہیوں میں پکا کر دھوپ میں سکھایا جاتا ہے، اور یوں چھوہارے بنتے ہیں۔", "कुछ खजूरों को बड़ी कड़ाहियों में पका कर धूप में सुखाया जाता है, और यूँ छुहारे बनते हैं।", "dates boiling in a large wok then spread on mats in the sun", 1, {}),
  ("مگر برسات کسانوں کے لیے خطرہ ہے۔ بارش پکی کھجوروں کو خراب کر دیتی ہے، اس لیے اب ان پر چھتریاں لگانے کا تجربہ بھی ہوا ہے۔", "मगर बरसात किसानों के लिए ख़तरा है। बारिश पकी खजूरों को ख़राब कर देती है, इस लिए अब इन पर छतरियाँ लगाने का तजुर्बा भी हुआ है।", "date clusters covered with protective umbrella covers on a palm, rain clouds", 0, {}),
  ("یہاں گومل یونیورسٹی بھی ہے، جو انیس سو چوہتر میں قائم ہوئی۔", "यहाँ गोमल यूनिवर्सिटी भी है, जो उन्नीस सौ चौहत्तर में क़ायम हुई।", "university campus with students seen from far, morning", 1, {"stamp": "1974"}),
  ("یہ جنوبی خیبر پختونخوا میں اعلیٰ تعلیم کا ایک بڑا مرکز ہے، جہاں دور دراز علاقوں سے طلبہ پڑھنے آتے ہیں۔", "यह जुनूबी ख़ैबर पख़्तूनख़्वा में आला तालीम का एक बड़ा मरकज़ है, जहाँ दूर दराज़ इलाक़ों से तलबा पढ़ने आते हैं।", "students seen from far walking on a campus path under trees", 1, {}),
 ]),
 ("خدا حافظ ڈیرہ اسماعیل خان", "emotional", [
  ("ایک شہر جسے دریا نے بہا دیا، مگر جو پھر بس گیا۔ جہاں ہزار سال پرانے مندر ہیں، اور میٹھی کھجوریں۔", "एक शहर जिसे दरिया ने बहा दिया, मगर जो फिर बस गया। जहाँ हज़ार साल पुराने मंदिर हैं, और मीठी खजूरें।", "indus river at sunset with date palms on the bank", 0, {}),
  ("یہ تھا ڈیرہ اسماعیل خان۔", "यह था डेरा इस्माइल ख़ान।", "town lights reflecting on the river at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road along the river at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Dawn, World-famous Dhakki date harvest begins in Dera", "https://www.dawn.com/news/1936917"),
 ("RFE/RL Gandhara, The dried dates of Dhaki", "https://gandhara.rferl.org/a/pakistan-the-dried-dates-of-dhaki/27220444.html"),
 ("UrduPoint, ARI trials umbrella covers for Dhakki dates", "https://www.urdupoint.com/en/pakistan/agriculture-research-institute-trials-umbrell-2020822.html"),
 ("Wikipedia, Dera Ismail Khan (founded ~1469; nine generations)", "https://en.wikipedia.org/wiki/Dera_Ismail_Khan"),
 ("Wikipedia, Dera Ismail Khan District", "https://en.wikipedia.org/wiki/Dera_Ismail_Khan_District"),
 ("Wikipedia, Dera Ismail Khan Division (2023 tehsil: 767,979)", "https://en.wikipedia.org/wiki/Dera_Ismail_Khan_Division"),
 ("Encyclopedia.com, Dera Ismail Khan (old town washed away; new town 1823; Gomal Univ. 1974)", "https://encyclopedia.com/reference/encyclopedias-almanacs-transcripts-and-maps/dera-ismail-khan"),
 ("Muzaffargarh Gazetteer, p. 24 (874 Hijri / 1469)", "https://elearn.gov.pk/onlinepdf/muzaffargarhgazatter/files/basic-html/page24.html"),
 ("Wikipedia, Kafir Kot (five temples and a fort)", "https://en.wikipedia.org/wiki/Kafir_Kot"),
 ("Express Tribune, Magnificent ancient Kafir Kot", "https://tribune.com.pk/story/2158189/magnificent-ancient-kafir-kot"),
 ("KP Archaeology, Kafir Kot", "https://kparchaeology.gkp.pk/kafir_kot.php"),
 ("PakHeritage, Kafir Kot (7th–10th century)", "https://pakheritage.org/kafir-kot/"),
 ("University of Pennsylvania, Temples along the Indus", "https://www.sas.upenn.edu/~mmeister/meister/expedtxt.htm"),
]

build({"title": "Dera Ismail Khan ki Sair: Darya ke Kinare | ڈیرہ اسماعیل خان کی سیر: دریا کے کنارے",
       "title_ur": "ڈیرہ اسماعیل خان کی سیر: دریا کے کنارے", "thumb_ur": "ڈیرہ اسماعیل خان: کافر کوٹ", "place": "Dera Ismail Khan, Pakistan"},
      ['31.83,70.90', 'ڈیرہ اسماعیل خان', 'PAK', 'ڈیرہ غازی خان@30.05,70.63', 'بنوں@32.99,70.60', 'کافر کوٹ@32.50,71.33'],
      chapters, sources, 'dikhan.json')
