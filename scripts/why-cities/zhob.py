from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو نام", "mystery", [
  ("ایک پہاڑی وادی میں ایک دریا کے کنارے ایک چھوٹا سا شہر ہے۔", "एक पहाड़ी वादी में एक दरिया के किनारे एक छोटा सा शहर है।", "small town beside a river in a wide mountain valley, morning haze", 0, S),
  ("اس شہر کے تین نام رہے ہیں۔ ایک قبیلے کا، ایک انگریز افسر کا، اور ایک دریا کا۔", "इस शहर के तीन नाम रहे हैं। एक क़बीले का, एक अंग्रेज़ अफ़सर का, और एक दरिया का।", "old map with handwritten place names crossed out, close up", 0, {"hit": True}),
  ("اور اس کے پاس کے پہاڑوں پر وہ جنگل ہے جہاں چلغوزہ اگتا ہے۔", "और इसके पास के पहाड़ों पर वह जंगल है जहाँ चिलग़ोज़ा उगता है।", "pine forest on high mountain slopes, golden light", 0, {}),
  ("آج ہم چلیں گے ژوب کی سیر پر۔", "आज हम चलेंगे झोब की सैर पर।", "aerial view of a mountain town with a fort on a hill, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ژوب بلوچستان کے شمال مشرق میں ہے، خیبر پختونخوا کی سرحد کے قریب۔", "झोब बलूचिस्तान के उत्तर पूरब में है, ख़ैबर पख़्तूनख़्वा की सरहद के क़रीब।", "MAP", 0, {}),
  ("کوئٹہ سے ڈیرہ اسماعیل خان جانے والی سڑک اسی شہر سے گزرتی ہے، اس لیے یہ دو صوبوں کو جوڑنے والا پڑاؤ ہے۔", "क्वेटा से डेरा इस्माइल ख़ान जाने वाली सड़क इसी शहर से गुज़रती है, इस लिए यह दो सूबों को जोड़ने वाला पड़ाव है।", "MAP", 0, {}),
  ("شہر چاروں طرف سے خشک، بھورے پہاڑوں میں گھرا ہے۔", "शहर चारों तरफ़ से ख़ुश्क, भूरे पहाड़ों में घिरा है।", "brown barren mountains surrounding a valley town, wide shot", 0, {}),
  ("یہ دریائے ژوب کے کنارے بسا ہے، اور اسی دریا کا پانی آس پاس کے کھیتوں کو سیراب کرتا ہے۔", "यह दरियाए झोब के किनारे बसा है, और इसी दरिया का पानी आस पास के खेतों को सैराब करता है।", "small river flowing through green fields in a dry valley, afternoon", 0, {"label": "دریائے ژوب"}),
  ("گرمیوں میں دریا میں پانی کم ہو جاتا ہے، مگر برسات میں یہ اچانک بھر کر تیز بہنے لگتا ہے۔", "गर्मियों में दरिया में पानी कम हो जाता है, मगर बरसात में यह अचानक भर कर तेज़ बहने लगता है।", "muddy river in flood after rain in a rocky valley, grey sky", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں ژوب شہر کی آبادی تقریباً سینتالیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में झोब शहर की आबादी तक़रीबन सैंतालीस हज़ार थी।", "small town bazaar with shops and people seen from far, morning", 1, {"stamp": "46,976"}),
  ("دو ہزار سترہ میں پورے ضلع کی آبادی تقریباً تین لاکھ دس ہزار تھی۔", "दो हज़ार सत्रह में पूरे ज़िले की आबादी तक़रीबन तीन लाख दस हज़ार थी।", "villages scattered in a mountain valley, aerial", 0, {"stamp": "310,544"}),
  ("یہاں زیادہ تر پشتو بولی جاتی ہے، اور یہ ضلع ژوب کا صدر مقام ہے۔", "यहाँ ज़्यादा तर पश्तो बोली जाती है, और यह ज़िला झोब का सदर मक़ाम है।", "elders seen from far sitting on charpais in a village courtyard", 1, {}),
  ("سردیوں میں یہاں سخت ٹھنڈ پڑتی ہے، اور لوگ موٹی چادروں میں لپٹے نظر آتے ہیں۔", "सर्दियों में यहाँ सख़्त ठंड पड़ती है, और लोग मोटी चादरों में लिपटे नज़र आते हैं।", "men seen from far wrapped in wool shawls on a cold morning street", 1, {}),
 ]),
 ("اپوزئی سے فورٹ سنڈیمن", "epic", [
  ("پہلے اس جگہ کو اپوزئی کہا جاتا تھا۔", "पहले इस जगह को अपोज़ई कहा जाता था।", "old village of mud houses in a valley, painting style", 0, {"label": "اپوزئی"}),
  ("یہ نام یہاں رہنے والے ایک مقامی قبیلے سے جڑا بتایا جاتا ہے۔ اُس وقت یہ صرف چند گھروں کی ایک بستی تھی۔", "यह नाम यहाँ रहने वाले एक मक़ामी क़बीले से जुड़ा बताया जाता है। उस वक़्त यह सिर्फ़ चंद घरों की एक बस्ती थी।", "few mud houses and grazing goats in a valley, painting style", 0, {}),
  ("دسمبر اٹھارہ سو نواسی میں انگریزوں نے اس پر قبضہ کیا۔", "दिसंबर अठारह सौ नवासी में अंग्रेज़ों ने इस पर क़ब्ज़ा किया।", "british soldiers seen from far marching through a mountain pass, sepia", 1, {"stamp": "1889"}),
  ("انگریز اس علاقے کو افغانستان کی سرحد کے قریب ایک اہم فوجی جگہ سمجھتے تھے۔", "अंग्रेज़ इस इलाक़े को अफ़ग़ानिस्तान की सरहद के क़रीब एक अहम फ़ौजी जगह समझते थे।", "MAP", 0, {}),
  ("اور اس کا نام اپنے ایک افسر رابرٹ سنڈیمن کے نام پر فورٹ سنڈیمن رکھ دیا۔", "और इसका नाम अपने एक अफ़सर रॉबर्ट सैंडेमन के नाम पर फ़ोर्ट सैंडेमन रख दिया।", "old signboard reading fort sandeman, sepia photograph look", 0, {"label": "Fort Sandeman"}),
  ("سنڈیمن ایک انگریز منتظم تھا، جس نے قبائلی سرداروں سے معاہدے کر کے اس علاقے میں انگریزی اثر پھیلایا۔", "सैंडेमन एक अंग्रेज़ मुंतज़िम था, जिसने क़बाइली सरदारों से मुआहिदे कर के इस इलाक़े में अंग्रेज़ी असर फैलाया।", "tribal elders and a colonial officer seen from far at a meeting under a tree, painting style", 1, {}),
  ("اگلے سال، اٹھارہ سو نوے میں، یہاں ایک قلعہ بنایا گیا جسے آج سنڈیمن قلعہ کہا جاتا ہے۔", "अगले साल, अठारह सौ नब्बे में, यहाँ एक क़िला बनाया गया जिसे आज सैंडेमन क़िला कहा जाता है।", "colonial fort with white walls on a hill above a town, morning", 0, {"stamp": "1890", "hit": True}),
  ("قلعہ ایک اونچی جگہ پر ہے، جہاں سے پوری وادی پر نظر رکھی جا سکتی تھی۔", "क़िला एक ऊँची जगह पर है, जहाँ से पूरी वादी पर नज़र रखी जा सकती थी।", "view from fort walls over a wide valley, morning light", 0, {}),
  ("اسی سال ژوب کا ضلع بھی بنا۔", "उसी साल झोब का ज़िला भी बना।", "MAP", 0, {}),
  ("انیس سو ایک کی مردم شماری میں اس قصبے کی آبادی صرف تقریباً ساڑھے تین ہزار تھی۔", "उन्नीस सौ एक की मर्दुम शुमारी में इस क़स्बे की आबादी सिर्फ़ तक़रीबन साढ़े तीन हज़ार थी।", "old census register page with handwriting, sepia close up", 0, {"stamp": "3,552"}),
 ]),
 ("نیا نام", "warm", [
  ("پاکستان بننے کے بعد بھی کئی سال تک یہ شہر انگریز افسر کے نام سے جانا جاتا رہا۔", "पाकिस्तान बनने के बाद भी कई साल तक यह शहर अंग्रेज़ अफ़सर के नाम से जाना जाता रहा।", "old railway style station sign with english name, faded paint", 0, {}),
  ("پھر تیس جولائی انیس سو چھہتر کو اس وقت کے وزیر اعظم ذوالفقار علی بھٹو نے اس کا نام بدل دیا۔", "फिर तीस जुलाई उन्नीस सौ छिहत्तर को उस वक़्त के वज़ीर ए आज़म ज़ुल्फ़िक़ार अली भुट्टो ने इसका नाम बदल दिया।", "official document with a stamp being signed, close up of hand", 1, {"stamp": "30.07.1976", "hit": True}),
  ("نیا نام دریا کے نام پر رکھا گیا۔ ژوب۔", "नया नाम दरिया के नाम पर रखा गया। झोब।", "river flowing past a town at sunset, wide shot", 0, {"label": "ژوب"}),
  ("یوں شہر نے انگریز دور کی پہچان چھوڑ کر اپنی زمین کی پہچان اپنا لی۔", "यूँ शहर ने अंग्रेज़ दौर की पहचान छोड़ कर अपनी ज़मीन की पहचान अपना ली।", "new town signboard with local script by a road, sunny", 0, {}),
  ("آج پرانا قلعہ تاریخ کی نشانی ہے، اور ایک رپورٹ کے مطابق اسے بحال کرنے کا منصوبہ بھی بنا۔", "आज पुराना क़िला तारीख़ की निशानी है, और एक रिपोर्ट के मुताबिक़ इसे बहाल करने का मंसूबा भी बना।", "workers seen from far repairing old fort walls, sunny", 1, {}),
  ("ایک ذریعے کے مطابق قلعے کا کچھ حصہ میوزیم کے طور پر بھی استعمال ہوا ہے۔", "एक ज़रिये के मुताबिक़ क़िले का कुछ हिस्सा म्यूज़ियम के तौर पर भी इस्तेमाल हुआ है।", "old rifles and photographs displayed in a small museum room, soft light", 0, {}),
 ]),
 ("چلغوزے کا جنگل", "upbeat", [
  ("ژوب سے تقریباً پچاس کلومیٹر دور، شیرانی ضلع کے پہاڑوں میں شنغر کا جنگل ہے۔", "झोब से तक़रीबन पचास किलोमीटर दूर, शीरानी ज़िले के पहाड़ों में शिंग़र का जंगल है।", "dense pine forest on mountain ridges, aerial, morning mist", 0, {"label": "شنغر", "stamp": "~50 km"}),
  ("ایک رپورٹ کے مطابق یہ پاکستان میں چلغوزے کا سب سے بڑا جنگل ہے۔", "एक रिपोर्ट के मुताबिक़ यह पाकिस्तान में चिलग़ोज़े का सबसे बड़ा जंगल है।", "chilghoza pine cones on a tree branch, close up", 0, {"hit": True}),
  ("یہاں جنگل کے بیچ ایک فارسٹ لاج بھی ہے، جہاں ٹھہر کر لوگ ٹھنڈی ہوا اور خاموشی کا مزہ لیتے ہیں۔", "यहाँ जंगल के बीच एक फ़ॉरेस्ट लॉज भी है, जहाँ ठहर कर लोग ठंडी हवा और ख़ामोशी का मज़ा लेते हैं।", "small stone forest lodge among tall pines, misty morning", 0, {}),
  ("یہ درخت گاؤں کے لوگوں کی ملکیت ہیں، اور وہ چلغوزے بیچ کر روزی کماتے ہیں۔", "यह दरख़्त गाँव के लोगों की मिल्कियत हैं, और वह चिलग़ोज़े बेच कर रोज़ी कमाते हैं।", "villagers seen from far collecting pine cones in baskets, autumn light", 1, {}),
  ("چلغوزہ بازار میں بہت مہنگا بکتا ہے، اور سردیوں میں اسے خاص سوغات سمجھا جاتا ہے۔", "चिलग़ोज़ा बाज़ार में बहुत महंगा बिकता है, और सर्दियों में इसे ख़ास सौग़ात समझा जाता है।", "bowl of shelled pine nuts on a wooden table, close up, warm light", 0, {}),
  ("کونز کو آگ پر گرم کیا جاتا ہے، تاکہ وہ کھلیں اور ان کے اندر سے دانے نکلیں۔", "कोन्ज़ को आग पर गर्म किया जाता है, ताकि वह खुलें और इनके अंदर से दाने निकलें।", "pine cones heating near a fire and opening, close up", 0, {}),
  ("ایف اے او نے شیرانی میں چلغوزے کی پروسیسنگ کا ایک یونٹ بھی کھولا، تاکہ مقامی لوگوں کو بہتر دام ملیں۔", "एफ़ ए ओ ने शीरानी में चिलग़ोज़े की प्रोसेसिंग का एक यूनिट भी खोला, ताकि मक़ामी लोगों को बेहतर दाम मिलें।", "small processing room with nut sorting trays, workers seen from behind", 1, {}),
  ("مئی دو ہزار بائیس میں شیرانی کے جنگل میں بڑی آگ لگی، جو کئی دن تک قابو میں نہ آئی۔", "मई दो हज़ार बाईस में शीरानी के जंगल में बड़ी आग लगी, जो कई दिन तक क़ाबू में न आई।", "forest fire smoke rising over mountain ridges, dusk", 0, {"stamp": "2022"}),
  ("آگ بجھانے کی کوشش میں تین مقامی لوگ جان سے گئے، اور ہزاروں لوگوں کی روزی متاثر ہوئی۔", "आग बुझाने की कोशिश में तीन मक़ामी लोग जान से गए, और हज़ारों लोगों की रोज़ी मुतास्सिर हुई।", "burnt tree trunks on a mountainside, grey light, sad", 0, {}),
  ("اس جنگل کا بچنا ژوب اور شیرانی کے لوگوں کے لیے بہت ضروری ہے۔", "इस जंगल का बचना झोब और शीरानी के लोगों के लिए बहुत ज़रूरी है।", "young pine saplings growing on a mountain slope, hopeful morning light", 0, {}),
 ]),
 ("خدا حافظ ژوب", "emotional", [
  ("ایک شہر جس نے اپنا پرانا نام واپس دریا سے لیا، اور جس کے پہاڑوں پر چلغوزے کے جنگل ہیں۔", "एक शहर जिसने अपना पुराना नाम वापस दरिया से लिया, और जिसके पहाड़ों पर चिलग़ोज़े के जंगल हैं।", "fort on a hill above the town at sunset", 0, {}),
  ("یہ تھا ژوب۔", "यह था झोब।", "mountain valley town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("UrduPoint, FAO inaugurates chilgoza processing unit in Sherani", "https://www.urdupoint.com/en/business/fao-inaugurates-chilgoza-processing-unit-in-s-1286897.html"),
 ("Wikipedia, Zhob (Apozai; Fort Sandeman; 1976 rename; 2023: 46,976)", "https://en.wikipedia.org/wiki/Zhob"),
 ("Wikipedia, Zhob District (2017: 310,544)", "https://en.wikipedia.org/wiki/Zhob_District"),
 ("Balochistan High Court, Zhob district history", "https://bhc.gov.pk/district-judiciary/zhob/introduction/history"),
 ("Wikipedia, Sandeman Fort (1890)", "https://en.wikipedia.org/wiki/Sandeman_Fort"),
 ("Express Tribune, WCLA to help restore historic Sandeman Fort in Zhob", "https://tribune.com.pk/story/2056783/entertainment"),
 ("FIBIS, Fort Sandeman (1901 census 3,552)", "https://wiki.fibis.org/w/Zhob"),
 ("The News (TNS), Exploring the hidden charm of Shinghar", "https://thenews.com.pk/tns/detail/858378-exploring-the-hidden-charm-of-shinghar"),
 ("Wikipedia, Sherani District wildfire (2022)", "https://en.wikipedia.org/wiki/Sherani_District_wildfire"),
 ("The Friday Times, 3 burnt to death as forest fire remains uncontained", "https://thefridaytimes.com/20-May-2022/3-burnt-to-death-in-balochistan-as-forest-fire-remains-uncontained-for-10-days"),
 ("Express Tribune, Thousands lose livelihood in Shirani fire", "https://tribune.com.pk/story/2357723/entertainment"),
 ("Express Tribune, The resilient tribesmen and Balochistan's chilghoza trees", "https://tribune.com.pk/article/89612/the-resilient-tribesmen-and-balochistans-chilghoza-trees"),
]

build({"title": "Zhob ki Sair: Chilghoze ke Jangal | ژوب کی سیر: چلغوزے کے جنگل",
       "title_ur": "ژوب کی سیر: چلغوزے کے جنگل", "thumb_ur": "ژوب: فورٹ سنڈیمن سے ژوب تک", "place": "Zhob, Pakistan"},
      ['31.34,69.45', 'ژوب', 'PAK', 'کوئٹہ@30.18,67.00', 'ڈیرہ اسماعیل خان@31.83,70.90', 'شنغر@31.30,69.80'],
      chapters, sources, 'zhob.json')
