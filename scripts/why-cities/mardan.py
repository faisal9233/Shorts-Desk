from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑی پر خانقاہ", "mystery", [
  ("ایک پہاڑی کی چوٹی پر پتھروں سے بنے چھوٹے چھوٹے کمرے ہیں، جیسے کوئی پرانا شہر۔", "एक पहाड़ी की चोटी पर पत्थरों से बने छोटे छोटे कमरे हैं, जैसे कोई पुराना शहर।", "ancient stone monastery ruins on a hilltop with small cells, aerial, morning light", 0, S),
  ("یہاں تقریباً دو ہزار سال پہلے بدھ بھکشو رہتے، پڑھتے اور عبادت کرتے تھے۔", "यहाँ तक़रीबन दो हज़ार साल पहले बुद्ध भिक्षु रहते, पढ़ते और इबादत करते थे।", "monks seen from far walking between stone buildings, painting style, warm light", 1, {"hit": True}),
  ("اور کچھ ہی دور ایک بڑی چٹان پر ایک بادشاہ کے احکام کندہ ہیں، بائیس سو سال سے بھی زیادہ پرانے۔", "और कुछ ही दूर एक बड़ी चट्टान पर एक बादशाह के अहकाम कुंदा हैं, बाईस सौ साल से भी ज़्यादा पुराने।", "large boulder with ancient carved script under a protective shed, soft light", 0, {}),
  ("آج ہم چلیں گے مردان کی سیر پر۔", "आज हम चलेंगे मरदान की सैर पर।", "aerial view of a green valley town with sugarcane fields and hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("مردان خیبر پختونخوا میں، پشاور کے شمال مشرق میں ہے۔", "मरदान ख़ैबर पख़्तूनख़्वा में, पेशावर के उत्तर पूरब में है।", "MAP", 0, {}),
  ("مردان ڈویژن میں مردان کے ساتھ صوابی کا ضلع بھی آتا ہے، اور دو ہزار تئیس میں پورے ڈویژن کی آبادی چھیالیس لاکھ سے زیادہ تھی۔", "मरदान डिवीज़न में मरदान के साथ सवाबी का ज़िला भी आता है, और दो हज़ार तेईस में पूरे डिवीज़न की आबादी छियालीस लाख से ज़्यादा थी।", "MAP", 0, {"stamp": "4,639,498"}),
  ("یہ پشاور کے بعد صوبے کے بڑے شہروں میں شمار ہوتا ہے، اور مردان ڈویژن کا صدر مقام ہے۔", "यह पेशावर के बाद सूबे के बड़े शहरों में शुमार होता है, और मरदान डिवीज़न का सदर मक़ाम है।", "MAP", 0, {"label": "مردان"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً تین لاکھ اڑسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन तीन लाख अड़सठ हज़ार थी।", "busy bazaar street with shops and rickshaws, people seen from far, afternoon", 1, {"stamp": "368,302"}),
  ("اور پورے ضلع میں تقریباً ستائیس لاکھ پینتالیس ہزار لوگ رہتے ہیں۔", "और पूरे ज़िले में तक़रीबन सत्ताईस लाख पैंतालीस हज़ार लोग रहते हैं।", "green fields with villages and distant mountains, morning haze", 0, {"stamp": "2,744,898"}),
  ("کہا جاتا ہے کہ شہر کا نام ایک صوفی بزرگ پیر مردان شاہ کے نام پر پڑا۔", "कहा जाता है कि शहर का नाम एक सूफ़ी बुज़ुर्ग पीर मरदान शाह के नाम पर पड़ा।", "small old shrine with a white dome among trees, soft light", 0, {"label": "پیر مردان شاہ"}),
  ("کچھ لوگ کہتے ہیں کہ مردان کا مطلب ہے بہادر مردوں کی زمین۔", "कुछ लोग कहते हैं कि मरदान का मतलब है बहादुर मर्दों की ज़मीन।", "mountains around a valley at sunset with a lone horseman seen from far", 1, {}),
 ]),
 ("گندھارا کی سرزمین", "epic", [
  ("یہ پورا علاقہ کبھی گندھارا کی پرانی سلطنت کا حصہ تھا۔", "यह पूरा इलाक़ा कभी गंधारा की पुरानी सल्तनत का हिस्सा था।", "MAP", 0, {"label": "گندھارا"}),
  ("گندھارا اپنے فن کے لیے مشہور تھا۔ پتھر کے ایسے مجسمے، جن میں یونانی اور مقامی انداز ایک ساتھ ملتے ہیں۔", "गंधारा अपने फ़न के लिए मशहूर था। पत्थर के ऐसे मुजस्समे, जिनमें यूनानी और मक़ामी अंदाज़ एक साथ मिलते हैं।", "grey schist stone sculpture with greek style drapery in a museum, close up", 0, {}),
  ("ان مجسموں میں کپڑوں کی تہیں، بالوں کے گھنگھر اور چہروں کا سکون بہت باریکی سے بنایا گیا۔", "इन मुजस्समों में कपड़ों की तहें, बालों के घुँघर और चेहरों का सुकून बहुत बारीकी से बनाया गया।", "close up of carved stone drapery folds on an ancient sculpture, side light", 0, {}),
  ("مردان کے ضلع میں جگہ جگہ اس دور کے کھنڈر بکھرے ہیں۔", "मरदान के ज़िले में जगह जगह उस दौर के खंडर बिखरे हैं।", "ancient stone walls in a field with sheep grazing, golden light", 0, {}),
  ("اس دور میں یہاں سے تجارتی قافلے گزرتے تھے، جو وسطی ایشیا کو ہندوستان سے جوڑتے تھے۔", "उस दौर में यहाँ से तिजारती क़ाफ़िले गुज़रते थे, जो वस्ती एशिया को हिंदुस्तान से जोड़ते थे।", "camel caravan seen from far on an ancient mountain road, painting style", 1, {}),
  ("کئی مجسمے اور نقش آج پشاور اور دنیا کے دوسرے میوزیموں میں رکھے ہیں۔", "कई मुजस्समे और नक़्श आज पेशावर और दुनिया के दूसरे म्यूज़ियमों में रखे हैं।", "museum hall with ancient stone reliefs in glass cases, no people", 0, {"hit": True}),
 ]),
 ("تخت بھائی", "mystery", [
  ("مردان سے کچھ فاصلے پر تخت بھائی کی خانقاہ ہے۔", "मरदान से कुछ फ़ासले पर तख़्त भाई की ख़ानक़ाह है।", "MAP", 0, {"label": "تخت بھائی"}),
  ("یہ پہلی صدی میں بنی، اور ساتویں صدی تک آباد رہی۔", "यह पहली सदी में बनी, और सातवीं सदी तक आबाद रही।", "stone courtyard surrounded by small monk cells, morning light", 0, {"stamp": "1st–7th c."}),
  ("اس میں ایک بڑا صحن ہے جہاں چھوٹے چھوٹے سٹوپے تھے، اور اس کے گرد بھکشوؤں کے رہنے کے کمرے۔", "इसमें एक बड़ा सहन है जहाँ छोटे छोटे स्तूपे थे, और इसके गिर्द भिक्षुओं के रहने के कमरे।", "courtyard with many small stupa bases surrounded by stone niches, aerial", 0, {}),
  ("یہاں ایک اسمبلی ہال، کھانے کا کمرہ اور پانی کے ٹینک بھی تھے۔", "यहाँ एक असेंबली हॉल, खाने का कमरा और पानी के टैंक भी थे।", "ancient stone water tank and meeting hall ruins, soft light", 0, {}),
  ("نام کا مطلب فارسی میں کچھ یوں بتایا جاتا ہے: تخت، اور پانی کا چشمہ۔", "नाम का मतलब फ़ारसी में कुछ यूँ बताया जाता है: तख़्त, और पानी का चश्मा।", "small natural spring flowing from rocks on a hillside, close up", 0, {}),
  ("پہاڑی پر ہونے کی وجہ سے یہ حملہ آوروں سے بچی رہی، اور آج بھی کافی اچھی حالت میں ہے۔", "पहाड़ी पर होने की वजह से यह हमला आवरों से बची रही, और आज भी काफ़ी अच्छी हालत में है।", "stone stairs leading up through ruins on a steep hill, wide shot", 0, {}),
  ("بعض ذرائع کے مطابق یہ علاقہ ہنوں کے حملوں کے دور میں برباد ہوا، مگر اس پر مؤرخوں کی رائے ایک نہیں۔", "बाज़ ज़राए के मुताबिक़ यह इलाक़ा हूणों के हमलों के दौर में बर्बाद हुआ, मगर इस पर मुअर्रिख़ों की राय एक नहीं।", "smoke over ancient ruins at dusk, painting style, dramatic", 0, {}),
  ("بیسویں صدی کے شروع میں یہاں کھدائی ہوئی، اور بہت سی چیزیں ملیں۔", "बीसवीं सदी के शुरू में यहाँ खुदाई हुई, और बहुत सी चीज़ें मिलीं।", "early 1900s excavation with workers seen from far, sepia photograph look", 1, {}),
  ("انیس سو اسی میں یونیسکو نے اسے عالمی ورثہ قرار دیا۔ اسے گندھارا کی سب سے بڑی بدھ باقیات میں گنا جاتا ہے۔", "उन्नीस सौ अस्सी में यूनेस्को ने इसे आलमी विरसा क़रार दिया। इसे गंधारा की सबसे बड़ी बुद्ध बाक़ियात में गिना जाता है।", "wide view of a hilltop monastery complex under a blue sky", 0, {"stamp": "UNESCO 1980", "hit": True}),
  ("اسی فہرست میں قریب ہی ایک پرانے قلعہ بند شہر، سہری بہلول کے کھنڈر بھی شامل ہیں۔", "इसी फ़ेहरिस्त में क़रीब ही एक पुराने क़िला बंद शहर, सहरी बहलोल के खंडर भी शामिल हैं।", "remains of an ancient fortified mound town with walls, aerial", 0, {"label": "سہری بہلول"}),
  ("آج یہاں ملک اور باہر سے سیاح آتے ہیں، اور پہاڑی پر چڑھ کر وادی کا نظارہ کرتے ہیں۔", "आज यहाँ मुल्क और बाहर से सय्याह आते हैं, और पहाड़ी पर चढ़ कर वादी का नज़ारा करते हैं।", "tourists seen from far climbing stone steps to hilltop ruins, sunny", 1, {}),
 ]),
 ("پتھر پر لکھے احکام", "mystery", [
  ("مردان کے پاس شہباز گڑھی کا گاؤں ہے، جو تین پرانے راستوں کے سنگم پر تھا۔", "मरदान के पास शहबाज़ गढ़ी का गाँव है, जो तीन पुराने रास्तों के संगम पर था।", "MAP", 0, {"label": "شہباز گڑھی"}),
  ("یہاں دو بڑی چٹانوں پر موریہ بادشاہ اشوک کے احکام کندہ ہیں۔", "यहाँ दो बड़ी चट्टानों पर मौर्य बादशाह अशोक के अहकाम कुंदा हैं।", "two large boulders with ancient carvings under shelters on a hillside", 0, {}),
  ("یہ تقریباً بائیس سو سال پہلے لکھے گئے، ایک پرانے رسم الخط میں جسے خروشٹی کہتے ہیں۔", "यह तक़रीबन बाईस सौ साल पहले लिखे गए, एक पुराने रस्मुल ख़त में जिसे ख़रोष्ठी कहते हैं।", "close up of ancient kharosthi script carved in rock, side light", 0, {"label": "خروشٹی", "hit": True}),
  ("خروشٹی دائیں سے بائیں لکھی جاتی تھی، بالکل اردو کی طرح۔", "ख़रोष्ठी दाएँ से बाएँ लिखी जाती थी, बिल्कुल उर्दू की तरह।", "finger pointing along an ancient script line right to left, close up", 1, {}),
  ("ان میں رحم دلی، جانوروں پر مہربانی اور سب مذاہب کی عزت کی باتیں لکھی ہیں۔", "इनमें रहम दिली, जानवरों पर मेहरबानी और सब मज़ाहिब की इज़्ज़त की बातें लिखी हैं।", "gentle deer and birds in a peaceful forest clearing, soft light", 0, {}),
  ("سوچیں، ایک بادشاہ نے اپنے پیغام پتھروں پر لکھوائے، اور وہ آج بھی ہمارے سامنے ہیں۔", "सोचें, एक बादशाह ने अपने पैग़ाम पत्थरों पर लिखवाए, और वह आज भी हमारे सामने हैं।", "slow pan across carved rock surface with sunlight, dramatic", 0, {}),
 ]),
 ("گائیڈز کا شہر", "epic", [
  ("انیسویں صدی میں انگریزوں نے ایک خاص فوجی دستہ بنایا، جسے گائیڈز کہتے تھے۔", "उन्नीसवीं सदी में अंग्रेज़ों ने एक ख़ास फ़ौजी दस्ता बनाया, जिसे गाइड्स कहते थे।", "painting style of cavalry soldiers in khaki uniforms on horses, seen from far", 1, {"label": "Guides"}),
  ("یہ دستہ اٹھارہ سو چھیالیس میں بنا، اور کچھ سال بعد اس کا مستقل ٹھکانہ مردان بن گیا۔", "यह दस्ता अठारह सौ छियालीस में बना, और कुछ साल बाद इसका मुस्तक़िल ठिकाना मरदान बन गया।", "old colonial cantonment with barracks and parade ground, sepia look", 0, {"stamp": "1846"}),
  ("اس میں زیادہ تر مقامی لوگ بھرتی ہوتے تھے، جو علاقے کے راستوں اور زبانوں سے واقف تھے۔", "इसमें ज़्यादा तर मक़ामी लोग भर्ती होते थे, जो इलाक़े के रास्तों और ज़बानों से वाक़िफ़ थे।", "local soldiers seen from far on horses in a mountain pass, painting style", 1, {}),
  ("مردان چھاؤنی میں گائیڈز کی ایک پرانی یادگار ہے، جو اٹھارہ سو اناسی میں کابل میں مارے گئے سپاہیوں کی یاد میں بنی۔", "मरदान छावनी में गाइड्स की एक पुरानी यादगार है, जो अठारह सौ उनासी में काबुल में मारे गए सिपाहियों की याद में बनी।", "old memorial arch with stone plaques in a quiet garden, afternoon", 0, {"stamp": "1879"}),
  ("آج بھی مردان ایک اہم فوجی مرکز ہے۔", "आज भी मरदान एक अहम फ़ौजी मरकज़ है।", "tree lined cantonment road with old buildings, morning", 0, {}),
  ("شہر میں آج کئی کالج اور ایک یونیورسٹی بھی ہے، جہاں آس پاس کے اضلاع سے طلبہ پڑھنے آتے ہیں۔", "शहर में आज कई कॉलेज और एक यूनिवर्सिटी भी है, जहाँ आस पास के ज़िलों से तलबा पढ़ने आते हैं।", "students seen from behind walking on a university lawn, morning", 1, {}),
 ]),
 ("گنے کی مٹھاس", "warm", [
  ("مردان کی زمین بہت زرخیز ہے، اور یہاں گنا، گندم اور تمباکو اگتا ہے۔", "मरदान की ज़मीन बहुत ज़रख़ेज़ है, और यहाँ गन्ना, गेहूँ और तम्बाकू उगता है।", "tall sugarcane fields with mountains behind, golden light", 0, {"hit": True}),
  ("دریائے کابل اور سوات کی نہروں کا پانی ان کھیتوں تک پہنچتا ہے۔", "दरियाए काबुल और स्वात की नहरों का पानी इन खेतों तक पहुँचता है।", "canal flowing through green fields with mountains far away, morning", 0, {}),
  ("یہاں پریمیئر شوگر ملز بنی، جو اپنے وقت میں ایشیا کی سب سے بڑی شوگر مل کہی جاتی تھی۔", "यहाँ प्रीमियर शुगर मिल्ज़ बनी, जो अपने वक़्त में एशिया की सबसे बड़ी शुगर मिल कही जाती थी।", "old large sugar mill with chimneys and cane trucks, aerial", 0, {}),
  ("اس مل نے مردان کو صوبے کے بڑے صنعتی مرکزوں میں شامل کر دیا۔", "इस मिल ने मरदान को सूबे के बड़े सनअती मरकज़ों में शामिल कर दिया।", "workers seen from behind unloading sugarcane at a mill gate", 1, {}),
  ("سردیوں میں گاؤں میں گنے کے رس سے گڑ بنایا جاتا ہے، اور ہوا میں اس کی میٹھی خوشبو پھیل جاتی ہے۔", "सर्दियों में गाँव में गन्ने के रस से गुड़ बनाया जाता है, और हवा में उसकी मीठी ख़ुशबू फैल जाती है।", "large iron pan boiling sugarcane juice over fire, steam, close up", 0, {}),
  ("یہاں کے لوگ اپنی مہمان نوازی کے لیے مشہور ہیں، اور حجرے میں بیٹھ کر قہوہ پیتے ہیں۔", "यहाँ के लोग अपनी मेहमान नवाज़ी के लिए मशहूर हैं, और हुजरे में बैठ कर क़हवा पीते हैं।", "green tea pouring into small cups on a wooden tray, close up, warm", 0, {}),
  ("یہاں پشتو زبان بولی جاتی ہے، اور شادیوں میں ڈھول اور اتنڑ کا رقص ہوتا ہے۔", "यहाँ पश्तो ज़बान बोली जाती है, और शादियों में ढोल और अतन का रक़्स होता है।", "men seen from far dancing in a circle with drums at an outdoor celebration, evening", 1, {}),
 ]),
 ("خدا حافظ مردان", "emotional", [
  ("ایک شہر جہاں دو ہزار سال پرانی خانقاہ ہے، پتھروں پر لکھے پیغام ہیں، اور گنے کی مٹھاس ہے۔", "एक शहर जहाँ दो हज़ार साल पुरानी ख़ानक़ाह है, पत्थरों पर लिखे पैग़ाम हैं, और गन्ने की मिठास है।", "hilltop ruins at sunset with fields below", 0, {}),
  ("جہاں گندھارا کے پتھر، انگریز دور کی چھاؤنی اور پشتون مہمان نوازی ایک ساتھ ملتے ہیں۔", "जहाँ गंधारा के पत्थर, अंग्रेज़ दौर की छावनी और पश्तून मेहमान नवाज़ी एक साथ मिलते हैं।", "old stone carving and a cup of green tea side by side, warm light", 0, {}),
  ("یہ تھا مردان۔", "यह था मरदान।", "stone monastery lit by last light of the day, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through sugarcane fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Mardan Division (2023: 4,639,498)", "https://en.wikipedia.org/wiki/Mardan_Division"),
 ("Wikipedia, Mardan (2023: 368,302; name)", "https://en.wikipedia.org/wiki/Mardan"),
 ("Wikipedia, Mardan District (2023: 2,744,898)", "https://en.wikipedia.org/wiki/Mardan_District"),
 ("CityPopulation.de, Mardan", "https://www.citypopulation.de/en/pakistan/khyberpakhtunkhwa/admin/617__mardan"),
 ("Wikipedia, Takht-i-Bahi (1st–7th century; UNESCO 1980)", "https://en.wikipedia.org/wiki/Takht-i-Bahi"),
 ("UNESCO, Buddhist ruins of Takht-i-Bahi and neighbouring city remains at Sahr-i-Bahlol", "https://whc.unesco.org/en/list/140"),
 ("Classical Art Research Centre, Oxford, Takht-i-Bahi essay", "https://www.carc.ox.ac.uk/PublicFiles/media/Essay_Takht_i_Bahi.pdf"),
 ("Wikipedia, Shahbaz Garhi (Ashoka edicts; Kharosthi)", "https://en.wikipedia.org/wiki/Shahbaz_Garhi"),
 ("Wikipedia, Mardan Cantonment (Guides)", "https://en.wikipedia.org/wiki/Mardan_Cantonment"),
 ("Wikipedia, Corps of Guides (1846)", "https://en.wikipedia.org/wiki/Corps_of_Guides_(India)"),
 ("Pakistan & Gulf Economist, Mardan (Premier Sugar Mills)", "https://www.pakistangulfeconomist.com/?p=9669"),
 ("Dawn, Takht-i-Bahi", "https://www.dawn.com/news/1185519"),
]

build({"title": "Mardan ki Sair: Gandhara ka Khazana | مردان کی سیر: گندھارا کا خزانہ",
       "title_ur": "مردان کی سیر: گندھارا کا خزانہ", "thumb_ur": "مردان: پہاڑی پر خانقاہ", "place": "Mardan, Pakistan"},
      ['34.20,72.04', 'مردان', 'PAK', 'پشاور@34.01,71.58', 'تخت بھائی@34.32,71.95', 'شہباز گڑھی@34.24,72.16'],
      chapters, sources, 'mardan.json')
