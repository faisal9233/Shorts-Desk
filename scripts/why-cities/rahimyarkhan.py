from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ریگستان کے کنارے", "mystery", [
  ("ایک طرف سبز کھیت اور گنے کی اونچی فصلیں ہیں، اور دوسری طرف ریت کا سنہرا سمندر۔", "एक तरफ़ सब्ज़ खेत और गन्ने की ऊँची फ़सलें हैं, और दूसरी तरफ़ रेत का सुनहरा समंदर।", "tall green sugarcane fields meeting golden desert sand, aerial, morning light", 0, S),
  ("سردیوں میں یہاں ایک خاص پرندہ آتا ہے، اور اس کے پیچھے دور دیس کے مہمان بھی۔", "सर्दियों में यहाँ एक ख़ास परिंदा आता है, और उसके पीछे दूर देस के मेहमान भी।", "large desert bird walking among dry bushes on sand, soft winter light", 0, {"b": "private jet landing on a runway in a flat desert landscape"}),
  ("اور ایک گاؤں میں ایسی مسجد ہے، جسے بننے میں پچاس سال لگے۔", "और एक गाँव में ऐसी मस्जिद है, जिसे बनने में पचास साल लगे।", "richly decorated mosque with colorful tiles and gold details in a village, golden hour", 0, {"hit": True}),
  ("آج ہم چلیں گے رحیم یار خان کی سیر پر۔", "आज हम चलेंगे रहीम यार ख़ान की सैर पर।", "aerial view of a city with straight roads, factories and green fields around, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("رحیم یار خان پنجاب کے بالکل جنوب میں ہے، جہاں پنجاب، سندھ سے ملتا ہے۔", "रहीम यार ख़ान पंजाब के बिल्कुल जुनूब में है, जहाँ पंजाब, सिंध से मिलता है।", "MAP", 0, {}),
  ("اس کے مغرب میں دریائے سندھ ہے، اور مشرق میں چولستان کا ریگستان۔", "इसके मग़रिब में दरियाए सिंध है, और मशरिक़ में चोलिस्तान का रेगिस्तान।", "MAP", 0, {"label": "چولستان"}),
  ("کراچی سے پشاور جانے والی بڑی ریلوے لائن اور قومی شاہراہ، دونوں اسی شہر سے گزرتی ہیں۔", "कराची से पेशावर जाने वाली बड़ी रेलवे लाइन और क़ौमी शाहराह, दोनों इसी शहर से गुज़रती हैं।", "passenger train passing through flat green fields beside a highway, aerial, afternoon", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں پورے ضلع کی آبادی تقریباً پچپن لاکھ تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में पूरे ज़िले की आबादी तक़रीबन पचपन लाख थी।", "busy city chowk with rickshaws, buses and motorbikes, people seen from far", 1, {"stamp": "5,564,703"}),
  ("ان میں سے تقریباً ایک چوتھائی لوگ شہروں میں رہتے ہیں، باقی گاؤں میں۔", "इनमें से तक़रीबन एक चौथाई लोग शहरों में रहते हैं, बाक़ी गाँव में।", "village with mud houses and a tube well among cotton fields, morning", 0, {"stamp": "24%"}),
  ("رحیم یار خان کو پاکستان کے بڑے شہروں میں سولہواں نمبر دیا جاتا ہے۔", "रहीम यार ख़ान को पाकिस्तान के बड़े शहरों में सोलहवाँ नंबर दिया जाता है।", "city skyline with water tower and minarets at sunset", 0, {}),
 ]),
 ("کئی ناموں کا شہر", "epic", [
  ("اس شہر نے تاریخ میں کئی نام بدلے۔", "इस शहर ने तारीख़ में कई नाम बदले।", "old maps of the region overlapping, parchment texture, close up", 0, {}),
  ("ایک روایت کے مطابق یہ علاقہ کبھی پرانے شہر اروڑ سے جڑا تھا، پھر پتن، پھر پھل وڈہ کہلایا۔", "एक रिवायत के मुताबिक़ यह इलाक़ा कभी पुराने शहर अरोड़ से जुड़ा था, फिर पत्तन, फिर फुल वड्डा कहलाया।", "ruins of ancient brick walls in a dry plain, painting style, golden light", 0, {}),
  ("پھر اسے نوشہرہ کہا جانے لگا۔", "फिर इसे नौशहरा कहा जाने लगा।", "small old town with low houses and a mosque, sepia photograph look", 0, {"label": "نوشہرہ"}),
  ("ایک اور روایت کہتی ہے کہ یہ قصبہ اٹھارہ سو پچھتر میں پرانے کھنڈرات پر دوبارہ بسایا گیا۔", "एक और रिवायत कहती है कि यह क़स्बा अठारह सौ पचहत्तर में पुराने खंडरात पर दोबारा बसाया गया।", "people seen from far building mud brick houses near old ruins, painting style", 1, {}),
  ("مگر جب یہاں ریل آئی، تو ایک مسئلہ ہوا۔ پاکستان کے شمال میں بھی ایک نوشہرہ تھا، اور ریل والے دونوں میں الجھ جاتے تھے۔", "मगर जब यहाँ रेल आई, तो एक मसला हुआ। पाकिस्तान के उत्तर में भी एक नौशहरा था, और रेल वाले दोनों में उलझ जाते थे।", "old railway station with a steam train and a name board, vintage look", 0, {"hit": True}),
  ("اس لیے اٹھارہ سو اکاسی میں بہاولپور کے نواب صادق خان چہارم نے اس کا نام اپنے بڑے بیٹے کے نام پر رکھ دیا۔ رحیم یار خان۔", "इसलिए अठारह सौ इक्यासी में बहावलपुर के नवाब सादिक़ ख़ान चहारुम ने इसका नाम अपने बड़े बेटे के नाम पर रख दिया। रहीम यार ख़ान।", "royal nawab court with nobles in turbans seen from far, painting style", 1, {"stamp": "1881", "label": "رحیم یار خان"}),
  ("یہ شہر اس وقت ریاست بہاولپور کا حصہ تھا، اور انیس سو پچپن تک رہا۔", "यह शहर उस वक़्त रियासत बहावलपुर का हिस्सा था, और उन्नीस सौ पचपन तक रहा।", "MAP", 0, {}),
  ("ریاست بہاولپور کے نواب عباسی خاندان سے تھے، اور ان کی حکومت میں نہریں، سڑکیں اور ریلوے پھیلیں۔", "रियासत बहावलपुर के नवाब अब्बासी ख़ानदान से थे, और उनकी हुकूमत में नहरें, सड़कें और रेलवे फैलीं।", "old canal with brick banks and trees, sepia photograph look", 0, {}),
 ]),
 ("پتن مینارہ", "mystery", [
  ("شہر سے تقریباً آٹھ سے تیرہ کلومیٹر دور، ریت کے بیچ ایک اکیلا مینار کھڑا ہے۔ پتن مینارہ۔", "शहर से तक़रीबन आठ से तेरह किलोमीटर दूर, रेत के बीच एक अकेला मीनार खड़ा है। पत्तन मीनारा।", "lone ancient brick tower standing in a sandy plain at sunset, wide shot", 0, {"label": "پتن مینارہ"}),
  ("کہا جاتا ہے کہ یہ ایک پرانی بدھ خانقاہ کا حصہ تھا۔", "कहा जाता है कि यह एक पुरानी बुद्ध ख़ानक़ाह का हिस्सा था।", "painting of an ancient buddhist monastery with monks seen from far in a desert, warm light", 1, {}),
  ("اس کی عمر پر اختلاف ہے۔ کچھ اسے دو ہزار سال پرانا بتاتے ہیں، اور کچھ اس سے بھی زیادہ۔", "इसकी उम्र पर इख़्तिलाफ़ है। कुछ इसे दो हज़ार साल पुराना बताते हैं, और कुछ इससे भी ज़्यादा।", "close up of ancient weathered burnt bricks with cracks, side light", 0, {"stamp": "2000+ saal"}),
  ("آج اس پوری عمارت میں سے صرف یہی ایک مینار بچا ہے۔", "आज इस पूरी इमारत में से सिर्फ़ यही एक मीनार बचा है।", "single brick tower with birds flying around it, dusk, lonely mood", 0, {"hit": True}),
  ("اس جگہ پر زیادہ تحقیق نہیں ہوئی، اس لیے اس کے بہت سے راز ابھی کھلنے باقی ہیں۔", "इस जगह पर ज़्यादा तहक़ीक़ नहीं हुई, इसलिए इसके बहुत से राज़ अभी खुलने बाक़ी हैं।", "sand blowing across the base of an old ruin, mysterious mood", 0, {}),
 ]),
 ("بھونگ مسجد", "warm", [
  ("رحیم یار خان کے ضلع میں، صادق آباد کے پاس بھونگ نام کا ایک گاؤں ہے۔", "रहीम यार ख़ान के ज़िले में, सादिक़ाबाद के पास भोंग नाम का एक गाँव है।", "MAP", 0, {"label": "بھونگ"}),
  ("یہاں انیس سو بتیس میں ایک مقامی زمیندار نے ایک مسجد بنوانی شروع کی۔", "यहाँ उन्नीस सौ बत्तीस में एक मक़ामी ज़मींदार ने एक मस्जिद बनवानी शुरू की।", "craftsmen's hands carving marble and setting colored tiles, close up, warm light", 1, {"stamp": "1932"}),
  ("اس کا کام تقریباً پچاس سال چلتا رہا، اور یہ انیس سو بیاسی میں مکمل ہوئی۔", "इसका काम तक़रीबन पचास साल चलता रहा, और यह उन्नीस सौ बयासी में मुकम्मल हुई।", "mosque courtyard with ornate arches, marble floor and colorful tiles, afternoon", 0, {"stamp": "1982"}),
  ("کہا جاتا ہے کہ اس پر کام کرنے کے لیے دور دور سے کاریگر بلائے گئے، جنہوں نے کئی نسلوں تک یہاں کام کیا۔", "कहा जाता है कि इस पर काम करने के लिए दूर दूर से कारीगर बुलाए गए, जिन्होंने कई नस्लों तक यहाँ काम किया।", "old craftsman's hands painting fine floral patterns on a wall, close up", 1, {}),
  ("اس میں سنگ مرمر، رنگ برنگی ٹائلیں، شیشے کا کام اور سونے کا رنگ استعمال ہوا۔", "इसमें संग ए मरमर, रंग बिरंगी टाइलें, शीशे का काम और सोने का रंग इस्तेमाल हुआ।", "detailed mirror work and gold painted ceiling inside a mosque, close up", 0, {}),
  ("انیس سو چھیاسی میں اسے فن تعمیر کا مشہور آغا خان ایوارڈ ملا۔", "उन्नीस सौ छियासी में इसे फ़न ए तामीर का मशहूर आग़ा ख़ान अवॉर्ड मिला।", "wide view of a grand decorated mosque with domes and minarets, blue sky", 0, {"stamp": "1986", "hit": True}),
  ("یہ ایک گاؤں کی مسجد ہے، مگر اس کی سجاوٹ کسی شاہی محل جیسی ہے۔ اسی لیے اسے رحیم یار خان کا چھپا ہوا خزانہ کہا جاتا ہے۔", "यह एक गाँव की मस्जिद है, मगर इसकी सजावट किसी शाही महल जैसी है। इसी लिए इसे रहीम यार ख़ान का छुपा हुआ ख़ज़ाना कहा जाता है।", "ornate gate of a mosque opening onto village fields, golden hour", 0, {}),
  ("آج پنجاب حکومت نے اسے ورثے کی جگہ قرار دیا ہے، اور لوگ دور دور سے اسے دیکھنے آتے ہیں۔", "आज पंजाब हुकूमत ने इसे विरसे की जगह क़रार दिया है, और लोग दूर दूर से इसे देखने आते हैं।", "visitors seen from far walking in a decorated mosque courtyard, evening", 1, {}),
 ]),
 ("شاہی مہمان", "upbeat", [
  ("سردیوں میں چولستان میں ایک خاص پرندہ آتا ہے، تلور۔", "सर्दियों में चोलिस्तान में एक ख़ास परिंदा आता है, तलूर।", "houbara bustard walking on desert sand among small bushes, morning light", 0, {"label": "تلور"}),
  ("یہ ریگستان کا ایک بڑا اور شرمیلا پرندہ ہے، جس کی تعداد کم ہوتی جا رہی ہے۔", "यह रेगिस्तान का एक बड़ा और शर्मीला परिंदा है, जिसकी तादाद कम होती जा रही है।", "shy large bird hiding behind a desert shrub, telephoto, soft light", 0, {}),
  ("کئی برسوں سے متحدہ عرب امارات کے شاہی خاندان کے لوگ دسمبر اور جنوری میں یہاں آتے رہے ہیں۔", "कई बरसों से मुत्तहिदा अरब अमारात के शाही ख़ानदान के लोग दिसंबर और जनवरी में यहाँ आते रहे हैं।", "convoy of vehicles crossing a desert track, seen from far, winter sun", 0, {}),
  ("شیخ زاید نے یہاں ایک محل بنوایا، اور شہر کے ہوائی اڈے اور سڑک کی تعمیر میں بھی پیسہ لگایا۔", "शेख़ ज़ायद ने यहाँ एक महल बनवाया, और शहर के हवाई अड्डे और सड़क की तामीर में भी पैसा लगाया।", "grand palace with white walls and gardens in a desert setting, aerial", 0, {}),
  ("ایک رپورٹ کے مطابق شاہی مہمان اپنے نجی جہازوں میں سیدھے رحیم یار خان کے ہوائی اڈے پر اترتے تھے۔", "एक रिपोर्ट के मुताबिक़ शाही मेहमान अपने निजी जहाज़ों में सीधे रहीम यार ख़ान के हवाई अड्डे पर उतरते थे।", "private jet parked at a small airport at dusk with lights on", 0, {}),
  ("اسی لیے آج اس ہوائی اڈے کا نام شیخ زاید انٹرنیشنل ایئرپورٹ ہے۔ دو ہزار نو میں اسے بین الاقوامی درجہ ملا۔", "इसी लिए आज इस हवाई अड्डे का नाम शेख़ ज़ायद इंटरनेशनल एयरपोर्ट है। दो हज़ार नौ में इसे बैनुल अक़वामी दर्जा मिला।", "small airport terminal with a plane on the tarmac at sunset", 0, {"stamp": "2009", "hit": True}),
  ("دو ہزار اٹھارہ میں امارات نے یہاں تلور کی تعداد بڑھانے کے لیے ایک ہزار پالے ہوئے پرندے آزاد کیے۔", "दो हज़ार अठारह में अमारात ने यहाँ तलूर की तादाद बढ़ाने के लिए एक हज़ार पाले हुए परिंदे आज़ाद किए।", "several large birds being released from crates into a desert at dawn", 0, {"stamp": "1000"}),
  ("یوں یہ شہر پاکستان اور امارات کی دوستی کی ایک علامت بھی بن گیا۔", "यूँ यह शहर पाकिस्तान और अमारात की दोस्ती की एक अलामत भी बन गया।", "two flags waving side by side against a blue sky, slow motion", 0, {}),
 ]),
 ("گنا، کپاس اور کھاد", "modern", [
  ("رحیم یار خان کی اصل طاقت اس کی زراعت اور صنعت ہے۔", "रहीम यार ख़ान की असल ताक़त इसकी ज़राअत और सनअत है।", "cotton fields with white bolls and workers seen from far, sunny", 1, {}),
  ("ضلع میں چھ شوگر ملیں ہیں، جو روزانہ تقریباً ایک لاکھ پینتیس ہزار ٹن گنا پیستی ہیں۔ یہ کسی ایک ضلع میں ملک بھر میں سب سے زیادہ ہے۔", "ज़िले में छह शुगर मिलें हैं, जो रोज़ाना तक़रीबन एक लाख पैंतीस हज़ार टन गन्ना पीसती हैं। यह किसी एक ज़िले में मुल्क भर में सबसे ज़्यादा है।", "trucks loaded with sugarcane lined up outside a sugar mill, smoke from chimneys", 0, {"stamp": "135,000 t/day", "hit": True}),
  ("ایک رپورٹ کے مطابق ملک کی تقریباً چالیس فیصد چینی پیسنے کی صلاحیت اسی ضلع اور اس کے آس پاس ہے۔", "एक रिपोर्ट के मुताबिक़ मुल्क की तक़रीबन चालीस फ़ीसद चीनी पीसने की सलाहियत इसी ज़िले और इसके आस पास है।", "sugar crystals pouring on a conveyor in a mill, close up", 0, {"stamp": "~40%"}),
  ("یہاں کپاس صاف کرنے کے تقریباً ایک سو بیاسی یونٹ ہیں، اور کھاد کے بڑے کارخانے بھی۔", "यहाँ कपास साफ़ करने के तक़रीबन एक सौ बयासी यूनिट हैं, और खाद के बड़े कारख़ाने भी।", "piles of white cotton in a ginning factory yard, workers seen from behind", 1, {"stamp": "182"}),
  ("کھاد کے یہ کارخانے ملک بھر کے کسانوں کو یوریا پہنچاتے ہیں، جس سے گندم اور دوسری فصلیں اگتی ہیں۔", "खाद के यह कारख़ाने मुल्क भर के किसानों को यूरिया पहुँचाते हैं, जिससे गेहूँ और दूसरी फ़सलें उगती हैं।", "large fertilizer plant with towers and pipes at sunset, wide shot", 0, {}),
  ("مگر ایک رپورٹ کے مطابق پانی کی کمی کی وجہ سے کسان کپاس چھوڑ کر گنا زیادہ اگانے لگے ہیں، جو زیادہ پانی پیتا ہے۔", "मगर एक रिपोर्ट के मुताबिक़ पानी की कमी की वजह से किसान कपास छोड़ कर गन्ना ज़्यादा उगाने लगे हैं, जो ज़्यादा पानी पीता है।", "dry cracked field next to a lush sugarcane field, contrast, afternoon", 0, {}),
  ("یہاں انجینئرنگ کی ایک یونیورسٹی اور ایک میڈیکل کالج بھی ہے، جہاں جنوبی پنجاب کے نوجوان پڑھتے ہیں۔", "यहाँ इंजीनियरिंग की एक यूनिवर्सिटी और एक मेडिकल कॉलेज भी है, जहाँ जुनूबी पंजाब के नौजवान पढ़ते हैं।", "students seen from behind walking into a modern university building, morning", 1, {}),
 ]),
 ("خدا حافظ رحیم یار خان", "emotional", [
  ("ایک شہر جس نے کئی نام بدلے، مگر اپنی مٹی کا رنگ نہیں بدلا۔", "एक शहर जिसने कई नाम बदले, मगर अपनी मिट्टी का रंग नहीं बदला।", "desert dunes glowing at sunset with a lone tower far away", 0, {}),
  ("جہاں ایک طرف ریگستان ہے، دوسری طرف گنے کے کھیت، اور بیچ میں محنتی لوگ۔", "जहाँ एक तरफ़ रेगिस्तान है, दूसरी तरफ़ गन्ने के खेत, और बीच में मेहनती लोग।", "farmer seen from behind walking along a canal at dusk", 1, {}),
  ("یہ تھا رحیم یار خان۔", "यह था रहीम यार ख़ान।", "decorated mosque lit at night with reflections, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through sugarcane fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Rahim Yar Khan (renamed 1881; 16th most populous)", "https://en.wikipedia.org/wiki/Rahim_Yar_Khan"),
 ("Wikipedia, Rahim Yar Khan District (2023: 5,564,703)", "https://en.wikipedia.org/wiki/Rahim_Yar_Khan_District"),
 ("District Government Rahim Yar Khan, Our history", "https://rykhan.punjab.gov.pk/node/68"),
 ("KFUEIT, RYK: the city of ancient heritage", "https://kfueit.edu.pk/ryk-the-city-of-ancient-heritage"),
 ("FIBIS, Rahim Yar Khan", "https://wiki.fibis.org/w/Rahim_Yar_Khan"),
 ("Wikipedia, Patan Minara", "https://en.wikipedia.org/wiki/Patan_minara"),
 ("Express Tribune, Pattan Minara: forgotten Buddhist monastery", "https://tribune.com.pk/story/1382047/old-times-pattan-minara-forgotten-buddhist-monastery"),
 ("Wikipedia, Bhong Mosque (1932–1982; Aga Khan Award 1986)", "https://en.wikipedia.org/wiki/Bhong_Mosque"),
 ("Aga Khan Development Network, Bhong Mosque", "https://the.akdn/en/architecture/project/bhong-mosque"),
 ("Dawn, The Bhong Mosque", "https://www.dawn.com/news/1388133"),
 ("Wikipedia, Shaikh Zayed International Airport (international 2009)", "https://en.wikipedia.org/wiki/Shaikh_Zayed_International_Airport"),
 ("Dawn, The houbara: dodging extinction", "https://www.dawn.com/news/1201660"),
 ("UAE Ministry of Foreign Affairs, Houbara release in Rahim Yar Khan (2018)", "https://www.mofa.gov.ae/en/mediahub/news/2019/2018/5/12/12-05-2018-uae-pakistan"),
 ("District Government Rahim Yar Khan, District industries", "https://rykhan.punjab.gov.pk/node/127"),
 ("Dawn, Sugarcane footprint on the rise in cotton belt", "https://www.dawn.com/news/1955567"),
]

build({"title": "Rahim Yar Khan ki Sair: Registan aur Ganne ka Shehar | رحیم یار خان کی سیر: ریگستان اور گنے کا شہر",
       "title_ur": "رحیم یار خان کی سیر: ریگستان اور گنے کا شہر", "thumb_ur": "رحیم یار خان: کئی ناموں کا شہر", "place": "Rahim Yar Khan, Pakistan"},
      ['28.42,70.30', 'رحیم یار خان', 'PAK', 'بہاولپور@29.40,71.68', 'سکھر@27.70,68.86', 'بھونگ@28.36,69.91'],
      chapters, sources, 'rahimyarkhan.json')
