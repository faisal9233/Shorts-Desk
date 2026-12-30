from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("تریپن ڈگری", "mystery", [
  ("اٹھائیس مئی دو ہزار سترہ۔ بلوچستان کی ایک وادی میں سورج آگ برسا رہا ہے۔", "अट्ठाईस मई दो हज़ार सत्रह। बलूचिस्तान की एक वादी में सूरज आग बरसा रहा है।", "dry desert valley with date palms under a blazing sun, heat haze", 0, {**S, "stamp": "28.05.2017"}),
  ("تھرمامیٹر تریپن اعشاریہ سات ڈگری سینٹی گریڈ تک پہنچ جاتا ہے۔", "थर्मामीटर तिरपन दशमलव सात डिग्री सेंटीग्रेड तक पहुँच जाता है।", "thermometer at extreme heat in bright sunlight, close up", 0, {"stamp": "53.7°C", "hit": True}),
  ("یہ پاکستان کی تاریخ کا سب سے زیادہ درجہ حرارت تھا۔ اور اسی وادی میں ایک شہزادے اور اس کی محبوبہ کی کہانی بھی پلی ہے۔", "यह पाकिस्तान की तारीख़ का सबसे ज़्यादा दर्जा ए हरारत था। और इसी वादी में एक शहज़ादे और उसकी महबूबा की कहानी भी पली है।", "ruined mud fort on a mound at sunset, desert valley, painting style", 0, {}),
  ("آج ہم چلیں گے تربت کی سیر پر۔", "आज हम चलेंगे तुर्बत की सैर पर।", "aerial view of a desert town with date palm groves along a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("تربت بلوچستان کے جنوب مغرب میں، مکران کے علاقے میں ہے۔", "तुर्बत बलूचिस्तान के जुनूब मग़रिब में, मकरान के इलाक़े में है।", "MAP", 0, {}),
  ("یہاں سے ایران کی سرحد زیادہ دور نہیں، اور بحیرہ عرب کا ساحل بھی جنوب میں ہے۔", "यहाँ से ईरान की सरहद ज़्यादा दूर नहीं, और बहीरा ए अरब का साहिल भी जुनूब में है।", "MAP", 0, {}),
  ("یہ دریائے کیچ کے بائیں کنارے پر بسا ہے، اور ضلع کیچ کا صدر مقام ہے۔", "यह दरियाए केच के बाएँ किनारे पर बसा है, और ज़िला केच का सदर मक़ाम है।", "MAP", 0, {"label": "دریائے کیچ"}),
  ("دو ہزار تئیس کی مردم شماری میں تربت کی آبادی تقریباً دو لاکھ اڑسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में तुर्बत की आबादी तक़रीबन दो लाख अड़सठ हज़ार थी।", "busy desert town bazaar with shops and people seen from far, afternoon", 1, {"stamp": "268,625"}),
  ("یہ کوئٹہ کے بعد بلوچستان کا دوسرا سب سے بڑا شہر ہے۔", "यह क्वेटा के बाद बलूचिस्तान का दूसरा सबसे बड़ा शहर है।", "MAP", 0, {"stamp": "#2 بلوچستان", "hit": True}),
  ("دو ہزار سترہ میں پورے ضلع کیچ کی آبادی تقریباً نو لاکھ نو ہزار تھی۔", "दो हज़ार सत्रह में पूरे ज़िले केच की आबादी तक़रीबन नौ लाख नौ हज़ार थी।", "village houses among date palms in a valley, aerial, morning", 0, {"stamp": "909,116"}),
  ("یہاں بلوچی زبان بولی جاتی ہے، اور بلوچ ثقافت کے رنگ ہر طرف نظر آتے ہیں۔", "यहाँ बलूची ज़बान बोली जाती है, और बलूच सक़ाफ़त के रंग हर तरफ़ नज़र आते हैं।", "colorful balochi embroidery with mirror work on fabric, close up", 0, {}),
  ("انگریز دور میں یہ مکران کی ریاست کا تاریخی دارالحکومت تھا۔", "अंग्रेज़ दौर में यह मकरान की रियासत का तारीख़ी दारुल हुकूमत था।", "old mud palace walls with wooden doors, afternoon light", 0, {}),
  ("کہا جاتا ہے کہ تربت کا مطلب ہے قبروں کی جگہ۔", "कहा जाता है कि तुर्बत का मतलब है क़ब्रों की जगह।", "old stone graves on a desert hillside at sunset, quiet", 0, {"label": "تربت"}),
 ]),
 ("زمین کا سب سے گرم دن", "sad", [
  ("مئی دو ہزار سترہ میں تربت نے تاریخ بنا دی۔", "मई दो हज़ार सत्रह में तुर्बत ने तारीख़ बना दी।", "sun over a desert town with shimmering air, wide shot", 0, {}),
  ("عالمی موسمیاتی ادارے نے تصدیق کی کہ یہاں تریپن اعشاریہ سات ڈگری درجہ حرارت ریکارڈ ہوا۔", "आलमी मौसमियाती इदारे ने तसदीक़ की कि यहाँ तिरपन दशमलव सात डिग्री दर्जा ए हरारत रिकॉर्ड हुआ।", "MAP", 0, {"stamp": "53.7 ± 0.4°C"}),
  ("یہ پاکستان کا اب تک کا سب سے زیادہ درجہ حرارت ہے، اور دنیا میں ریکارڈ ہونے والے سب سے زیادہ درجہ حرارتوں میں سے ایک۔", "यह पाकिस्तान का अब तक का सबसे ज़्यादा दर्जा ए हरारत है, और दुनिया में रिकॉर्ड होने वाले सबसे ज़्यादा दर्जा ए हरारतों में से एक।", "weather station in a desert under harsh sun, close up of instruments", 0, {"hit": True}),
  ("شروع میں چون ڈگری بتایا گیا تھا، مگر جانچ کے بعد اسے تھوڑا کم کیا گیا۔", "शुरू में चौवन डिग्री बताया गया था, मगर जाँच के बाद इसे थोड़ा कम किया गया।", "scientist's hand checking data charts on a desk, soft light", 1, {}),
  ("ایسی گرمی میں لوگ دن کو گھروں میں رہتے ہیں، اور کام صبح سویرے یا رات کو ہوتا ہے۔", "ऐसी गर्मी में लोग दिन को घरों में रहते हैं, और काम सुबह सवेरे या रात को होता है।", "desert town street at night with people seen from far at shops, lights", 1, {}),
  ("گھروں کی دیواریں موٹی بنائی جاتی ہیں، تاکہ اندر کچھ ٹھنڈک رہے۔", "घरों की दीवारें मोटी बनाई जाती हैं, ताकि अंदर कुछ ठंडक रहे।", "thick mud walls of a traditional house with small windows, afternoon", 0, {}),
 ]),
 ("میری قلات", "mystery", [
  ("تربت سے تقریباً چھ کلومیٹر شمال مغرب میں، دریا کے دوسرے کنارے پر ایک بڑا ٹیلہ ہے۔ میری قلات۔", "तुर्बत से तक़रीबन छह किलोमीटर उत्तर पच्छिम में, दरिया के दूसरे किनारे पर एक बड़ा टीला है। मीरी क़लात।", "large earthen mound with ruined fort walls on top, aerial, morning", 0, {"label": "میری قلات", "stamp": "6 km"}),
  ("یہ ٹیلہ تقریباً تین سو میٹر لمبا اور ایک سو پچیس میٹر چوڑا ہے۔", "यह टीला तक़रीबन तीन सौ मीटर लंबा और एक सौ पच्चीस मीटर चौड़ा है।", "MAP", 0, {"stamp": "300 × 125 m"}),
  ("انیس سو ستائیس میں مشہور ماہر آثار اوریل سٹائن نے اسے دریافت کیا۔", "उन्नीस सौ सत्ताईस में मशहूर माहिर ए आसार ऑरेल स्टाइन ने इसे दरयाफ़्त किया।", "explorer seen from far with camels at an ancient mound, sepia look", 1, {"stamp": "1927"}),
  ("پھر انیس سو نوے سے ستانوے تک ایک فرانسیسی ٹیم نے یہاں کھدائی کی۔", "फिर उन्नीस सौ नब्बे से सत्तानवे तक एक फ़्रांसीसी टीम ने यहाँ खुदाई की।", "archaeologists seen from far digging trenches on a mound, sunny", 1, {"stamp": "1990–97"}),
  ("انہیں پتا چلا کہ یہاں پانچ ہزار سال سے بھی پہلے لوگ رہتے تھے۔", "उन्हें पता चला कि यहाँ पाँच हज़ार साल से भी पहले लोग रहते थे।", "ancient painted pottery shards in a tray, close up", 0, {"hit": True}),
  ("یہاں سے رنگین نقش والے مٹی کے برتن، اوزار اور گھروں کی بنیادیں ملیں۔", "यहाँ से रंगीन नक़्श वाले मिट्टी के बर्तन, औज़ार और घरों की बुनियादें मिलीं।", "excavated foundations of ancient mud brick houses, aerial", 0, {}),
  ("روایتوں میں کہا جاتا ہے کہ اس قلعے پر صدیوں میں کئی حکمران آئے اور گئے، مگر اس کا پکا ثبوت کم ہے۔", "रिवायतों में कहा जाता है कि इस क़िले पर सदियों में कई हुक्मरान आए और गए, मगर इसका पक्का सुबूत कम है।", "mud fort towers at dusk with dust blowing, painting style", 0, {}),
  ("ٹیلے کے اوپر جو قلعہ ہے، وہ بہت بعد کا ہے۔ ایک ذریعہ اسے سولہویں صدی کا بتاتا ہے۔", "टीले के ऊपर जो क़िला है, वह बहुत बाद का है। एक ज़रिया इसे सोलहवीं सदी का बताता है।", "crumbling mud fort walls with towers against a blue sky", 0, {}),
  ("مگر آج یہ قلعہ اور اس کے آثار ٹوٹ پھوٹ کا شکار ہیں، اور کھدائی بھی ادھوری ہے۔", "मगर आज यह क़िला और इसके आसार टूट फूट का शिकार हैं, और खुदाई भी अधूरी है।", "eroded mud walls with cracks, grey light, sad", 0, {}),
 ]),
 ("سسی پنوں", "emotional", [
  ("مقامی روایت میری قلات کو ایک مشہور محبت کی کہانی سے جوڑتی ہے۔ سسی پنوں۔", "मक़ामी रिवायत मीरी क़लात को एक मशहूर मोहब्बत की कहानी से जोड़ती है। सस्सी पुन्नूँ।", "silhouette of a fort on a hill at dusk, romantic mood", 0, {"label": "سسی پنوں"}),
  ("پنوں، کیچ کا ایک شہزادہ تھا، اور سسی دور سندھ کے بھمبور کی ایک لڑکی۔", "पुन्नूँ, केच का एक शहज़ादा था, और सस्सी दूर सिंध के भंभोर की एक लड़की।", "young man seen from far on a camel in a desert caravan, painting style", 1, {}),
  ("کہا جاتا ہے کہ پنوں ہوت قبیلے کا شہزادہ تھا، اور یہ کہانی بارہویں صدی کے آس پاس کی ہے۔", "कहा जाता है कि पुन्नूँ होत क़बीले का शहज़ादा था, और यह कहानी बारहवीं सदी के आस पास की है।", "old painting of a prince's court in a desert fort, no face detail", 0, {}),
  ("دونوں کو محبت ہو گئی، مگر پنوں کے بھائی اسے زبردستی واپس کیچ لے آئے۔", "दोनों को मोहब्बत हो गई, मगर पुन्नूँ के भाई उसे ज़बरदस्ती वापस केच ले आए।", "camels leaving at night under the moon, painting style, sad", 0, {}),
  ("کہانی کے مطابق سسی ننگے پاؤں ریگستان میں اس کے پیچھے نکل پڑی۔", "कहानी के मुताबिक़ सस्सी नंगे पाँव रेगिस्तान में उसके पीछे निकल पड़ी।", "footprints in hot desert sand leading into the distance, sunset", 0, {"hit": True}),
  ("یہ ایک لوک کہانی ہے، اور اسے سندھ کے شاعر شاہ عبداللطیف بھٹائی نے بھی اپنی شاعری میں گایا۔", "यह एक लोक कहानी है, और इसे सिंध के शायर शाह अब्दुल लतीफ़ भिटाई ने भी अपनी शायरी में गाया।", "folk singer seen from behind with a stringed instrument at night by a fire", 1, {}),
  ("آج بھی سندھ، پنجاب اور بلوچستان میں اس کہانی کے گیت گائے جاتے ہیں۔", "आज भी सिंध, पंजाब और बलूचिस्तान में इस कहानी के गीत गाए जाते हैं।", "musicians seen from far performing at a village gathering at night", 1, {}),
 ]),
 ("میرانی ڈیم اور کھجوریں", "warm", [
  ("تربت کے پاس دریائے کیچ پر میرانی ڈیم ہے، جو جولائی دو ہزار چھ میں مکمل ہوا۔", "तुर्बत के पास दरियाए केच पर मीरानी डैम है, जो जुलाई दो हज़ार छह में मुकम्मल हुआ।", "dam with a reservoir among barren hills, aerial, afternoon", 0, {"label": "میرانی ڈیم", "stamp": "2006"}),
  ("اس میں کیچ اور نہنگ دریاؤں کا پانی جمع ہوتا ہے، اور یہ تربت اور گوادر کو پینے کا پانی دیتا ہے۔", "इसमें केच और निहंग दरियाओं का पानी जमा होता है, और यह तुर्बत और ग्वादर को पीने का पानी देता है।", "water flowing through a canal toward a desert town, morning", 0, {}),
  ("ڈیم کا دوسرا بڑا مقصد آس پاس کے کھیتوں کو پانی دینا بھی ہے۔", "डैम का दूसरा बड़ा मक़सद आस पास के खेतों को पानी देना भी है।", "small irrigation channel running through date palm farms, morning", 0, {}),
  ("جون دو ہزار سات کے سمندری طوفان میں ڈیم کے پیچھے پانی رکنے سے اوپر کے علاقوں میں بڑی تباہی ہوئی۔", "जून दो हज़ार सात के समुंदरी तूफ़ान में डैम के पीछे पानी रुकने से ऊपर के इलाक़ों में बड़ी तबाही हुई।", "flooded village with palm trees under water, grey sky", 0, {"stamp": "2007"}),
  ("کیچ کی وادی کھجوروں کے لیے مشہور ہے، اور یہاں کھجور کے گھنے باغ ہیں۔", "केच की वादी खजूरों के लिए मशहूर है, और यहाँ खजूर के घने बाग़ हैं।", "dense date palm grove with clusters of dates, golden light", 0, {"hit": True}),
  ("گرمیوں میں جب کھجوریں پکتی ہیں، تو پورا علاقہ ان کی کٹائی اور سکھانے میں لگ جاتا ہے۔", "गर्मियों में जब खजूरें पकती हैं, तो पूरा इलाक़ा इनकी कटाई और सुखाने में लग जाता है।", "dates drying on mats in the sun, close up", 0, {}),
  ("یہاں سے کھجوریں ملک کے دوسرے حصوں میں بھی جاتی ہیں، اور یہ بہت سے گھرانوں کی روزی کا ذریعہ ہیں۔", "यहाँ से खजूरें मुल्क के दूसरे हिस्सों में भी जाती हैं, और यह बहुत से घरानों की रोज़ी का ज़रिया हैं।", "sacks of dates loaded on a truck, workers seen from behind", 1, {}),
 ]),
 ("خدا حافظ تربت", "emotional", [
  ("ایک شہر جس نے زمین کی سب سے سخت گرمی جھیلی، جہاں پانچ ہزار سال پرانا ٹیلہ ہے، اور جہاں پنوں کی یاد بسی ہے۔", "एक शहर जिसने ज़मीन की सबसे सख़्त गर्मी झेली, जहाँ पाँच हज़ार साल पुराना टीला है, और जहाँ पुन्नूँ की याद बसी है।", "date palms silhouetted at sunset in a desert valley", 0, {}),
  ("یہ تھا تربت۔", "यह था तुर्बत।", "desert town lights at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Turbat (2023: 268,625; Makran capital)", "https://en.wikipedia.org/wiki/Turbat"),
 ("Wikipedia, Kech District (2017: 909,116)", "https://en.wikipedia.org/wiki/Kech_District"),
 ("Balochistan High Court, Turbat district history", "https://bhc.gov.pk/district-judiciary/turbat/introduction/history"),
 ("WMO, WMO verifies 3rd and 4th hottest temperature recorded on Earth (Turbat 53.7 °C)", "https://wmo.int/media/news/wmo-verifies-3rd-and-4th-hottest-temperature-recorded-earth"),
 ("Weather Underground, Historic heat wave sweeps Asia", "https://www.wunderground.com/cat6/historic-heat-wave-sweeps-asia-middle-east-and-europe"),
 ("Wikipedia, Miri Qalat (Stein 1927; French mission 1990–97)", "https://en.wikipedia.org/wiki/Miri_Qalat"),
 ("Harvard White-Levy, The site of Miri Qalat and the Kech-Makran", "https://whitelevy.fas.harvard.edu/site-miri-qalat-and-kech-makran-balochistan-pakistan-during-second-half-3rd-millennium-bc-0"),
 ("Dawn, Revisiting the past", "https://www.dawn.com/news/1636622"),
 ("Wikipedia, Sassui Punnhun", "https://en.wikipedia.org/wiki/Sassui_Punnhun"),
 ("Wikipedia, Mirani Dam (July 2006; Cyclone Yemyin 2007)", "https://en.wikipedia.org/wiki/Mirani_Dam"),
 ("SMEDA, District profile of Kech (2023)", "https://smeda.org/phocadownload/Balochistan/District_Profiles/District%20Profile%20of%20Kech%20Mar-2023.pdf"),
]

build({"title": "Turbat ki Sair: Zameen ka Sab se Garam Din | تربت کی سیر: زمین کا سب سے گرم دن",
       "title_ur": "تربت کی سیر: زمین کا سب سے گرم دن", "thumb_ur": "تربت: ۵۳٫۷ ڈگری", "place": "Turbat, Pakistan"},
      ['26.00,63.05', 'تربت', 'PAK', 'گوادر@25.12,62.32', 'کراچی@24.86,67.01', 'پنجگور@26.97,64.09'],
      chapters, sources, 'turbat.json')
