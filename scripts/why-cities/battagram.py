from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ہوا میں لٹکی ڈولی", "mystery", [
  ("بائیس اگست دو ہزار تئیس کی صبح۔ ایک گہری کھائی کے اوپر ایک چھوٹی سی ڈولی اچانک رک جاتی ہے۔", "बाईस अगस्त दो हज़ार तेईस की सुबह। एक गहरी खाई के ऊपर एक छोटी सी डोली अचानक रुक जाती है।", "small cable car hanging over a deep green ravine, morning haze", 0, {**S, "stamp": "22.08.2023"}),
  ("اس میں چھ سکول کے بچے اور دو بڑے بیٹھے ہیں، اور نیچے سینکڑوں فٹ گہرائی ہے۔", "इसमें छह स्कूल के बच्चे और दो बड़े बैठे हैं, और नीचे सैकड़ों फ़ुट गहराई है।", "looking down from a high cable into a deep valley, dizzy view", 0, {"hit": True}),
  ("پورا ملک سانس روکے دیکھتا رہا کہ آگے کیا ہو گا۔", "पूरा मुल्क साँस रोके देखता रहा कि आगे क्या होगा।", "people seen from far watching a tv screen in a tea shop, tense", 1, {}),
  ("آج ہم چلیں گے بٹگرام کی سیر پر۔", "आज हम चलेंगे बटग्राम की सैर पर।", "aerial view of a small town in green mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بٹگرام خیبر پختونخوا کے ہزارہ ڈویژن کا ایک پہاڑی ضلع ہے۔", "बटग्राम ख़ैबर पख़्तूनख़्वा के हज़ारा डिवीज़न का एक पहाड़ी ज़िला है।", "MAP", 0, {}),
  ("یہ مانسہرہ کے شمال مغرب میں ہے، اور اس کا رقبہ تقریباً تیرہ سو مربع کلومیٹر ہے۔", "यह मानसेहरा के उत्तर पच्छिम में है, और इसका रक़बा तक़रीबन तेरह सौ मुरब्बा किलोमीटर है।", "MAP", 0, {"stamp": "1,301 km²"}),
  ("یہاں کی زمین اونچی نیچی ہے۔ ہر طرف ڈھلوانیں، ندیاں اور چیڑ کے جنگل ہیں۔", "यहाँ की ज़मीन ऊँची नीची है। हर तरफ़ ढलवानें, नदियाँ और चीड़ के जंगल हैं।", "pine forest on steep slopes with a stream below, misty morning", 0, {}),
  ("پہلے یہ مانسہرہ ضلع کی ایک تحصیل تھا۔ جولائی انیس سو ترانوے میں اسے الگ ضلع بنایا گیا۔", "पहले यह मानसेहरा ज़िले की एक तहसील था। जुलाई उन्नीस सौ तिरानवे में इसे अलग ज़िला बनाया गया।", "MAP", 0, {"stamp": "1993"}),
  ("دو ہزار تئیس کی مردم شماری میں ضلع کی آبادی تقریباً پانچ لاکھ چون ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में ज़िले की आबादी तक़रीबन पाँच लाख चव्वन हज़ार थी।", "terraced fields and villages on steep slopes, aerial", 0, {"stamp": "554,133", "hit": True}),
  ("اس میں سے بٹگرام تحصیل میں تقریباً تین لاکھ چھتیس ہزار، اور الائی میں تقریباً دو لاکھ اٹھارہ ہزار لوگ تھے۔", "इसमें से बटग्राम तहसील में तक़रीबन तीन लाख छत्तीस हज़ार, और अलाई में तक़रीबन दो लाख अठारह हज़ार लोग थे।", "MAP", 0, {}),
  ("جنوری دو ہزار تئیس میں الائی کو بھی الگ ضلع بنانے کا اعلان ہوا۔", "जनवरी दो हज़ार तेईस में अलाई को भी अलग ज़िला बनाने का ऐलान हुआ।", "mountain valley with scattered houses and forests, morning", 0, {"label": "الائی"}),
  ("یہاں پشتو زیادہ بولی جاتی ہے، اور لوگ زیادہ تر کھیتی باڑی اور مویشی پال کر گزارا کرتے ہیں۔", "यहाँ पश्तो ज़्यादा बोली जाती है, और लोग ज़्यादा तर खेती बाड़ी और मवेशी पाल कर गुज़ारा करते हैं।", "shepherd seen from far with goats on a mountain path", 1, {}),
  ("پہاڑی ڈھلوانوں پر سیڑھی دار کھیت بنائے گئے ہیں، جن میں مکئی اور گندم اگتی ہے۔", "पहाड़ी ढलवानों पर सीढ़ीदार खेत बनाए गए हैं, जिनमें मक्की और गेहूँ उगती है।", "terraced maize fields on a mountain slope, golden light", 0, {}),
 ]),
 ("شاہراہ قراقرم", "epic", [
  ("بٹگرام شاہراہ قراقرم کے بڑے شہروں میں سے ایک ہے۔", "बटग्राम शाहराह ए क़राक़ुरम के बड़े शहरों में से एक है।", "mountain highway winding through a town with trucks, aerial", 0, {"label": "KKH"}),
  ("یہ تقریباً تیرہ سو کلومیٹر لمبی سڑک ہے، جو پاکستان کو چین سے جوڑتی ہے۔", "यह तक़रीबन तेरह सौ किलोमीटर लंबी सड़क है, जो पाकिस्तान को चीन से जोड़ती है।", "MAP", 0, {"stamp": "~1,300 km", "hit": True}),
  ("ضلع کے تھاکوٹ مقام پر یہ سڑک پہلی بار دریائے سندھ سے ملتی ہے، اور پھر دور تک دریا کے ساتھ چلتی ہے۔", "ज़िले के थाकोट मक़ाम पर यह सड़क पहली बार दरियाए सिंध से मिलती है, और फिर दूर तक दरिया के साथ चलती है।", "highway meeting a wide grey river in a deep gorge, afternoon", 0, {"label": "تھاکوٹ"}),
  ("یہاں سے آگے سڑک جگلوٹ تک دریائے سندھ کے کنارے کنارے پہاڑوں میں راستہ بناتی ہے۔", "यहाँ से आगे सड़क जगलोट तक दरियाए सिंध के किनारे किनारे पहाड़ों में रास्ता बनाती है।", "road carved into cliffs above a river gorge, dramatic", 0, {}),
  ("تھاکوٹ میں دریائے سندھ پر ایک پل ہے، جسے یویی پل، یعنی دوستی کا پل کہا جاتا ہے۔", "थाकोट में दरियाए सिंध पर एक पुल है, जिसे यूयी पुल, यानी दोस्ती का पुल कहा जाता है।", "arched bridge over a mountain river with trucks crossing", 0, {"label": "Youyi Bridge"}),
  ("دو ہزار چار میں اس کا یہ چینی نام رکھا گیا، ان پاکستانی اور چینی مزدوروں کی یاد میں جو شاہراہ بناتے ہوئے جان سے گئے۔", "दो हज़ार चार में इसका यह चीनी नाम रखा गया, उन पाकिस्तानी और चीनी मज़दूरों की याद में जो शाहराह बनाते हुए जान से गए।", "memorial plaque on a rock beside a mountain road, close up", 0, {"stamp": "2004"}),
  ("پرانا پل انیس سو چھیاسٹھ سے اٹھہتر کے بیچ بنا تھا، اور نیا پل اسی کے ساتھ ہے۔", "पुराना पुल उन्नीस सौ छियासठ से अठहत्तर के बीच बना था, और नया पुल इसी के साथ है।", "two bridges side by side over a river, wide shot", 0, {"stamp": "1966–78"}),
  ("مستقبل میں دریا پر بننے والے ڈیموں کی وجہ سے شاہراہ کا کچھ حصہ پانی میں ڈوب جائے گا، اور نیا راستہ بنایا جا رہا ہے۔", "मुस्तक़बिल में दरिया पर बनने वाले डैमों की वजह से शाहराह का कुछ हिस्सा पानी में डूब जाएगा, और नया रास्ता बनाया जा रहा है।", "new road construction on a mountain side with machinery", 0, {}),
  ("ہر روز سامان سے لدے ٹرک اور سیاحوں کی گاڑیاں اسی راستے سے گزرتی ہیں۔", "हर रोज़ सामान से लदे ट्रक और सय्याहों की गाड़ियाँ इसी रास्ते से गुज़रती हैं।", "decorated trucks on a mountain highway, afternoon", 0, {}),
 ]),
 ("ریسکیو", "sad", [
  ("اب واپس اسی ڈولی کی طرف چلتے ہیں، جو الائی کی ایک کھائی کے اوپر لٹکی ہوئی تھی۔", "अब वापस इसी डोली की तरफ़ चलते हैं, जो अलाई की एक खाई के ऊपर लटकी हुई थी।", "cable car stuck mid air between two mountains, wide shot", 0, {}),
  ("ایک تار ٹوٹ گیا تھا، اور ڈولی بیچ راستے میں رک گئی۔ بچوں کی عمریں دس سے سولہ سال کے بیچ تھیں۔", "एक तार टूट गया था, और डोली बीच रास्ते में रुक गई। बच्चों की उम्रें दस से सोलह साल के बीच थीं।", "broken steel cable close up against the sky", 0, {"stamp": "10–16"}),
  ("یہ بچے روز اسی ڈولی سے سکول جاتے تھے، کیونکہ پہاڑوں میں سڑک کا سفر بہت لمبا ہے۔", "यह बच्चे रोज़ इसी डोली से स्कूल जाते थे, क्योंकि पहाड़ों में सड़क का सफ़र बहुत लंबा है।", "children seen from far walking on a mountain trail with school bags", 1, {}),
  ("ڈولی زمین سے تقریباً نو سو فٹ اوپر تھی۔", "डोली ज़मीन से तक़रीबन नौ सौ फ़ुट ऊपर थी।", "MAP", 0, {"stamp": "~900 ft"}),
  ("فوج کے کمانڈوز ہیلی کاپٹر لے کر پہنچے، اور مقامی لوگوں نے بھی اپنے طریقے سے مدد کی۔", "फ़ौज के कमांडोज़ हेलीकॉप्टर ले कर पहुँचे, और मक़ामी लोगों ने भी अपने तरीक़े से मदद की।", "military helicopter hovering near a cable car over a valley", 0, {"hit": True}),
  ("ہیلی کاپٹر کی ہوا سے ڈولی ہلنے لگتی تھی، اس لیے کام بہت احتیاط سے کرنا پڑا۔", "हेलीकॉप्टर की हवा से डोली हिलने लगती थी, इस लिए काम बहुत एहतियात से करना पड़ा।", "cable car swaying in the wind, close up, tense", 0, {}),
  ("شام کے بعد مقامی ماہرین کی مدد سے ایک عارضی چیئر لفٹ کے ذریعے بچوں کو ایک ایک کر کے نکالا گیا۔", "शाम के बाद मक़ामी माहिरीन की मदद से एक आरज़ी चेयर लिफ़्ट के ज़रिये बच्चों को एक एक कर के निकाला गया।", "small rescue chair moving on a cable at night with torch light", 0, {}),
  ("تقریباً چودہ پندرہ گھنٹے کی کوشش کے بعد، رات کو، آخرکار سب آٹھ لوگ بحفاظت نیچے اتار لیے گئے۔", "तक़रीबन चौदह पंद्रह घंटे की कोशिश के बाद, रात को, आख़िरकार सब आठ लोग बहिफ़ाज़त नीचे उतार लिए गए।", "crowd seen from far cheering at night with torch lights in a valley", 1, {"stamp": "8/8"}),
  ("اس واقعے کے بعد حکومت نے ملک بھر میں ایسی ڈولیوں کی جانچ کا اعلان کیا۔", "इस वाक़िये के बाद हुकूमत ने मुल्क भर में ऐसी डोलियों की जाँच का ऐलान किया।", "inspector seen from far checking cable car machinery", 1, {}),
  ("یہ واقعہ یاد دلاتا ہے کہ پہاڑوں میں رہنے والوں کے لیے محفوظ سڑکیں اور پل کتنے ضروری ہیں۔", "यह वाक़िया याद दिलाता है कि पहाड़ों में रहने वालों के लिए महफ़ूज़ सड़कें और पुल कितने ज़रूरी हैं।", "children seen from far crossing a new footbridge in mountains, sunny", 1, {}),
 ]),
 ("خدا حافظ بٹگرام", "emotional", [
  ("ایک ضلع جہاں سے شاہراہ قراقرم دریائے سندھ سے ملتی ہے، اور جہاں ایک رات پورا ملک آٹھ لوگوں کے لیے دعا کرتا رہا۔", "एक ज़िला जहाँ से शाहराह ए क़राक़ुरम दरियाए सिंध से मिलती है, और जहाँ एक रात पूरा मुल्क आठ लोगों के लिए दुआ करता रहा।", "green mountains at sunset with a river below", 0, {}),
  ("یہ تھا بٹگرام۔", "यह था बटग्राम।", "mountain town lights at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Yahoo/HuffPost, 8 people rescued after getting stuck 900 feet above ground", "https://uk.news.yahoo.com/8-people-rescued-pakistan-getting-185625478.html"),
 ("Wikipedia, Battagram District (district July 1993)", "https://en.wikipedia.org/wiki/Battagram_District"),
 ("CityPopulation.de, Batagram District (2023: 554,133)", "https://www.citypopulation.de/en/pakistan/khyberpakhtunkhwa/admin/603__batagram"),
 ("Wikipedia, Allai District (23 January 2023)", "https://en.wikipedia.org/wiki/Allai_District"),
 ("Wikipedia, Karakoram Highway", "https://en.wikipedia.org/wiki/Karakoram_Highway"),
 ("Wikipedia, Youyi Bridge (Thakot; renamed 2004)", "https://en.wikipedia.org/wiki/Youyi_Bridge"),
 ("Dawn, Bridge on Karakoram Highway renamed", "https://www.dawn.com/news/367772"),
 ("Dawn, Battagram cable car: all 8 passengers rescued", "https://www.dawn.com/news/1771546"),
 ("NPR, Pakistan rescue: cable car children trapped", "https://www.npr.org/2023/08/22/1195189302/pakistan-rescue-cable-car-children-trapped"),
 ("Al Jazeera, Eight rescued from dangling cable car in Pakistan", "https://www.aljazeera.com/news/2023/8/22/eight-rescued-from-dangling-cable-car-in-pakistan-after-day-long-ordeal"),
 ("Irish Times, All eight people rescued from cable car", "https://www.irishtimes.com/world/asia-pacific/2023/08/22/all-eight-people-rescued-from-cable-car-dangling-above-pakistan-ravine/"),
]

build({"title": "Battagram ki Sair: Hawa mein Latki Doli | بٹگرام کی سیر: ہوا میں لٹکی ڈولی",
       "title_ur": "بٹگرام کی سیر: ہوا میں لٹکی ڈولی", "thumb_ur": "بٹگرام: آٹھ زندگیاں", "place": "Battagram, Pakistan"},
      ['34.68,73.02', 'بٹگرام', 'PAK', 'مانسہرہ@34.33,73.20', 'تھاکوٹ@34.86,72.92', 'الائی@34.82,73.10'],
      chapters, sources, 'battagram.json')
