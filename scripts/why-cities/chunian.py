from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("انسان کا لگایا جنگل", "mystery", [
  ("ایک جنگل، جس کے درخت کسی نے بیج بکھیر کر نہیں، بلکہ قطاروں میں ناپ تول کر لگائے۔", "एक जंगल, जिसके दरख़्त किसी ने बीज बिखेर कर नहीं, बल्कि क़तारों में नाप तोल कर लगाए।", "rows of tall trees in a planted forest, morning light through leaves", 0, S),
  ("کبھی یہ دنیا کا سب سے بڑا انسان کا لگایا ہوا جنگل کہلاتا تھا۔", "कभी यह दुनिया का सबसे बड़ा इंसान का लगाया हुआ जंगल कहलाता था।", "aerial view of a vast green forest in flat farmland", 0, {"hit": True}),
  ("اور اس جنگل کے پاس ایک پرانا شہر ہے، جس کے نام کے پیچھے ایک لڑکی کی کہانی سنائی جاتی ہے۔", "और इस जंगल के पास एक पुराना शहर है, जिसके नाम के पीछे एक लड़की की कहानी सुनाई जाती है।", "old town street with brick houses and wooden balconies, afternoon", 0, {}),
  ("آج ہم چلیں گے چونیاں کی سیر پر۔", "आज हम चलेंगे चूनियाँ की सैर पर।", "aerial view of a town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چونیاں پنجاب کے ضلع قصور کی چار تحصیلوں میں سے ایک کا صدر مقام ہے۔", "चूनियाँ पंजाब के ज़िले क़सूर की चार तहसीलों में से एक का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ لاہور سے تقریباً ستر کلومیٹر جنوب میں ہے۔", "यह लाहौर से तक़रीबन सत्तर किलोमीटर दक्षिण में है।", "MAP", 0, {"stamp": "~70 km"}),
  ("قصور ضلع کی باقی تحصیلیں قصور، پتوکی اور کوٹ رادھا کشن ہیں۔", "क़सूर ज़िले की बाक़ी तहसीलें क़सूर, पत्तोकी और कोट राधा किशन हैं।", "MAP", 0, {}),
  ("یہ علاقہ ہموار، زرخیز میدانوں پر مشتمل ہے، جہاں نہروں کا جال بچھا ہے۔", "यह इलाक़ा हमवार, ज़रख़ेज़ मैदानों पर मुश्तमिल है, जहाँ नहरों का जाल बिछा है।", "canals crossing flat green farmland, aerial, morning", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں تحصیل کی شہری آبادی تقریباً ایک لاکھ تریسٹھ ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में तहसील की शहरी आबादी तक़रीबन एक लाख तिरसठ हज़ार थी।", "busy town bazaar with shops and carts, people seen from far", 1, {"stamp": "162,708"}),
  ("اور دیہات میں اس سے کہیں زیادہ، تقریباً چھ لاکھ تریسٹھ ہزار لوگ رہتے تھے۔", "और देहात में इससे कहीं ज़्यादा, तक़रीबन छह लाख तिरसठ हज़ार लोग रहते थे।", "villages among wheat fields, aerial", 0, {"stamp": "~663,000", "hit": True}),
  ("تحصیل ستائیس یونین کونسلوں میں بٹی ہوئی ہے۔", "तहसील सत्ताईस यूनियन कौंसिलों में बटी हुई है।", "MAP", 0, {"stamp": "27 UC"}),
  ("انیس سو اٹھانوے میں شہر کی آبادی صرف تقریباً سینتالیس ہزار تھی، یعنی شہر تیزی سے بڑھا ہے۔", "उन्नीस सौ अट्ठानवे में शहर की आबादी सिर्फ़ तक़रीबन सैंतालीस हज़ार थी, यानी शहर तेज़ी से बढ़ा है।", "new houses being built at the edge of a town, daylight", 0, {"stamp": "1998: 47,600"}),
  ("یہاں پنجابی بولی جاتی ہے، اور لاہور قریب ہونے کی وجہ سے بہت سے لوگ روز وہاں کام کرنے جاتے ہیں۔", "यहाँ पंजाबी बोली जाती है, और लाहौर क़रीब होने की वजह से बहुत से लोग रोज़ वहाँ काम करने जाते हैं।", "commuter bus on a highway at dawn, people seen from far", 1, {}),
 ]),
 ("چُنّی کی کہانی", "warm", [
  ("چونیاں کے نام کے بارے میں ایک مشہور کہانی ہے۔", "चूनियाँ के नाम के बारे में एक मशहूर कहानी है।", "old storyteller seen from behind with listeners at dusk, warm light", 1, {}),
  ("کہا جاتا ہے کہ مغل بادشاہ اکبر کے وزیر مال، راجہ ٹوڈر مل، کی ایک بیٹی کا نام چُنّی تھا۔", "कहा जाता है कि मुग़ल बादशाह अकबर के वज़ीर ए माल, राजा टोडर मल, की एक बेटी का नाम चुन्नी था।", "mughal court painting with ministers, no face detail, rich colors", 0, {"label": "چُنّی"}),
  ("اور اسی نام سے شہر کا نام چونیاں پڑا۔", "और इसी नाम से शहर का नाम चूनियाँ पड़ा।", "town name written on an old gate arch, close up", 0, {"hit": True}),
  ("مگر سچ یہ ہے کہ اس کہانی کا کوئی پکا تاریخی ثبوت نہیں ملتا۔ یہ ایک روایت ہی ہے۔", "मगर सच यह है कि इस कहानी का कोई पक्का तारीख़ी सुबूत नहीं मिलता। यह एक रिवायत ही है।", "old manuscript pages with question marks of light, concept", 0, {}),
  ("کہا جاتا ہے کہ مغل دور میں یہاں شاہی فوج کے لیے ہتھیار اور گولہ بارود بنتا تھا، اور اسی دور میں شہر نے اپنی شکل پائی۔", "कहा जाता है कि मुग़ल दौर में यहाँ शाही फ़ौज के लिए हथियार और गोला बारूद बनता था, और इसी दौर में शहर ने अपनी शक्ल पाई।", "blacksmiths seen from far forging metal in an old workshop, painting style", 1, {}),
  ("کچھ لوگ کہتے ہیں کہ شہر پانچ سو سال سے بھی پرانا ہے۔", "कुछ लोग कहते हैं कि शहर पाँच सौ साल से भी पुराना है।", "old brick walls and narrow lanes of a historic town", 0, {}),
  ("پرانے شہر کی تنگ گلیوں اور اینٹوں کے مکانوں میں آج بھی اس پرانے دور کی جھلک ملتی ہے۔", "पुराने शहर की तंग गलियों और ईंटों के मकानों में आज भी उस पुराने दौर की झलक मिलती है।", "narrow lane with old brick houses and a wooden door, warm light", 0, {}),
 ]),
 ("چھانگا مانگا", "epic", [
  ("چونیاں تحصیل کی سب سے بڑی پہچان چھانگا مانگا کا جنگل ہے۔", "चूनियाँ तहसील की सबसे बड़ी पहचान छाँगा माँगा का जंगल है।", "forest entrance gate with tall trees, morning", 0, {"label": "چھانگا مانگا", "hit": True}),
  ("اسے لگانے کا کام اٹھارہ سو چھیاسٹھ میں شروع ہوا۔", "इसे लगाने का काम अठारह सौ छियासठ में शुरू हुआ।", "workers seen from far planting saplings in rows, sepia painting style", 1, {"stamp": "1866"}),
  ("مقصد تھا ریلوے کے لیے لکڑی اور ایندھن پیدا کرنا۔ اس وقت ریل کے انجن لکڑی بھی جلاتے تھے، اور پٹریوں کے نیچے لکڑی کے سلیپر لگتے تھے۔", "मक़सद था रेलवे के लिए लकड़ी और ईंधन पैदा करना। उस वक़्त रेल के इंजन लकड़ी भी जलाते थे, और पटरियों के नीचे लकड़ी के स्लीपर लगते थे।", "wooden railway sleepers stacked beside a track, sepia", 0, {}),
  ("جنگل کا رقبہ تقریباً بارہ ہزار ایکڑ رکھا گیا۔", "जंगल का रक़बा तक़रीबन बारह हज़ार एकड़ रखा गया।", "MAP", 0, {"stamp": "~12,000 acres"}),
  ("یہاں شیشم، توت اور سفیدے جیسے درخت لگائے گئے۔", "यहाँ शीशम, तूत और सफ़ेदे जैसे दरख़्त लगाए गए।", "close up of tree bark and leaves in a forest, morning", 0, {}),
  ("جنگل کے اندر لکڑی ڈھونے کے لیے ایک چھوٹی تنگ پٹری والی ریل بھی بنائی گئی۔", "जंगल के अंदर लकड़ी ढोने के लिए एक छोटी तंग पटरी वाली रेल भी बनाई गई।", "small narrow gauge train among forest trees, afternoon", 0, {"label": "Forest Railway"}),
  ("ایک ذریعے کے مطابق اس کی پٹری تقریباً پچیس کلومیٹر لمبی تھی۔", "एक ज़रिये के मुताबिक़ इसकी पटरी तक़रीबन पच्चीस किलोमीटर लंबी थी।", "narrow railway track disappearing into dense trees", 0, {"stamp": "~25 km"}),
  ("آج یہی چھوٹی ریل سیاحوں کو جنگل کی سیر کراتی ہے۔", "आज यही छोटी रेल सय्याहों को जंगल की सैर कराती है।", "families seen from far riding a small open train through a forest", 1, {}),
  ("جنگل میں ایک جھیل، باغ اور بچوں کے لیے پارک بھی ہے، اور چھٹی کے دن یہاں لاہور سے بہت لوگ آتے ہیں۔", "जंगल में एक झील, बाग़ और बच्चों के लिए पार्क भी है, और छुट्टी के दिन यहाँ लाहौर से बहुत लोग आते हैं।", "small lake with paddle boats surrounded by trees, sunny", 0, {}),
  ("مگر بڑے پیمانے پر درخت کٹنے سے آج یہ جنگل اپنے اصل سائز کے آدھے سے بھی کم رہ گیا ہے۔", "मगर बड़े पैमाने पर दरख़्त कटने से आज यह जंगल अपने असल साइज़ के आधे से भी कम रह गया है।", "tree stumps in a cleared forest patch, grey light, sad", 0, {}),
 ]),
 ("آج کا چونیاں", "upbeat", [
  ("چونیاں کے باہر ایک بڑا صنعتی علاقہ ہے، جسے ملک میں کارخانوں کے بڑے مراکز میں گنا جاتا ہے۔", "चूनियाँ के बाहर एक बड़ा सनअती इलाक़ा है, जिसे मुल्क में कारख़ानों के बड़े मराकिज़ में गिना जाता है।", "industrial estate with factories along a road, aerial", 0, {"label": "Industrial Estate", "hit": True}),
  ("دو ہزار سولہ میں حکومت نے شہر کے کنارے ایک صنعتی زون بھی بنایا۔", "दो हज़ार सोलह में हुकूमत ने शहर के किनारे एक सनअती ज़ोन भी बनाया।", "new factory buildings with workers seen from far", 1, {"stamp": "2016"}),
  ("مگر آج بھی زیادہ تر لوگ کھیتوں سے جڑے ہیں، اور یہاں گندم، چاول اور سبزیاں خوب اگتی ہیں۔", "मगर आज भी ज़्यादा तर लोग खेतों से जुड़े हैं, और यहाँ गेहूँ, चावल और सब्ज़ियाँ ख़ूब उगती हैं।", "farmer seen from behind in a green rice field, morning", 1, {}),
  ("چونیاں کی منڈی میں آس پاس کے دیہات سے اناج اور سبزیاں آتی ہیں، اور یہاں سے لاہور تک جاتی ہیں۔", "चूनियाँ की मंडी में आस पास के देहात से अनाज और सब्ज़ियाँ आती हैं, और यहाँ से लाहौर तक जाती हैं।", "vegetable market with crates and traders seen from far, morning", 1, {}),
 ]),
 ("خدا حافظ چونیاں", "emotional", [
  ("ایک شہر جس کے نام میں ایک کہانی چھپی ہے، اور جس کے پاس انسان کے ہاتھوں لگایا گیا ایک پورا جنگل ہے۔", "एक शहर जिसके नाम में एक कहानी छिपी है, और जिसके पास इंसान के हाथों लगाया गया एक पूरा जंगल है।", "sunset through tall forest trees", 0, {}),
  ("یہ تھا چونیاں۔", "यह था चूनियाँ।", "town at dusk with fields around, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "forest road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chunian (Mughal arms; Chunni legend; ~70 km from Lahore)", "https://en.wikipedia.org/wiki/Chunian"),
 ("Wikipedia, Chunian Tehsil (27 UCs; Changa Manga)", "https://en.wikipedia.org/wiki/Chunian_Tehsil"),
 ("Pakistan Bureau of Statistics, 2017 census results (Chunian Tehsil)", "https://www.pbs.gov.pk/sites/default/files/population/2017/results/05423.pdf"),
 ("Express Tribune, The folklore of Chunian", "https://tribune.com.pk/story/65244/the-folklore-of-chunian"),
 ("Wikipedia, Changa Manga (1866; 12,000 acres)", "https://en.wikipedia.org/wiki/Changa_Manga"),
 ("IRFCA, Changa Manga Forest Railway", "https://irfca.org/articles/changa-manga-forest-railway.html"),
 ("FIBIS, Changa Manga Forest Tramway", "https://wiki.fibis.org/w/Changa_Manga_Forest_Tramway"),
 ("Express Tribune, A trip inside the world of Changa Manga", "https://tribune.com.pk/story/1380183/close-nature-trip-inside-wild-wonderful-world-changa-manga/"),
]

build({"title": "Chunian ki Sair: Insaan ka Lagaya Jangal | چونیاں کی سیر: انسان کا لگایا جنگل",
       "title_ur": "چونیاں کی سیر: انسان کا لگایا جنگل", "thumb_ur": "چونیاں: چھانگا مانگا", "place": "Chunian, Pakistan"},
      ['30.96,73.98', 'چونیاں', 'PAK', 'لاہور@31.55,74.34', 'قصور@31.12,74.45', 'چھانگا مانگا@31.08,73.97'],
      chapters, sources, 'chunian.json')
