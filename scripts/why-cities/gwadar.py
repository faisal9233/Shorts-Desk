from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("خریدا ہوا شہر", "mystery", [
  ("دنیا میں بہت کم شہر ایسے ہیں جنہیں ایک ملک نے دوسرے ملک سے پیسے دے کر خریدا ہو۔", "दुनिया में बहुत कम शहर ऐसे हैं जिन्हें एक मुल्क ने दूसरे मुल्क से पैसे दे कर ख़रीदा हो।", "old treaty document with seals on a wooden desk, close up, warm light", 0, S),
  ("پاکستان کا ایک ساحلی شہر انہی میں سے ایک ہے۔", "पाकिस्तान का एक साहिली शहर इन्हीं में से एक है।", "fishing boats on a turquoise sea near a rocky headland, morning", 0, {"hit": True}),
  ("کبھی یہ مچھیروں کا ایک چھوٹا سا قصبہ تھا۔ آج یہاں ایک گہرے پانی کی بندرگاہ ہے۔", "कभी यह मछेरों का एक छोटा सा क़स्बा था। आज यहाँ एक गहरे पानी की बंदरगाह है।", "deep water port with cranes beside a small fishing harbor, aerial", 0, {}),
  ("آج ہم چلیں گے گوادر کی سیر پر۔", "आज हम चलेंगे ग्वादर की सैर पर।", "aerial view of a coastal town on a narrow strip of land between two bays, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("گوادر بلوچستان کے جنوب مغرب میں، بحیرہ عرب کے ساحل پر ہے۔", "ग्वादर बलूचिस्तान के जुनूब मग़रिब में, बहीरा ए अरब के साहिल पर है।", "MAP", 0, {}),
  ("یہاں سے ایران کی سرحد زیادہ دور نہیں، اور سمندر کے پار عمان ہے۔", "यहाँ से ईरान की सरहद ज़्यादा दूर नहीं, और समुंदर के पार ओमान है।", "MAP", 0, {}),
  ("شہر ایک پتلی سی زمین پر بسا ہے، جس کے دونوں طرف سمندر کی خلیجیں ہیں، اور آگے ایک اونچی چٹانی پہاڑی۔", "शहर एक पतली सी ज़मीन पर बसा है, जिसके दोनों तरफ़ समुंदर की ख़लीजें हैं, और आगे एक ऊँची चट्टानी पहाड़ी।", "town on a narrow sandy isthmus with bays on both sides and a flat topped cliff, aerial", 0, {"hit": True}),
  ("اس پہاڑی پر سے دونوں طرف سمندر نظر آتا ہے، اور شام کو یہاں سے سورج ڈوبنے کا منظر بہت خوبصورت ہوتا ہے۔", "इस पहाड़ी पर से दोनों तरफ़ समुंदर नज़र आता है, और शाम को यहाँ से सूरज डूबने का मंज़र बहुत ख़ूबसूरत होता है।", "view from a cliff top over two bays at sunset", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں گوادر شہر کی آبادی تقریباً اکہتر ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में ग्वादर शहर की आबादी तक़रीबन इकहत्तर हज़ार थी।", "coastal town street with low houses and people seen from far, afternoon", 1, {"stamp": "70,852"}),
  ("اور پورے ضلع کی آبادی تقریباً تین لاکھ پانچ ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन तीन लाख पाँच हज़ार।", "coastal villages along a long beach, aerial", 0, {"stamp": "305,160"}),
  ("یہاں بلوچی زبان بولی جاتی ہے، اور لوگوں کی بڑی تعداد مچھلی کے کاروبار سے جڑی ہے۔", "यहाँ बलूची ज़बान बोली जाती है, और लोगों की बड़ी तादाद मछली के कारोबार से जुड़ी है।", "fishermen seen from far pulling nets on a beach at sunrise", 1, {}),
  ("صبح سویرے لکڑی کی رنگین کشتیاں سمندر میں جاتی ہیں، اور دوپہر کو مچھلی سے بھری واپس آتی ہیں۔", "सुबह सवेरे लकड़ी की रंगीन कश्तियाँ समुंदर में जाती हैं, और दोपहर को मछली से भरी वापस आती हैं।", "colorful wooden fishing boats returning to harbor with catch, sunny", 0, {}),
  ("ساحل پر مچھلی کی نیلامی ہوتی ہے، اور یہیں سے مچھلی کراچی اور دوسرے شہروں کو جاتی ہے۔", "साहिल पर मछली की नीलामी होती है, और यहीं से मछली कराची और दूसरे शहरों को जाती है।", "fish auction on a beach with crates of fish, people seen from far", 1, {}),
 ]),
 ("عمان سے پاکستان تک", "epic", [
  ("اٹھارہویں صدی کے آخر سے گوادر سلطنت عمان کا حصہ رہا۔", "अठारहवीं सदी के आख़िर से ग्वादर सल्तनत ए ओमान का हिस्सा रहा।", "old arab fort by the sea with a flag, painting style", 0, {"label": "سلطنت عمان"}),
  ("کہا جاتا ہے کہ قلات کے خان نے یہ علاقہ عمان کے ایک شہزادے کو دیا تھا، اور پھر یہ عمان کے پاس ہی رہ گیا۔", "कहा जाता है कि क़लात के ख़ान ने यह इलाक़ा ओमान के एक शहज़ादे को दिया था, और फिर यह ओमान के पास ही रह गया।", "old fort on a cliff overlooking the sea, painting style", 0, {}),
  ("پاکستان بننے کے بعد بھی یہ عمان کا ایک ٹکڑا تھا، جو پاکستان کے ساحل پر واقع تھا۔", "पाकिस्तान बनने के बाद भी यह ओमान का एक टुकड़ा था, जो पाकिस्तान के साहिल पर वाक़े था।", "MAP", 0, {}),
  ("پھر آٹھ ستمبر انیس سو اٹھاون کو پاکستان نے گوادر عمان کے سلطان سے خرید لیا۔", "फिर आठ सितंबर उन्नीस सौ अट्ठावन को पाकिस्तान ने ग्वादर ओमान के सुल्तान से ख़रीद लिया।", "signing of an agreement, hands and pen on paper, sepia", 1, {"stamp": "08.09.1958", "hit": True}),
  ("اس وقت عمان کے سلطان سعید بن تیمور تھے۔", "उस वक़्त ओमान के सुल्तान सईद बिन तैमूर थे।", "old palace by the sea in an arab city, sepia painting style", 0, {}),
  ("ایک ذریعے کے مطابق باقاعدہ حوالگی آٹھ دسمبر انیس سو اٹھاون کو ہوئی۔", "एक ज़रिये के मुताबिक़ बाक़ायदा हवालगी आठ दिसंबर उन्नीस सौ अट्ठावन को हुई।", "flag being raised on a coastal building, sepia", 0, {"stamp": "08.12.1958"}),
  ("قیمت کے بارے میں ذرائع میں فرق ہے، مگر زیادہ تر کے مطابق یہ تقریباً تیس لاکھ پاؤنڈ تھی۔", "क़ीमत के बारे में ज़राए में फ़र्क़ है, मगर ज़्यादा तर के मुताबिक़ यह तक़रीबन तीस लाख पाउंड थी।", "stack of old banknotes and coins on a table, close up", 0, {"stamp": "~£3 million"}),
  ("اس سودے میں برطانیہ نے بھی بات چیت کرانے میں مدد کی۔", "इस सौदे में बर्तानिया ने भी बात चीत कराने में मदद की।", "diplomats seen from far at a long table, sepia painting style", 1, {}),
  ("آج بھی گوادر کی گلیوں میں عمانی دور کی کچھ نشانیاں اور عرب اثر نظر آتا ہے۔", "आज भी ग्वादर की गलियों में ओमानी दौर की कुछ निशानियाँ और अरब असर नज़र आता है।", "old whitewashed building with carved wooden door in a narrow street", 0, {}),
 ]),
 ("گہرے پانی کی بندرگاہ", "modern", [
  ("گوادر کی سب سے بڑی پہچان اس کی بندرگاہ ہے۔", "ग्वादर की सबसे बड़ी पहचान इसकी बंदरगाह है।", "modern port berths with cranes on a sunny coast, aerial", 0, {"label": "Gwadar Port", "hit": True}),
  ("بندرگاہ کا پہلا مرحلہ دسمبر دو ہزار چھ میں مکمل ہوا، اور بیس مارچ دو ہزار سات کو اس کا افتتاح ہوا۔", "बंदरगाह का पहला मरहला दिसंबर दो हज़ार छह में मुकम्मल हुआ, और बीस मार्च दो हज़ार सात को इसका इफ़्तिताह हुआ।", "ribbon cutting ceremony at a port, people seen from far", 1, {"stamp": "20.03.2007"}),
  ("یہ گہرے پانی کی بندرگاہ ہے، یعنی یہاں بڑے بڑے جہاز آ سکتے ہیں۔", "यह गहरे पानी की बंदरगाह है, यानी यहाँ बड़े बड़े जहाज़ आ सकते हैं।", "large cargo ship approaching a port, wide shot", 0, {}),
  ("گوادر کی جگہ بہت اہم سمجھی جاتی ہے، کیونکہ یہ خلیج فارس کے دہانے کے قریب ہے، جہاں سے دنیا کا بہت سا تیل گزرتا ہے۔", "ग्वादर की जगह बहुत अहम समझी जाती है, क्योंकि यह ख़लीज ए फ़ारस के दहाने के क़रीब है, जहाँ से दुनिया का बहुत सा तेल गुज़रता है।", "MAP", 0, {}),
  ("بعد میں یہ پاکستان چین اقتصادی راہداری، یعنی سی پیک، کا مرکز بن گئی۔", "बाद में यह पाकिस्तान चीन इक़्तिसादी राहदारी, यानी सी पैक, का मरकज़ बन गई।", "MAP", 0, {"label": "CPEC"}),
  ("شہر میں نئی سڑکیں، ایک نیا ہوائی اڈہ اور کئی نئے منصوبے بنے۔", "शहर में नई सड़कें, एक नया हवाई अड्डा और कई नए मंसूबे बने।", "new coastal highway along cliffs and sea, aerial", 0, {}),
  ("مگر مقامی لوگ آج بھی پانی، بجلی اور روزگار جیسے بنیادی مسائل کی بات کرتے ہیں۔", "मगर मक़ामी लोग आज भी पानी, बिजली और रोज़गार जैसे बुनियादी मसाइल की बात करते हैं।", "water tanker in a dusty street with people seen from far waiting, afternoon", 1, {}),
 ]),
 ("استولا جزیرہ", "warm", [
  ("گوادر ضلع کے سمندر میں پاکستان کا سب سے بڑا جزیرہ ہے۔ استولا۔", "ग्वादर ज़िले के समुंदर में पाकिस्तान का सबसे बड़ा जज़ीरा है। अस्तोला।", "rocky island with cliffs in a blue sea, aerial", 0, {"label": "استولا", "hit": True}),
  ("یہ ساحل سے تقریباً پچیس کلومیٹر دور ہے، اور اس کا رقبہ تقریباً چھ اعشاریہ سات مربع کلومیٹر ہے۔", "यह साहिल से तक़रीबन पच्चीस किलोमीटर दूर है, और इसका रक़बा तक़रीबन छह दशमलव सात मुरब्बा किलोमीटर है।", "MAP", 0, {"stamp": "~25 km · 6.7 km²"}),
  ("پندرہ جون دو ہزار سترہ کو اسے پاکستان کا پہلا سمندری محفوظ علاقہ قرار دیا گیا۔", "पंद्रह जून दो हज़ार सत्रह को इसे पाकिस्तान का पहला समुंदरी महफ़ूज़ इलाक़ा क़रार दिया गया।", "clear water over coral and rocks near an island, underwater view", 0, {"stamp": "15.06.2017"}),
  ("اس کے ساحلوں پر سبز کچھوے اور ہاکس بل کچھوے انڈے دیتے ہیں، جو دونوں خطرے میں ہیں۔", "इसके साहिलों पर सब्ज़ कछुए और हॉक्सबिल कछुए अंडे देते हैं, जो दोनों ख़तरे में हैं।", "green sea turtle crawling on a sandy beach at dawn", 0, {}),
  ("یہاں بہت سے مہاجر پرندے بھی آتے ہیں۔", "यहाँ बहुत से मुहाजिर परिंदे भी आते हैं।", "flock of seabirds over a rocky island cliff, sunset", 0, {}),
  ("جزیرے پر کوئی مستقل آبادی نہیں، اور یہاں صرف کشتی کے ذریعے پہنچا جا سکتا ہے۔", "जज़ीरे पर कोई मुस्तक़िल आबादी नहीं, और यहाँ सिर्फ़ कश्ती के ज़रिये पहुँचा जा सकता है।", "small boat approaching a rocky island over blue water", 0, {}),
 ]),
 ("خدا حافظ گوادر", "emotional", [
  ("ایک شہر جو کبھی عمان کا تھا، جسے پاکستان نے خریدا، اور جو آج ایک بڑی بندرگاہ کے سہارے نئے کل کا خواب دیکھ رہا ہے۔", "एक शहर जो कभी ओमान का था, जिसे पाकिस्तान ने ख़रीदा, और जो आज एक बड़ी बंदरगाह के सहारे नए कल का ख़्वाब देख रहा है।", "sunset over the sea with fishing boats and port cranes", 0, {}),
  ("یہ تھا گوادر۔", "यह था ग्वादर।", "coastal town at dusk with waves, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "coastal highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gwadar (2023 city: 70,852)", "https://en.wikipedia.org/wiki/Gwadar"),
 ("CityPopulation.de, Gwadar District (2023: 305,160)", "https://www.citypopulation.de/en/pakistan/balochistan/admin/206__gwadar"),
 ("Wikipedia, Gwadar Purchase (8 September 1958)", "https://en.wikipedia.org/wiki/Gwadar_Purchase"),
 ("Qatar Digital Library, Gwadar: the Omani enclave in Pakistan", "https://www.qdl.qa/node/9334"),
 ("Arab News, Arab legacy lingers as Gwadar grows into port city", "https://www.arabnews.com/node/1489371"),
 ("Wikipedia, Gwadar Port (inaugurated 20 March 2007)", "https://en.wikipedia.org/wiki/Gwadar_Port"),
 ("Dawn, Development: the centrepiece of the future", "https://www.dawn.com/news/1829890"),
 ("Dawn, Astola island declared country's first marine protected area", "https://www.dawn.com/news/1339850"),
 ("Wikipedia, Astola Island", "https://en.wikipedia.org/wiki/Astola_Island"),
 ("IUCN, Astola Island as a Marine Protected Area", "https://iucn.org/node/15347"),
]

build({"title": "Gwadar ki Sair: Khareeda Hua Shehar | گوادر کی سیر: خریدا ہوا شہر",
       "title_ur": "گوادر کی سیر: خریدا ہوا شہر", "thumb_ur": "گوادر: ۱۹۵۸ میں خریدا گیا", "place": "Gwadar, Pakistan"},
      ['25.12,62.32', 'گوادر', 'PAK', 'تربت@26.00,63.05', 'کراچی@24.86,67.01', 'استولا@25.12,63.85'],
      chapters, sources, 'gwadar.json')
