from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دریا میں ڈوبتا شہر", "mystery", [
  ("اگست انیس سو نو۔ دریائے سندھ میں سیلاب آیا ہوا ہے۔", "अगस्त उन्नीस सौ नौ। दरियाए सिंध में सैलाब आया हुआ है।", "huge muddy river in flood under dark clouds, wide shot, dramatic", 0, {**S, "stamp": "1909"}),
  ("کنارے پر ایک پرانا شہر ہے، اور دریا ہر دن اس کا پچاس سے سو فٹ حصہ نگل رہا ہے۔", "किनारे पर एक पुराना शहर है, और दरिया हर दिन उसका पचास से सौ फ़ुट हिस्सा निगल रहा है।", "riverbank collapsing with old brick houses falling into water, painting style", 0, {"hit": True}),
  ("چار سو سال پرانا شہر دیکھتے ہی دیکھتے پانی میں چلا گیا۔ اور لوگوں کو ایک نیا شہر بسانا پڑا۔", "चार सौ साल पुराना शहर देखते ही देखते पानी में चला गया। और लोगों को एक नया शहर बसाना पड़ा।", "people seen from far carrying belongings away from a flooded town, sepia look", 1, {}),
  ("آج ہم چلیں گے ڈیرہ غازی خان کی سیر پر۔", "आज हम चलेंगे डेरा ग़ाज़ी ख़ान की सैर पर।", "aerial view of a city on a plain with mountains far to the west, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ڈیرہ غازی خان پنجاب کے جنوب مغرب میں، دریائے سندھ کے مغربی کنارے پر ہے۔", "डेरा ग़ाज़ी ख़ान पंजाब के जुनूब मग़रिब में, दरियाए सिंध के मग़रिबी किनारे पर है।", "MAP", 0, {}),
  ("اس کے مشرق میں دریا ہے، اور مغرب میں اونچے بھورے پہاڑوں کا ایک لمبا سلسلہ۔", "इसके मशरिक़ में दरिया है, और मग़रिब में ऊँचे भूरे पहाड़ों का एक लंबा सिलसिला।", "MAP", 0, {"label": "پہاڑ"}),
  ("یہ تین صوبوں کے سنگم کے پاس ہے، پنجاب، بلوچستان اور خیبر پختونخوا۔", "यह तीन सूबों के संगम के पास है, पंजाब, बलूचिस्तान और ख़ैबर पख़्तूनख़्वा।", "MAP", 0, {}),
  ("یہ ڈیرہ غازی خان ڈویژن کا صدر مقام ہے، جس میں راجن پور، لیہ اور مظفر گڑھ کے اضلاع بھی آتے ہیں۔", "यह डेरा ग़ाज़ी ख़ान डिवीज़न का सदर मक़ाम है, जिसमें राजनपुर, लैया और मुज़फ़्फ़रगढ़ के ज़िले भी आते हैं।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً چار لاکھ چورانوے ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन चार लाख चौरानवे हज़ार थी।", "busy city chowk with rickshaws and shops, people seen from far, afternoon", 1, {"stamp": "494,464"}),
  ("دو ہزار سترہ میں یہ تقریباً تین لاکھ ننانوے ہزار تھی، یعنی شہر تیزی سے بڑھ رہا ہے۔", "दो हज़ार सत्रह में यह तक़रीबन तीन लाख निन्यानवे हज़ार थी, यानी शहर तेज़ी से बढ़ रहा है।", "new housing at the edge of a city with fields beyond, aerial", 0, {"stamp": "399,064 → 494,464"}),
  ("یہاں سرائیکی اور بلوچی زبانیں بولی جاتی ہیں، اور بلوچ قبیلے بڑی تعداد میں آباد ہیں۔", "यहाँ सराइकी और बलूची ज़बानें बोली जाती हैं, और बलूच क़बीले बड़ी तादाद में आबाद हैं।", "men seen from far in turbans and shawls at a village gathering, evening", 1, {}),
  ("یہاں کے بلوچ قبیلوں میں لغاری، کھوسہ اور مزاری جیسے نام مشہور ہیں، جن کے سردار پاکستان کی سیاست میں بھی رہے۔", "यहाँ के बलूच क़बीलों में लग़ारी, खोसा और मज़ारी जैसे नाम मशहूर हैं, जिनके सरदार पाकिस्तान की सियासत में भी रहे।", "old haveli with a large courtyard and charpais, afternoon light", 0, {}),
 ]),
 ("غازی خان کا ڈیرہ", "epic", [
  ("پندرہویں صدی میں یہاں ایک بلوچ سردار، حاجی خان میرانی، رہتے تھے۔", "पंद्रहवीं सदी में यहाँ एक बलूच सरदार, हाजी ख़ान मीरानी, रहते थे।", "tribal chieftain seen from far behind on a horse in a desert plain, painting style", 1, {}),
  ("انہوں نے دریا کے کنارے ایک بستی بسائی، اور اس کا نام اپنے بیٹے غازی خان کے نام پر رکھا۔", "उन्होंने दरिया के किनारे एक बस्ती बसाई, और इसका नाम अपने बेटे ग़ाज़ी ख़ान के नाम पर रखा।", "small mud brick settlement on a riverbank with tents, painting style, warm light", 1, {"label": "ڈیرہ غازی خان", "hit": True}),
  ("اس دور میں اس علاقے میں کئی بلوچ قبیلے آ کر بسے تھے، اور دریا کے کنارے ڈیرے ڈال رہے تھے۔", "उस दौर में इस इलाक़े में कई बलूच क़बीले आ कर बसे थे, और दरिया के किनारे डेरे डाल रहे थे।", "families seen from far with camels arriving at a river plain, painting style", 1, {}),
  ("ڈیرہ کا مطلب ہے پڑاؤ یا ٹھکانہ۔ یعنی غازی خان کا ٹھکانہ۔", "डेरा का मतलब है पड़ाव या ठिकाना। यानी ग़ाज़ी ख़ान का ठिकाना।", "camp with tents and horses by a river at dusk, painting style", 0, {}),
  ("غازی خان کی قبر پر لکھی تاریخ کے مطابق ان کا انتقال چودہ سو چورانوے میں ہوا۔", "ग़ाज़ी ख़ान की क़ब्र पर लिखी तारीख़ के मुताबिक़ उनका इंतक़ाल चौदह सौ चौरानवे में हुआ।", "old weathered tomb in a quiet village, soft light", 0, {"stamp": "1494"}),
  ("ان کا مقبرہ چوٹی نام کے ایک گاؤں میں بتایا جاتا ہے۔", "उनका मक़बरा चोटी नाम के एक गाँव में बताया जाता है।", "MAP", 0, {}),
  ("ان کے بعد بھی میرانی خاندان کئی نسلوں تک یہاں کا حکمران رہا، پھر یہ علاقہ کئی حکمرانوں کے ہاتھوں سے گزرا۔", "उनके बाद भी मीरानी ख़ानदान कई नस्लों तक यहाँ का हुक्मरान रहा, फिर यह इलाक़ा कई हुक्मरानों के हाथों से गुज़रा।", "old mud fort walls with a gateway at sunset, painting style", 0, {}),
 ]),
 ("سیلاب اور نیا شہر", "sad", [
  ("پرانا ڈیرہ غازی خان دریائے سندھ کے بالکل کنارے پر تھا۔", "पुराना डेरा ग़ाज़ी ख़ान दरियाए सिंध के बिल्कुल किनारे पर था।", "old town on a riverbank with boats, painting style, peaceful", 0, {}),
  ("دریا اپنا راستہ بدلتا رہتا تھا، اور کنارے کو کاٹتا رہتا تھا۔", "दरिया अपना रास्ता बदलता रहता था, और किनारे को काटता रहता था।", "riverbank eroding with soil falling into fast water, close up", 0, {}),
  ("انیس سو نو کے سیلاب میں دریا نے پورا شہر بہا دیا۔", "उन्नीस सौ नौ के सैलाब में दरिया ने पूरा शहर बहा दिया।", "flooded ruined houses with only rooftops visible, grey sky, sad", 0, {"stamp": "1909", "hit": True}),
  ("اس وقت کے اخباروں میں لکھا گیا کہ شہر ہر روز تھوڑا تھوڑا دریا میں گر رہا ہے، اور لوگ اپنا سامان لے کر بھاگ رہے ہیں۔", "उस वक़्त के अख़बारों में लिखा गया कि शहर हर रोज़ थोड़ा थोड़ा दरिया में गिर रहा है, और लोग अपना सामान ले कर भाग रहे हैं।", "old newspaper page with headlines, sepia, close up", 0, {}),
  ("آج سائنسدان سیٹلائٹ تصویروں اور پرانے نقشوں سے یہ پتا لگاتے ہیں کہ دریا نے اپنا راستہ کیسے بدلا۔", "आज साइंसदान सैटेलाइट तस्वीरों और पुराने नक़्शों से यह पता लगाते हैं कि दरिया ने अपना रास्ता कैसे बदला।", "satellite image of a braided river with sand bars, top view", 0, {}),
  ("اس کے بعد دریا سے کچھ دور، نئی جگہ پر ایک نیا شہر بسایا گیا، جو انیس سو دس گیارہ کے آس پاس بنا۔", "इसके बाद दरिया से कुछ दूर, नई जगह पर एक नया शहर बसाया गया, जो उन्नीस सौ दस ग्यारह के आस पास बना।", "planned town with straight streets being built, sepia photograph look", 1, {"stamp": "1910–11"}),
  ("اسی لیے آج کے ڈیرہ غازی خان کی سڑکیں سیدھی اور منظم ہیں، جیسے کسی نقشے پر بنائی گئی ہوں۔", "इसी लिए आज के डेरा ग़ाज़ी ख़ान की सड़कें सीधी और मुनज़्ज़म हैं, जैसे किसी नक़्शे पर बनाई गई हों।", "aerial grid of straight city streets with blocks, daylight", 0, {}),
  ("شہر کو بلاکوں میں تقسیم کیا گیا، اور آج بھی بہت سے لوگ اپنے پتے بلاک کے نام سے بتاتے ہیں۔", "शहर को ब्लॉकों में तक़सीम किया गया, और आज भी बहुत से लोग अपने पते ब्लॉक के नाम से बताते हैं।", "street sign with a block number on a city corner, daylight", 0, {"label": "Block"}),
  ("مگر دریا کا خطرہ آج بھی ختم نہیں ہوا۔ آج بھی کٹاؤ سے آس پاس کے گاؤں کی زمینیں دریا میں چلی جاتی ہیں۔", "मगर दरिया का ख़तरा आज भी ख़त्म नहीं हुआ। आज भी कटाव से आस पास के गाँव की ज़मीनें दरिया में चली जाती हैं।", "farmer seen from behind looking at a collapsed field edge by a river", 1, {}),
 ]),
 ("فورٹ منرو", "upbeat", [
  ("گرمیوں میں ڈیرہ غازی خان بہت گرم ہوتا ہے۔ مگر کچھ ہی گھنٹے دور، پہاڑوں پر ٹھنڈک ہے۔", "गर्मियों में डेरा ग़ाज़ी ख़ान बहुत गर्म होता है। मगर कुछ ही घंटे दूर, पहाड़ों पर ठंडक है।", "winding mountain road climbing brown mountains with hairpin bends, aerial", 0, {}),
  ("یہ ہے فورٹ منرو، انہی پہاڑوں میں ایک ٹھنڈا پہاڑی مقام۔", "यह है फ़ोर्ट मुनरो, इन्हीं पहाड़ों में एक ठंडा पहाड़ी मक़ाम।", "small hill town with green trees on a mountain top, misty morning", 0, {"label": "فورٹ منرو", "hit": True}),
  ("ڈیرہ غازی خان سے یہاں جانے والی سڑک تیز موڑوں سے بھری ہے، اور اوپر سے نیچے کا منظر سانس روک دیتا ہے۔", "डेरा ग़ाज़ी ख़ान से यहाँ जाने वाली सड़क तेज़ मोड़ों से भरी है, और ऊपर से नीचे का मंज़र साँस रोक देता है।", "view from a mountain top down to many hairpin road loops, sunset", 0, {}),
  ("انگریزوں نے انیسویں صدی کے آخر میں اسے گرمیوں کے ٹھکانے کے طور پر بسایا۔", "अंग्रेज़ों ने उन्नीसवीं सदी के आख़िर में इसे गर्मियों के ठिकाने के तौर पर बसाया।", "old colonial rest house with a sloping roof among pine trees", 0, {}),
  ("اس کا نام ملتان ڈویژن کے کمشنر کرنل منرو کے نام پر رکھا گیا۔", "इसका नाम मुल्तान डिवीज़न के कमिश्नर कर्नल मुनरो के नाम पर रखा गया।", "old map with a hill station marked, parchment, close up", 0, {}),
  ("یہ تقریباً اٹھارہ سو سے انیس سو ستر میٹر کی اونچائی پر ہے۔", "यह तक़रीबन अठारह सौ से उन्नीस सौ सत्तर मीटर की ऊँचाई पर है।", "MAP", 0, {"stamp": "~1,800–1,970 m"}),
  ("سردیوں میں یہاں کبھی کبھار برف بھی پڑتی ہے، اور لوگ پنجاب کے میدانوں سے برف دیکھنے آتے ہیں۔", "सर्दियों में यहाँ कभी कभार बर्फ़ भी पड़ती है, और लोग पंजाब के मैदानों से बर्फ़ देखने आते हैं।", "light snow on a mountain road with families seen from far, winter", 1, {}),
  ("گرمیوں میں یہاں ٹھنڈی ہوا چلتی ہے، اور خاندان پکنک منانے آتے ہیں۔", "गर्मियों में यहाँ ठंडी हवा चलती है, और ख़ानदान पिकनिक मनाने आते हैं।", "families seen from far having tea at a mountain viewpoint, cool breeze", 1, {}),
 ]),
 ("سخی سرور", "warm", [
  ("ڈیرہ غازی خان سے تقریباً پینتیس کلومیٹر دور، پہاڑوں کے دامن میں ایک قصبہ ہے، سخی سرور۔", "डेरा ग़ाज़ी ख़ान से तक़रीबन पैंतीस किलोमीटर दूर, पहाड़ों के दामन में एक क़स्बा है, सख़ी सरवर।", "MAP", 0, {"label": "سخی سرور", "stamp": "35 km"}),
  ("یہاں ایک صوفی بزرگ کا مزار ہے، جسے کچھ ذرائع تیرہویں صدی کا بتاتے ہیں۔", "यहाँ एक सूफ़ी बुज़ुर्ग का मज़ार है, जिसे कुछ ज़राए तेरहवीं सदी का बताते हैं।", "shrine with a dome at the foot of barren brown mountains, golden light", 0, {}),
  ("ہر سال مارچ میں یہاں ایک بڑا میلہ لگتا ہے، اور دور دور سے لوگ آتے ہیں۔", "हर साल मार्च में यहाँ एक बड़ा मेला लगता है, और दूर दूर से लोग आते हैं।", "crowd seen from far at a festival with colorful flags and stalls", 1, {"hit": True}),
  ("میلے میں ڈھول بجتے ہیں، جانوروں کی منڈی لگتی ہے، اور رنگ برنگے جھنڈے لہراتے ہیں۔", "मेले में ढोल बजते हैं, जानवरों की मंडी लगती है, और रंग बिरंगे झंडे लहराते हैं।", "decorated camels at a village fair with drums, people seen from far", 1, {}),
  ("پرانے زمانے میں اس میلے میں مختلف مذاہب کے لوگ ایک ساتھ آتے تھے، خاص کر گندم کی کٹائی کے موسم میں۔", "पुराने ज़माने में इस मेले में मुख़्तलिफ़ मज़ाहिब के लोग एक साथ आते थे, ख़ास कर गेहूँ की कटाई के मौसम में।", "golden wheat field at harvest with people seen from far, warm light", 1, {}),
 ]),
 ("خدا حافظ ڈیرہ غازی خان", "emotional", [
  ("ایک شہر جسے دریا نے بہا دیا، مگر لوگوں نے دوبارہ بسا لیا۔", "एक शहर जिसे दरिया ने बहा दिया, मगर लोगों ने दोबारा बसा लिया।", "river at sunset with a city skyline far away", 0, {}),
  ("جہاں ایک بلوچ سردار کے بیٹے کا نام آج بھی ہر سائن بورڈ پر لکھا ہے۔", "जहाँ एक बलूच सरदार के बेटे का नाम आज भी हर साइन बोर्ड पर लिखा है।", "road sign with the city name at dusk, close up", 0, {}),
  ("جس کے ایک طرف دریا ہے، دوسری طرف پہاڑ، اور بیچ میں محنتی لوگ۔", "जिसके एक तरफ़ दरिया है, दूसरी तरफ़ पहाड़, और बीच में मेहनती लोग।", "mountains glowing at dusk with farmland in front", 0, {}),
  ("یہ تھا ڈیرہ غازی خان۔", "यह था डेरा ग़ाज़ी ख़ान।", "mountain road lights at night, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road toward mountains at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Dera Ghazi Khan (2023: 494,464; 2017: 399,064)", "https://en.wikipedia.org/wiki/Dera_Ghazi_Khan"),
 ("Wikipedia, Dera Ghazi Khan District", "https://en.wikipedia.org/wiki/Dera_Ghazi_Khan_District"),
 ("District Government D.G. Khan, Our history (Haji Khan; Ghazi Khan d. 1494)", "https://dgkhan.punjab.gov.pk/history"),
 ("Geosciences (MDPI), Remote sensing and the 1909 Indus flood and the city of Dera Ghazi Khan", "https://www.mdpi.com/2076-3263/9/1/21"),
 ("Harappa.com, 1909 Indus flood and the city of Dera Ghazi Khan", "https://www.harappa.com/content/remote-sensing-and-historical-morphodynamics-alluvial-plains-1909-indus-flood-and-city-dera"),
 ("Papers Past, New Zealand Herald, 20 Aug 1909 (town slipping into the Indus)", "https://paperspast.natlib.govt.nz/newspapers/NZH19090820.2.47"),
 ("Dawn, Indus continues to devour land in three districts", "https://www.dawn.com/news/1840681"),
 ("Wikipedia, Fort Munro", "https://en.wikipedia.org/wiki/Fort_Munro"),
 ("Wikipedia, Sakhi Sarwar", "https://en.wikipedia.org/wiki/Sakhi_Sarwar"),
 ("Urban Unit, Archaeology & heritage regional development report, D.G. Khan", "https://urbanunit.gov.pk/Download/publications/Files/22/2024/Archaeology%20%26%20Heritage%20Regional%20Development%20Report%20DG%20Khan%20Revised.pdf"),
]

build({"title": "Dera Ghazi Khan ki Sair: Darya aur Pahar ke Beech | ڈیرہ غازی خان کی سیر: دریا اور پہاڑ کے بیچ",
       "title_ur": "ڈیرہ غازی خان کی سیر: دریا اور پہاڑ کے بیچ", "thumb_ur": "ڈیرہ غازی خان: دریا میں ڈوبا شہر", "place": "Dera Ghazi Khan, Pakistan"},
      ['30.05,70.63', 'ڈیرہ غازی خان', 'PAK', 'ملتان@30.20,71.47', 'فورٹ منرو@29.95,69.98', 'سخی سرور@29.99,70.30'],
      chapters, sources, 'dgkhan.json')
