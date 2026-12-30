from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("چاولوں کا شہر", "mystery", [
  ("گرمیوں کے آخر میں یہاں دور دور تک دھان کے کھیت لہلہاتے ہیں، اور ہوا میں باسمتی کی خوشبو ہوتی ہے۔", "गर्मियों के आख़िर में यहाँ दूर दूर तक धान के खेत लहलहाते हैं, और हवा में बासमती की ख़ुशबू होती है।", "endless green paddy fields swaying in the wind, golden hour", 0, S),
  ("اسی لیے اس شہر کو چاولوں کا شہر کہا جاتا ہے۔", "इसी लिए इस शहर को चावलों का शहर कहा जाता है।", "bowl of long grain basmati rice, close up, warm light", 0, {"hit": True}),
  ("اور اس کے نام کے پیچھے ایک نہیں، کئی کہانیاں ہیں۔", "और इसके नाम के पीछे एक नहीं, कई कहानियाँ हैं।", "old storyteller seen from behind with village listeners at dusk", 1, {}),
  ("آج ہم چلیں گے حافظ آباد کی سیر پر۔", "आज हम चलेंगे हाफ़िज़ाबाद की सैर पर।", "aerial view of a city surrounded by rice fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("حافظ آباد پنجاب کے ضلع حافظ آباد کا صدر مقام ہے، گوجرانوالہ کے مغرب میں۔", "हाफ़िज़ाबाद पंजाब के ज़िले हाफ़िज़ाबाद का सदर मक़ाम है, गुजराँवाला के मग़रिब में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً تین لاکھ انیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन तीन लाख उन्नीस हज़ार थी।", "busy city bazaar with shops and traffic, people seen from far", 1, {"stamp": "318,621", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً دو لاکھ چھیالیس ہزار تھی، یعنی چھ سال میں ستر ہزار سے زیادہ کا اضافہ۔", "दो हज़ार सत्रह में यह तक़रीबन दो लाख छियालीस हज़ार थी, यानी छह साल में सत्तर हज़ार से ज़्यादा का इज़ाफ़ा।", "new housing at the edge of a city, daylight", 0, {"stamp": "245,751"}),
  ("اور پورے ضلع کی آبادی تقریباً تیرہ لاکھ بیس ہزار ہے۔", "और पूरे ज़िले की आबादी तक़रीबन तेरह लाख बीस हज़ार है।", "villages among rice fields, aerial", 0, {"stamp": "1,319,909"}),
  ("پہلے یہ گوجرانوالہ ضلع کی ایک تحصیل تھا۔ نوے کی دہائی کے شروع میں اسے الگ ضلع بنایا گیا۔", "पहले यह गुजराँवाला ज़िले की एक तहसील था। नब्बे की दहाई के शुरू में इसे अलग ज़िला बनाया गया।", "MAP", 0, {"stamp": "1990s"}),
 ]),
 ("حافظ کون تھا؟", "epic", [
  ("سب روایتیں اس بات پر متفق ہیں کہ شہر کا نام حافظ نام کے ایک شخص پر رکھا گیا۔ مگر وہ کون تھا، اس پر اختلاف ہے۔", "सब रिवायतें इस बात पर मुत्तफ़िक़ हैं कि शहर का नाम हाफ़िज़ नाम के एक शख़्स पर रखा गया। मगर वह कौन था, इस पर इख़्तिलाफ़ है।", "old manuscript pages with different handwriting, close up", 0, {"hit": True}),
  ("ایک روایت کہتی ہے کہ وہ مغل بادشاہ اکبر کا ایک پسندیدہ درباری تھا۔", "एक रिवायत कहती है कि वह मुग़ल बादशाह अकबर का एक पसंदीदा दरबारी था।", "mughal court scene painting, no face detail, rich colors", 0, {}),
  ("دوسری روایت ایک درویش کی ہے، جس کی مہمان نوازی سے خوش ہو کر شہر کا نام اس کے نام پر رکھا گیا۔", "दूसरी रिवायत एक दरवेश की है, जिसकी मेहमान नवाज़ी से ख़ुश हो कर शहर का नाम उसके नाम पर रखा गया।", "dervish seen from far offering water to travelers under a tree, painting style", 1, {}),
  ("تیسری روایت ایک حکیم حافظ میرک کی ہے، جس نے یہاں ایک بستی بسائی۔", "तीसरी रिवायत एक हकीम हाफ़िज़ मीरक की है, जिसने यहाँ एक बस्ती बसाई।", "old herbal medicine jars on a wooden shelf, warm light", 0, {}),
  ("ایک کہانی یہ بھی ہے کہ اکبر اس قصبے کا نام اکبرآباد رکھنا چاہتا تھا، مگر حافظ آباد ہی چلا۔", "एक कहानी यह भी है कि अकबर इस क़स्बे का नाम अकबराबाद रखना चाहता था, मगर हाफ़िज़ाबाद ही चला।", "town name carved on an old stone tablet, close up", 0, {"label": "حافظ + آباد"}),
 ]),
 ("ساندل بار", "warm", [
  ("یہ علاقہ پرانے زمانے میں ساندل بار کا حصہ تھا۔", "यह इलाक़ा पुराने ज़माने में सांदल बार का हिस्सा था।", "dry grassland with grazing cattle, painting style", 0, {"label": "ساندل بار"}),
  ("کہا جاتا ہے کہ تقریباً تئیس سو سال پہلے، جب سکندر پنجاب آیا، تو یہ علاقہ خوب آباد تھا۔", "कहा जाता है कि तक़रीबन तेईस सौ साल पहले, जब सिकंदर पंजाब आया, तो यह इलाक़ा ख़ूब आबाद था।", "ancient army marching across plains, painting style", 0, {}),
  ("آج کے مہدی آباد کی جگہ کبھی ایک بڑا شہر تھا، جو پانی کی کمی اور حملوں کی وجہ سے ویران ہو گیا۔", "आज के महदी आबाद की जगह कभी एक बड़ा शहर था, जो पानी की कमी और हमलों की वजह से वीरान हो गया।", "ruined mound with broken bricks in a dry field", 0, {}),
  ("انیس سو سینتالیس کے بعد یہاں سے بہت سے ہندو اور سکھ بھارت چلے گئے، اور بھارت سے آنے والے مسلمان یہاں آباد ہوئے۔", "उन्नीस सौ सैंतालीस के बाद यहाँ से बहुत से हिंदू और सिख भारत चले गए, और भारत से आने वाले मुसलमान यहाँ आबाद हुए।", "refugees seen from far arriving by train, sepia", 1, {"stamp": "1947"}),
 ]),
 ("باسمتی", "upbeat", [
  ("حافظ آباد کو چاولوں کا شہر کہا جاتا ہے، اور ایک ذریعے کے مطابق ملک کی چاول کی برآمدات کا بڑا حصہ یہیں سے جاتا ہے۔", "हाफ़िज़ाबाद को चावलों का शहर कहा जाता है, और एक ज़रिये के मुताबिक़ मुल्क की चावल की बरआमदात का बड़ा हिस्सा यहीं से जाता है।", "rice mill with sacks being loaded onto trucks", 0, {"hit": True}),
  ("یہاں باسمتی تین سو پچاسی، باسمتی تین سو چھیاسی اور سپر کرنال جیسی قسمیں اگائی جاتی ہیں۔", "यहाँ बासमती तीन सौ पचासी, बासमती तीन सौ छियासी और सुपर करनाल जैसी क़िस्में उगाई जाती हैं।", "different rice grains displayed in small bowls, close up", 0, {}),
  ("ایک رپورٹ کے مطابق ضلع میں چاول کا رقبہ دو ہزار بیس تک تین لاکھ چھیالیس ہزار ایکڑ ہو گیا تھا۔", "एक रिपोर्ट के मुताबिक़ ज़िले में चावल का रक़बा दो हज़ार बीस तक तीन लाख छियालीस हज़ार एकड़ हो गया था।", "MAP", 0, {"stamp": "346,000 acres"}),
  ("مگر بیماریاں اور کم قیمتیں کبھی کبھی کسانوں کی محنت پر پانی پھیر دیتی ہیں۔", "मगर बीमारियाँ और कम क़ीमतें कभी कभी किसानों की मेहनत पर पानी फेर देती हैं।", "farmer seen from behind looking at a damaged crop, cloudy", 1, {}),
 ]),
 ("خدا حافظ حافظ آباد", "emotional", [
  ("ایک شہر جس کے نام پر کئی کہانیاں ہیں، اور جس کی زمین سے دنیا بھر کی پلیٹوں تک چاول جاتا ہے۔", "एक शहर जिसके नाम पर कई कहानियाँ हैं, और जिसकी ज़मीन से दुनिया भर की प्लेटों तक चावल जाता है।", "rice fields at sunset", 0, {}),
  ("یہ تھا حافظ آباد۔", "यह था हाफ़िज़ाबाद।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through rice fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Hafizabad (2023: 318,621; Akbar-era founder; Sandal Bar; Mehdiabad)", "https://en.wikipedia.org/wiki/Hafizabad"),
 ("Wikipedia, Hafizabad District (2023: 1,319,909; district 1991/1993)", "https://en.wikipedia.org/wiki/Hafizabad_District"),
 ("CityPopulation.de, Hafizabad (2017: 245,751)", "https://www.citypopulation.de/en/pakistan/punjab/hafizabad/7100102__hafizabad"),
 ("District Government Hafizabad, Our history", "https://hafizabad.punjab.gov.pk/node/70"),
 ("MC Hafizabad, History (Hafiz Meerak; Akbarabad)", "https://mchafizabad.lgpunjab.org.pk/about-us/history/"),
 ("Punjab Police, Hafizabad district history (dervish legend)", "https://Punjabpolice.Gov.Pk/system/files/Hafizabad%202023-24.pdf"),
 ("District Government Hafizabad, Natural resources (rice varieties)", "https://hafizabad.punjab.gov.pk/node/77"),
 ("Dawn, Hafizabad rice area", "https://dawn.com/news/1651371"),
]

build({"title": "Hafizabad ki Sair: Chawalon ka Shehar | حافظ آباد کی سیر: چاولوں کا شہر",
       "title_ur": "حافظ آباد کی سیر: چاولوں کا شہر", "thumb_ur": "حافظ آباد: باسمتی", "place": "Hafizabad, Pakistan"},
      ['32.07,73.69', 'حافظ آباد', 'PAK', 'گوجرانوالہ@32.16,74.19', 'پنڈی بھٹیاں@31.90,73.27', 'سرگودھا@32.08,72.67'],
      chapters, sources, 'hafizabad.json')
