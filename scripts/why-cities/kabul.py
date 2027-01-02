from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑوں میں گھرا شہر", "mystery", [
  ("چاروں طرف خشک پہاڑ، بیچ میں ایک وادی، اور وادی میں ایک دریا۔", "चारों तरफ़ ख़ुश्क पहाड़, बीच में एक वादी, और वादी में एक दरिया।", "city in a wide valley ringed by dry mountains, morning haze", 0, S),
  ("اس دریا کے نام پر ایک پورے شہر کا نام ہے۔", "इस दरिया के नाम पर एक पूरे शहर का नाम है।", "river flowing through a city, old bridge", 0, {"hit": True}),
  ("آج ہم چلیں گے کابل کی سیر پر۔", "आज हम चलेंगे काबुल की सैर पर।", "aerial view of a mountain city at golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کابل افغانستان کا دارالحکومت، اور اس کا سب سے بڑا شہر ہے۔", "काबुल अफ़ग़ानिस्तान का दारुल हुकूमत, और उसका सबसे बड़ा शहर है।", "MAP", 0, {}),
  ("یہ سمندر سے تقریباً اٹھارہ سو میٹر اونچا ہے، اسی لیے یہاں کی سردیاں سخت ہوتی ہیں۔", "यह समंदर से तक़रीबन अठारह सौ मीटर ऊँचा है, इसी लिए यहाँ की सर्दियाँ सख़्त होती हैं।", "snow on rooftops of a mountain city in winter", 0, {"stamp": "~1,800 m", "hit": True}),
  ("اس کی آبادی کئی ملین ہے، مگر ذرائع کے عدد ایک دوسرے سے نہیں ملتے، اس لیے ہم کوئی پکا عدد نہیں بتا رہے۔", "इसकी आबादी कई मिलियन है, मगर ज़राए के अदद एक दूसरे से नहीं मिलते, इसलिए हम कोई पक्का अदद नहीं बता रहे।", "busy street, people seen from behind, medium shot", 1, {}),
 ]),
 ("دریائے کابل", "epic", [
  ("دریائے کابل بہت پرانا نام ہے۔ ہندوستان کی قدیم کتاب رگ وید میں اسے کُبھا کہا گیا ہے۔", "दरिया-ए-काबुल बहुत पुराना नाम है। हिंदुस्तान की क़दीम किताब ऋग्वेद में इसे कुभा कहा गया है।", "ancient river valley at dawn, mist", 0, {"label": "Kabul River", "hit": True}),
  ("یہی دریا مشرق کی طرف بہتا ہوا پاکستان میں داخل ہوتا ہے، اور اٹک کے قریب دریائے سندھ سے مل جاتا ہے۔", "यही दरिया मशरिक़ की तरफ़ बहता हुआ पाकिस्तान में दाख़िल होता है, और अटक के क़रीब दरिया-ए-सिंध से मिल जाता है।", "MAP", 0, {}),
 ]),
 ("باغِ بابر", "emotional", [
  ("مغل سلطنت کی بنیاد رکھنے والا بادشاہ بابر کابل سے بہت محبت کرتا تھا۔", "मुग़ल सल्तनत की बुनियाद रखने वाला बादशाह बाबर काबुल से बहुत मोहब्बत करता था।", "terraced mughal garden on a hillside with old walls", 0, {"hit": True}),
  ("اس کی وفات آگرہ میں ہوئی، مگر اس کی خواہش کے مطابق اسے کابل کے ایک باغ میں دفن کیا گیا۔", "उसकी वफ़ात आगरा में हुई, मगर उसकी ख़्वाहिश के मुताबिक़ उसे काबुल के एक बाग़ में दफ़्न किया गया।", "marble enclosure in a quiet garden, trees", 0, {"label": "Bagh-e Babur"}),
  ("آج یہ جگہ باغِ بابر کہلاتی ہے، اور اسے مرمت کر کے دوبارہ سنوارا گیا ہے۔", "आज यह जगह बाग़-ए-बाबर कहलाती है, और इसे मरम्मत कर के दोबारा सँवारा गया है।", "garden terraces with water channel, wide shot", 0, {}),
 ]),
 ("پرانی دیواریں", "suspense", [
  ("شہر کے اوپر پہاڑی پر بالا حصار ہے، ایک پرانا قلعہ جو صدیوں سے کابل کی نگرانی کرتا رہا۔", "शहर के ऊपर पहाड़ी पर बाला हिसार है, एक पुराना क़िला जो सदियों से काबुल की निगरानी करता रहा।", "ruined fortress walls on a hill above a city", 0, {"label": "Bala Hissar", "hit": True}),
  ("شہر کے جنوب مغرب میں دارالامان محل ہے، جو انیس سو بیس کی دہائی میں بنا۔", "शहर के दक्षिण पश्चिम में दारुल अमान महल है, जो उन्नीस सौ बीस की दहाई में बना।", "grand european style palace on a low hill", 0, {"label": "Darul Aman Palace", "stamp": "1920s"}),
  ("کئی جنگوں میں یہ بری طرح ٹوٹا، اور دو ہزار انیس میں مرمت کے بعد دوبارہ کھلا۔", "कई जंगों में यह बुरी तरह टूटा, और दो हज़ार उन्नीस में मरम्मत के बाद दोबारा खुला।", "restored palace facade, golden hour", 0, {"stamp": "2019"}),
 ]),
 ("پشاور کا پڑوسی", "upbeat", [
  ("کابل سے جلال آباد، پھر طورخم، اور پھر درہ خیبر کے راستے پشاور۔ یہ صدیوں پرانا تجارتی راستہ ہے۔", "काबुल से जलालाबाद, फिर तोरख़म, और फिर दर्रा-ए-ख़ैबर के रास्ते पेशावर। यह सदियों पुराना तिजारती रास्ता है।", "MAP", 0, {"hit": True}),
  ("اور افغانستان کا قومی کھانا، کابلی پلاؤ، اسی شہر کا نام اپنے ساتھ لیے پھرتا ہے۔", "और अफ़ग़ानिस्तान का क़ौमी खाना, काबुली पुलाव, इसी शहर का नाम अपने साथ लिए फिरता है।", "rice pilaf with carrots and raisins on a large plate, close-up", 0, {}),
 ]),
 ("خدا حافظ کابل", "emotional", [
  ("پہاڑوں کے بیچ، ایک دریا کے کنارے، ہزاروں سال پرانا شہر۔", "पहाड़ों के बीच, एक दरिया के किनारे, हज़ारों साल पुराना शहर।", "mountain city at dusk, lights coming on", 0, {}),
  ("یہ تھا کابل۔", "यह था काबुल।", "valley city at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Kabul (capital and largest city; elevation; Bala Hissar; population estimates)", "https://en.wikipedia.org/wiki/Kabul"),
 ("Wikipedia, Kabul River (Kubha in the Rigveda; joins the Indus near Attock)", "https://en.wikipedia.org/wiki/Kabul_River"),
 ("Wikipedia, Gardens of Babur (Babur's burial in Kabul; restoration)", "https://en.wikipedia.org/wiki/Gardens_of_Babur"),
 ("Wikipedia, Darul Aman Palace (built 1920s; restored, reopened 2019)", "https://en.wikipedia.org/wiki/Darul_Aman_Palace"),
 ("Wikipedia, Kabuli palaw (national dish of Afghanistan)", "https://en.wikipedia.org/wiki/Kabuli_palaw"),
]

build({"title": "Kabul ki Sair: Pahaarun mein Ghira Shehar | کابل کی سیر: پہاڑوں میں گھرا شہر",
       "title_ur": "کابل کی سیر: پہاڑوں میں گھرا شہر", "thumb_ur": "کابل", "place": "Kabul, Afghanistan"},
      ['34.53,69.17', 'کابل', 'AFG', 'جلال آباد@34.43,70.45', 'پشاور@34.01,71.58', 'اٹک@33.77,72.36'],
      chapters, sources, 'kabul.json')
