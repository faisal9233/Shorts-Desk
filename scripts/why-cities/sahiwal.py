from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو ناموں کا شہر", "mystery", [
  ("ایک شہر، جس کا نام سو سال تک ایک انگریز افسر کے نام پر رہا۔", "एक शहर, जिसका नाम सौ साल तक एक अंग्रेज़ अफ़सर के नाम पर रहा।", "old colonial railway station sign board in a small town, sepia look", 0, S),
  ("اور اس کے پاس ایک ایسا پرانا شہر دفن ہے، جو ساڑھے چار ہزار سال پرانا ہے۔", "और इसके पास एक ऐसा पुराना शहर दफ़्न है, जो साढ़े चार हज़ार साल पुराना है।", "ancient brick ruins of a city with drains and walls, aerial, morning light", 0, {"hit": True}),
  ("اور یہاں کی ایک گائے دنیا کے ستائیس ملکوں تک پہنچ چکی ہے۔", "और यहाँ की एक गाय दुनिया के सत्ताईस मुल्कों तक पहुँच चुकी है।", "reddish brown humped cow standing in a green field, morning light", 0, {}),
  ("آج ہم چلیں گے ساہیوال کی سیر پر۔", "आज हम चलेंगे साहीवाल की सैर पर।", "aerial view of a punjabi city with green fields and a railway line, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ساہیوال پنجاب میں، لاہور اور ملتان کے بیچ ہے۔", "साहीवाल पंजाब में, लाहौर और मुल्तान के बीच है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً پانچ لاکھ اڑتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन पाँच लाख अड़तीस हज़ार थी।", "busy city road with rickshaws and shops, people seen from far, afternoon", 1, {"stamp": "538,344"}),
  ("یہ ساہیوال ڈویژن کا صدر مقام ہے، جس میں اوکاڑہ اور پاکپتن کے اضلاع بھی آتے ہیں۔", "यह साहीवाल डिवीज़न का सदर मक़ाम है, जिसमें ओकाड़ा और पाकपत्तन के ज़िले भी आते हैं।", "MAP", 0, {"label": "ساہیوال ڈویژن"}),
  ("پاکپتن، جس کی سیر ہم اس سلسلے کی پہلی قسط میں کر چکے ہیں، یہاں سے زیادہ دور نہیں۔", "पाकपत्तन, जिसकी सैर हम इस सिलसिले की पहली क़िस्त में कर चुके हैं, यहाँ से ज़्यादा दूर नहीं।", "MAP", 0, {}),
  ("یہ علاقہ پنجاب کی زرخیز زمین کا حصہ ہے، جہاں گندم، کپاس اور مکئی اگتی ہے۔", "यह इलाक़ा पंजाब की ज़रख़ेज़ ज़मीन का हिस्सा है, जहाँ गेहूँ, कपास और मक्का उगती है।", "golden wheat field at harvest with a tractor, warm light", 0, {}),
  ("لاہور سے کراچی جانے والی بڑی ریلوے لائن بھی اسی شہر سے گزرتی ہے۔", "लाहौर से कराची जाने वाली बड़ी रेलवे लाइन भी इसी शहर से गुज़रती है।", "passenger train passing a small station platform, afternoon", 0, {}),
  ("شہر میں کالج، ہسپتال اور بڑے بازار ہیں، اور آس پاس کے دیہات کے لوگ یہیں خریداری کرنے آتے ہیں۔", "शहर में कॉलेज, हस्पताल और बड़े बाज़ार हैं, और आस पास के देहात के लोग यहीं ख़रीदारी करने आते हैं।", "busy cloth bazaar with colorful fabric, people seen from far", 1, {}),
 ]),
 ("منٹگمری سے ساہیوال", "epic", [
  ("انگریز دور کے شروع میں اس ضلع کا صدر مقام گوگیرہ تھا، جو یہاں سے کچھ دور ایک قصبہ ہے۔", "अंग्रेज़ दौर के शुरू में इस ज़िले का सदर मक़ाम गोगेरा था, जो यहाँ से कुछ दूर एक क़स्बा है।", "small old town with a colonial bungalow and trees, sepia look", 0, {"label": "گوگیرہ"}),
  ("اٹھارہ سو ستاون میں اسی علاقے میں کھرل قبیلے کے ایک سردار نے انگریزوں کے خلاف بغاوت کی قیادت کی۔", "अठारह सौ सत्तावन में इसी इलाक़े में खरल क़बीले के एक सरदार ने अंग्रेज़ों के ख़िलाफ़ बग़ावत की क़यादत की।", "horsemen seen from far in a forest of thorny trees at dusk, painting style", 1, {"stamp": "1857"}),
  ("کہا جاتا ہے کہ گوگیرہ کی جیل توڑ کر قیدیوں کو آزاد کیا گیا، اور ستمبر میں وہ سردار ایک جھڑپ میں مارا گیا۔", "कहा जाता है कि गोगेरा की जेल तोड़ कर क़ैदियों को आज़ाद किया गया, और सितंबर में वह सरदार एक झड़प में मारा गया।", "old jail gate broken open at night, smoke, painting style", 0, {}),
  ("آج بھی اس علاقے میں اس کی بہادری کے قصے اور لوک گیت سنائے جاتے ہیں۔", "आज भी इस इलाक़े में उसकी बहादुरी के क़िस्से और लोक गीत सुनाए जाते हैं।", "village singer seen from behind with a dhol at night by a fire", 1, {}),
  ("اٹھارہ سو پینسٹھ میں یہاں سے ریلوے لائن گزری، اور ضلع کا صدر مقام گوگیرہ سے ریلوے لائن پر ایک گاؤں میں منتقل کر دیا گیا۔", "अठारह सौ पैंसठ में यहाँ से रेलवे लाइन गुज़री, और ज़िले का सदर मक़ाम गोगेरा से रेलवे लाइन पर एक गाँव में मुंतक़िल कर दिया गया।", "steam train arriving at a new small station in open country, sepia", 0, {"stamp": "1865"}),
  ("اس کا نام پنجاب کے لیفٹیننٹ گورنر سر رابرٹ منٹگمری کے نام پر رکھا گیا۔ منٹگمری۔", "इसका नाम पंजाब के लेफ़्टिनेंट गवर्नर सर रॉबर्ट मॉन्टगोमरी के नाम पर रखा गया। मॉन्टगोमरी।", "old colonial office building with a name board, sepia look", 0, {"label": "Montgomery", "hit": True}),
  ("تقریباً سو سال تک یہ شہر اسی نام سے جانا گیا۔", "तक़रीबन सौ साल तक यह शहर इसी नाम से जाना गया।", "old letters and stamps with an english town name, close up", 0, {}),
  ("پھر انیس سو چھیاسٹ سڑسٹھ کے آس پاس حکومت نے اس کا نام بدل کر ساہیوال رکھ دیا۔", "फिर उन्नीस सौ छियासठ सड़सठ के आस पास हुकूमत ने इसका नाम बदल कर साहीवाल रख दिया।", "MAP", 0, {"stamp": "1966–67", "label": "ساہیوال"}),
  ("کہا جاتا ہے کہ یہ نام یہاں کے ساہی قبیلے سے نکلا، جو اس علاقے میں رہتا تھا۔", "कहा जाता है कि यह नाम यहाँ के साही क़बीले से निकला, जो इस इलाक़े में रहता था।", "village elders seen from far under a banyan tree, warm evening light", 1, {}),
  ("مگر پرانی عمارتوں اور سرکاری کاغذوں میں آج بھی کہیں کہیں منٹگمری کا نام نظر آ جاتا ہے۔", "मगर पुरानी इमारतों और सरकारी काग़ज़ों में आज भी कहीं कहीं मॉन्टगोमरी का नाम नज़र आ जाता है।", "faded old english lettering on a colonial building wall, close up", 0, {}),
 ]),
 ("ہڑپہ", "mystery", [
  ("ساہیوال سے تقریباً پچیس کلومیٹر مغرب میں دنیا کی سب سے پرانی تہذیبوں میں سے ایک کا شہر ہے۔ ہڑپہ۔", "साहीवाल से तक़रीबन पच्चीस किलोमीटर मग़रिब में दुनिया की सबसे पुरानी तहज़ीबों में से एक का शहर है। हड़प्पा।", "MAP", 0, {"label": "ہڑپہ", "stamp": "25 km"}),
  ("یہ سندھ کی وادی کی تہذیب کا بڑا شہر تھا، اسی تہذیب کا جس کا ایک اور شہر موہنجو داڑو ہے۔", "यह सिंध की वादी की तहज़ीब का बड़ा शहर था, उसी तहज़ीब का जिसका एक और शहर मोहनजोदड़ो है।", "ancient brick walls and well with neat brickwork, morning light", 0, {}),
  ("یہ شہر تقریباً ساڑھے چار ہزار سال پہلے اپنے عروج پر تھا، اور ہزاروں لوگ یہاں رہتے تھے۔", "यह शहर तक़रीबन साढ़े चार हज़ार साल पहले अपने उरूज पर था, और हज़ारों लोग यहाँ रहते थे।", "reconstruction painting of an ancient brick city with busy streets, warm light", 1, {"stamp": "~4500 saal"}),
  ("اسی شہر کے نام پر پوری تہذیب کو ہڑپہ تہذیب بھی کہا جاتا ہے۔", "इसी शहर के नाम पर पूरी तहज़ीब को हड़प्पा तहज़ीब भी कहा जाता है।", "ancient seal with an animal carving, macro, soft light", 0, {}),
  ("یہاں کے لوگ پکی اینٹوں کے گھر بناتے تھے، اور ان کے شہر میں نالیاں اور کنویں تھے۔", "यहाँ के लोग पक्की ईंटों के घर बनाते थे, और उनके शहर में नालियाँ और कुएँ थे।", "ancient covered drain made of bricks, close up, side light", 0, {"hit": True}),
  ("انیسویں صدی میں جب لاہور ملتان ریلوے بنی، تو ٹھیکیداروں نے ہڑپہ کی بہت سی پرانی اینٹیں اٹھا کر پٹری کے نیچے ڈال دیں۔", "उन्नीसवीं सदी में जब लाहौर मुल्तान रेलवे बनी, तो ठेकेदारों ने हड़प्पा की बहुत सी पुरानी ईंटें उठा कर पटरी के नीचे डाल दीं।", "old railway track with ancient bricks under it, close up, sad", 0, {}),
  ("انیس سو بیس اکیس میں یہاں باقاعدہ کھدائی شروع ہوئی، اور دنیا کو اس بھولی ہوئی تہذیب کا پتا چلا۔", "उन्नीस सौ बीस इक्कीस में यहाँ बाक़ायदा खुदाई शुरू हुई, और दुनिया को इस भूली हुई तहज़ीब का पता चला।", "early 1900s archaeological excavation with workers seen from far, sepia look", 1, {"stamp": "1920–21"}),
  ("یہاں سے مہریں، مٹی کے برتن، زیور اور کھلونے ملے، جو آج ہڑپہ کے میوزیم میں رکھے ہیں۔", "यहाँ से मुहरें, मिट्टी के बर्तन, ज़ेवर और खिलौने मिले, जो आज हड़प्पा के म्यूज़ियम में रखे हैं।", "ancient clay seals and beads displayed in a museum case, close up", 0, {}),
  ("ان مہروں پر ایک ایسی لکھائی ہے، جسے آج تک کوئی پوری طرح نہیں پڑھ سکا۔", "इन मुहरों पर एक ऐसी लिखाई है, जिसे आज तक कोई पूरी तरह नहीं पढ़ सका।", "close up of undeciphered symbols on an ancient seal, dramatic light", 0, {"hit": True}),
  ("یہ تہذیب کیوں ختم ہوئی، اس پر آج بھی ماہرین کی رائے ایک نہیں۔", "यह तहज़ीब क्यों ख़त्म हुई, इस पर आज भी माहिरीन की राय एक नहीं।", "empty ancient street with dust blowing at dusk, mysterious", 0, {}),
 ]),
 ("ساہیوال کی گائے", "warm", [
  ("دنیا میں گائے کی ایک نسل کا نام اسی شہر پر ہے۔ ساہیوال گائے۔", "दुनिया में गाय की एक नस्ल का नाम इसी शहर पर है। साहीवाल गाय।", "herd of reddish brown humped cows walking on a village road, dust, sunset", 0, {"label": "Sahiwal cattle", "hit": True}),
  ("یہ نسل اسی علاقے میں پروان چڑھی، اور زیادہ دودھ دینے کے لیے مشہور ہوئی۔", "यह नस्ल इसी इलाक़े में परवान चढ़ी, और ज़्यादा दूध देने के लिए मशहूर हुई।", "farmer seen from behind milking a cow into a steel bucket, morning", 1, {}),
  ("اس کا رنگ عام طور پر سرخی مائل بھورا ہوتا ہے، اور اس کی پیٹھ پر کوہان ہوتا ہے۔", "इसका रंग आम तौर पर सुर्ख़ी माइल भूरा होता है, और इसकी पीठ पर कोहान होता है।", "close up of a reddish brown cow's hump and head, soft light", 0, {}),
  ("آج یہ نسل تقریباً ستائیس ملکوں میں پائی جاتی ہے۔", "आज यह नस्ल तक़रीबन सत्ताईस मुल्कों में पाई जाती है।", "MAP", 0, {"stamp": "27 ملک"}),
  ("گرم موسم میں بھی یہ اچھی طرح رہتی ہے، اس لیے کئی گرم ملکوں میں اسے پالا جاتا ہے۔", "गर्म मौसम में भी यह अच्छी तरह रहती है, इसलिए कई गर्म मुल्कों में इसे पाला जाता है।", "cows resting under a tree in hot sun, heat haze, wide shot", 0, {}),
  ("یوں ساہیوال کا نام کھیتوں سے نکل کر دنیا کے دوسرے کونوں تک پہنچ گیا۔", "यूँ साहीवाल का नाम खेतों से निकल कर दुनिया के दूसरे कोनों तक पहुँच गया।", "cows grazing in a faraway tropical pasture with palm trees", 0, {}),
 ]),
 ("بجلی کا کارخانہ", "modern", [
  ("ساہیوال کے پاس ایک بڑا بجلی گھر ہے، جو کوئلے سے بجلی بناتا ہے۔", "साहीवाल के पास एक बड़ा बिजली घर है, जो कोयले से बिजली बनाता है।", "large power plant with cooling towers and chimneys, aerial, morning", 0, {}),
  ("یہ چین پاکستان اقتصادی راہداری کے منصوبوں میں سے ایک ہے، اور دو ہزار سترہ میں اس کا افتتاح ہوا۔", "यह चीन पाकिस्तान इक़्तिसादी राहदारी के मंसूबों में से एक है, और दो हज़ार सत्रह में इसका इफ़्तिताह हुआ।", "workers seen from far in helmets at a power plant, daylight", 1, {"stamp": "2017"}),
  ("اس میں چھ سو ساٹھ میگاواٹ کے دو یونٹ ہیں، یعنی کل تیرہ سو بیس میگاواٹ۔", "इसमें छह सौ साठ मेगावाट के दो यूनिट हैं, यानी कुल तेरह सौ बीस मेगावाट।", "power lines stretching across fields toward a plant at sunset", 0, {"stamp": "1,320 MW", "hit": True}),
  ("یہ بجلی ملک کے لاکھوں گھروں تک پہنچتی ہے۔", "यह बिजली मुल्क के लाखों घरों तक पहुँचती है।", "city lights at night seen from above, warm glow", 0, {}),
  ("مگر کوئلے کے بجلی گھروں سے دھواں بھی نکلتا ہے، اس لیے ماحول پر اس کے اثر کی بحث بھی ہوتی رہی ہے۔", "मगर कोयले के बिजली घरों से धुआँ भी निकलता है, इसलिए माहौल पर इसके असर की बहस भी होती रही है।", "smoke rising from tall chimneys against a hazy sky", 0, {}),
 ]),
 ("خدا حافظ ساہیوال", "emotional", [
  ("ایک شہر جس نے اپنا پرانا نام واپس لیا، اور جس کے پاس دنیا کی پرانی تہذیب کی یادیں دفن ہیں۔", "एक शहर जिसने अपना पुराना नाम वापस लिया, और जिसके पास दुनिया की पुरानी तहज़ीब की यादें दफ़्न हैं।", "ancient ruins at sunset with fields beyond", 0, {}),
  ("جہاں ایک سردار کی بہادری کے قصے ہیں، دودھ دینے والی مشہور گائیں ہیں، اور بڑی بڑی بجلی کی مشینیں۔", "जहाँ एक सरदार की बहादुरी के क़िस्से हैं, दूध देने वाली मशहूर गाएँ हैं, और बड़ी बड़ी बिजली की मशीनें।", "village at dusk with cows and power lines in the distance", 0, {}),
  ("یہ تھا ساہیوال۔", "यह था साहीवाल।", "cows walking home at dusk on a village road, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "railway line through green fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gogera", "https://en.wikipedia.org/wiki/Gogera"),
 ("The News (TNS), Valour, deceit and betrayal in Gogera", "https://thenews.com.pk/tns/detail/558491-valour-deceit-betrayal-in-gogera-okara"),
 ("Punjab Police Sahiwal Region, History (1865 railway; HQ moved)", "https://rposwl.punjabpolice.gov.pk/node/843"),
 ("Wikipedia, Sahiwal (2023: 538,344; Montgomery; renamed)", "https://en.wikipedia.org/wiki/Sahiwal"),
 ("Wikipedia, Sahiwal District", "https://en.wikipedia.org/wiki/Sahiwal_District"),
 ("Wikipedia, Sahiwal Division", "https://en.wikipedia.org/wiki/Sahiwal_Division"),
 ("Wikipedia, Montgomery District", "https://en.wikipedia.org/wiki/Montgomery_District"),
 ("Dawn, Sir Robert Montgomery", "https://www.dawn.com/news/1296432"),
 ("FIBIS, Sahiwal", "https://wiki.fibis.org/w/Sahiwal"),
 ("Wikipedia, Harappa", "https://en.wikipedia.org/wiki/Harappa"),
 ("Wikipedia, Sahiwal cattle (27 countries)", "https://en.wikipedia.org/wiki/Sahiwal_cattle"),
 ("Wikipedia, Sahiwal Coal Power Project (2 × 660 MW; 2017)", "https://en.wikipedia.org/wiki/Sahiwal_Coal_Power_Project"),
 ("Pak Geography, Sahiwal: city, district and division", "https://pakgeography.com/sahiwal-a-city-district-and-division-its-history-and-facts"),
]

build({"title": "Sahiwal ki Sair: Montgomery se Harappa tak | ساہیوال کی سیر: منٹگمری سے ہڑپہ تک",
       "title_ur": "ساہیوال کی سیر: منٹگمری سے ہڑپہ تک", "thumb_ur": "ساہیوال: دو ناموں کا شہر", "place": "Sahiwal, Pakistan"},
      ['30.67,73.11', 'ساہیوال', 'PAK', 'لاہور@31.55,74.34', 'ملتان@30.20,71.47', 'ہڑپہ@30.63,72.86'],
      chapters, sources, 'sahiwal.json')
