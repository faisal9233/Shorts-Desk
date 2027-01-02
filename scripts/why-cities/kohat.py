from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑ کے اندر سے", "mystery", [
  ("ایک پہاڑ کھڑا ہے، اور اس کے اندر سے ایک لمبی سرنگ گزرتی ہے۔", "एक पहाड़ खड़ा है, और उसके अंदर से एक लंबी सुरंग गुज़रती है।", "highway tunnel entrance cut into a rocky brown mountain, trucks entering, morning light", 0, S),
  ("پہلے یہاں سے گزرنے کے لیے ایک تنگ پہاڑی درہ پار کرنا پڑتا تھا، جو صدیوں سے مسافروں اور فوجوں کا راستہ رہا۔", "पहले यहाँ से गुज़रने के लिए एक तंग पहाड़ी दर्रा पार करना पड़ता था, जो सदियों से मुसाफ़िरों और फ़ौजों का रास्ता रहा।", "narrow winding mountain pass road with steep rocky sides, aerial, dramatic", 0, {"hit": True}),
  ("اور درے کے نیچے، سبز وادی میں امرود کے باغ ہیں، جن کی خوشبو دور تک جاتی ہے۔", "और दर्रे के नीचे, सब्ज़ वादी में अमरूद के बाग़ हैं, जिनकी ख़ुशबू दूर तक जाती है।", "guava orchard with green fruits on branches in a valley, soft morning light", 0, {}),
  ("آج ہم چلیں گے کوہاٹ کی سیر پر۔", "आज हम चलेंगे कोहाट की सैर पर।", "aerial view of a town in a valley surrounded by brown hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کوہاٹ خیبر پختونخوا میں، پشاور سے جنوب کی طرف ہے۔", "कोहाट ख़ैबर पख़्तूनख़्वा में, पेशावर से दक्षिण की तरफ़ है।", "MAP", 0, {}),
  ("یہ کوہاٹ ڈویژن کا صدر مقام ہے، اور یہاں ایک بڑی چھاؤنی بھی ہے۔", "यह कोहाट डिवीज़न का सदर मक़ाम है, और यहाँ एक बड़ी छावनी भी है।", "MAP", 0, {"label": "کوہاٹ"}),
  ("اس ڈویژن میں کوہاٹ کے ساتھ ہنگو، کرک، کرم اور اورکزئی کے اضلاع بھی آتے ہیں۔", "इस डिवीज़न में कोहाट के साथ हंगू, करक, कुर्रम और औरकज़ई के ज़िले भी आते हैं।", "MAP", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ انتیس ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख उनतीस हज़ार थी।", "busy bazaar street in a frontier town with shops and people seen from far", 1, {"stamp": "228,779"}),
  ("اور دو ہزار تئیس میں پورے ضلع کی آبادی تقریباً بارہ لاکھ پینتیس ہزار گنی گئی۔", "और दो हज़ार तेईस में पूरे ज़िले की आबादी तक़रीबन बारह लाख पैंतीस हज़ार गिनी गई।", "village houses on a hillside with terraced fields, afternoon", 0, {"stamp": "1,234,661"}),
  ("ان میں سے تقریباً بائیس فیصد لوگ شہروں میں رہتے ہیں، باقی گاؤں اور پہاڑی بستیوں میں۔", "इनमें से तक़रीबन बाईस फ़ीसद लोग शहरों में रहते हैं, बाक़ी गाँव और पहाड़ी बस्तियों में।", "mud houses of a mountain village with smoke from chimneys, morning", 0, {"stamp": "22.6%"}),
  ("یہاں زیادہ تر لوگ پشتو بولتے ہیں، اور شہر کے چاروں طرف بھورے پہاڑ ہیں۔", "यहाँ ज़्यादा तर लोग पश्तो बोलते हैं, और शहर के चारों तरफ़ भूरे पहाड़ हैं।", "brown barren hills around a green valley at sunset, wide shot", 0, {}),
 ]),
 ("پرانی کہانیاں", "epic", [
  ("کوہاٹ کی پرانی تاریخ کے بارے میں بہت کم معلوم ہے۔", "कोहाट की पुरानी तारीख़ के बारे में बहुत कम मालूम है।", "old dusty map of the frontier region on a wooden table, candle light", 0, {}),
  ("ایک مقامی روایت کہتی ہے کہ اس شہر کو راجہ کوہاٹ نام کے ایک بدھ بادشاہ نے بسایا تھا، اور اسی کے نام پر یہ کوہاٹ کہلایا۔", "एक मक़ामी रिवायत कहती है कि इस शहर को राजा कोहाट नाम के एक बुद्ध बादशाह ने बसाया था, और उसी के नाम पर यह कोहाट कहलाया।", "ancient king seen from far behind on a hill overlooking a valley, painting style", 1, {"label": "راجہ کوہاٹ", "hit": True}),
  ("مگر اس روایت کا کوئی پکا ثبوت نہیں ملا۔", "मगर इस रिवायत का कोई पक्का सुबूत नहीं मिला।", "faded ruins of stone walls on a hilltop, misty morning", 0, {}),
  ("سولہویں صدی کے شروع سے یہاں کی تاریخ تین بڑے قبیلوں کے گرد گھومتی ہے۔ بنگش، بنوری اور آفریدی۔", "सोलहवीं सदी के शुरू से यहाँ की तारीख़ तीन बड़े क़बीलों के गिर्द घूमती है। बंगश, बनूरी और आफ़रीदी।", "tribal elders seen from far sitting in a circle under a large tree, painting style", 1, {}),
  ("یہ قبیلے اپنی بہادری اور مہمان نوازی کے لیے مشہور تھے۔", "यह क़बीले अपनी बहादुरी और मेहमान नवाज़ी के लिए मशहूर थे।", "traditional hujra guest house with charpais and tea, warm evening light", 0, {}),
  ("آج بھی یہاں حجرے کی روایت زندہ ہے، جہاں گاؤں کے لوگ بیٹھ کر چائے پیتے اور مسئلے سلجھاتے ہیں۔", "आज भी यहाँ हुजरे की रिवायत ज़िंदा है, जहाँ गाँव के लोग बैठ कर चाय पीते और मसले सुलझाते हैं।", "men seen from far sitting on charpais in a courtyard with tea, evening", 1, {}),
 ]),
 ("کوہاٹ کا درہ", "epic", [
  ("کوہاٹ اور پشاور کے بیچ ایک پہاڑی راستہ ہے، کوہاٹ کا درہ۔", "कोहाट और पेशावर के बीच एक पहाड़ी रास्ता है, कोहाट का दर्रा।", "MAP", 0, {"label": "کوہاٹ درہ"}),
  ("انیسویں صدی میں انگریز اس علاقے میں آئے، اور یہاں قبیلوں سے کئی بار جھڑپیں ہوئیں۔", "उन्नीसवीं सदी में अंग्रेज़ इस इलाक़े में आए, और यहाँ क़बीलों से कई बार झड़पें हुईं।", "painting style of colonial soldiers on a rocky mountain path with smoke, dramatic", 1, {}),
  ("اٹھارہ سو پچاس میں انگریز فوج نے سر کولن کیمبل کی قیادت میں اس درے میں کارروائی کی۔", "अठारह सौ पचास में अंग्रेज़ फ़ौज ने सर कॉलिन कैम्बल की क़यादत में इस दर्रे में कार्रवाई की।", "column of soldiers and mules seen from far moving through a narrow pass, painting style", 1, {"stamp": "1850"}),
  ("اس کے بعد کوہاٹ میں ایک بڑی فوجی چھاؤنی بنی، جو آج بھی موجود ہے۔", "इसके बाद कोहाट में एक बड़ी फ़ौजी छावनी बनी, जो आज भी मौजूद है।", "old colonial style cantonment buildings with tree lined roads, afternoon", 0, {}),
  ("انگریز دور میں دریائے سندھ پر خوشحال گڑھ کا پل بھی بنا، جو کوہاٹ کو پنجاب سے جوڑتا ہے۔", "अंग्रेज़ दौर में दरियाए सिंध पर ख़ुशहाल गढ़ का पुल भी बना, जो कोहाट को पंजाब से जोड़ता है।", "old iron bridge over a wide river between rocky banks, afternoon", 0, {"label": "خوشحال گڑھ"}),
  ("صدیوں تک یہ درہ سفر کا مشکل راستہ رہا۔ تنگ موڑ، اونچی چڑھائی، اور خطرناک ڈھلانیں۔", "सदियों तक यह दर्रा सफ़र का मुश्किल रास्ता रहा। तंग मोड़, ऊँची चढ़ाई, और ख़तरनाक ढलानें।", "old truck climbing a steep hairpin mountain road, dust, afternoon", 0, {"hit": True}),
 ]),
 ("دوستی کی سرنگ", "upbeat", [
  ("پھر اس مشکل کا ایک حل نکالا گیا۔ پہاڑ کے نیچے سے ایک سرنگ۔", "फिर इस मुश्किल का एक हल निकाला गया। पहाड़ के नीचे से एक सुरंग।", "inside a long lit highway tunnel with cars, symmetric view", 0, {}),
  ("انیس سو ننانوے میں اس پر کام شروع ہوا، اور جون دو ہزار تین میں یہ ٹریفک کے لیے کھول دی گئی۔", "उन्नीस सौ निन्यानवे में इस पर काम शुरू हुआ, और जून दो हज़ार तीन में यह ट्रैफ़िक के लिए खोल दी गई।", "workers seen from far with machines drilling a tunnel in a mountain, dust and lights", 1, {"stamp": "2003"}),
  ("یہ سرنگ تقریباً ایک اعشاریہ نو کلومیٹر لمبی ہے۔", "यह सुरंग तक़रीबन एक दशमलव नौ किलोमीटर लंबी है।", "MAP", 0, {"stamp": "1.89 km", "hit": True}),
  ("یہ جاپان کی مدد سے بنی، اس لیے اسے پاک جاپان دوستی سرنگ بھی کہتے ہیں۔", "यह जापान की मदद से बनी, इसलिए इसे पाक जापान दोस्ती सुरंग भी कहते हैं।", "tunnel portal with a plaque and flags, blue sky", 0, {"label": "Pak–Japan Friendship Tunnel"}),
  ("سرنگ کے اندر روشنیاں اور ہوا کا نظام لگا ہے، تاکہ گاڑیاں محفوظ طریقے سے گزر سکیں۔", "सुरंग के अंदर रोशनियाँ और हवा का निज़ाम लगा है, ताकि गाड़ियाँ महफ़ूज़ तरीक़े से गुज़र सकें।", "ventilation fans on the ceiling of a highway tunnel, lights passing", 0, {}),
  ("یہ انڈس ہائی وے کا حصہ ہے، جو کراچی کو پشاور سے دریائے سندھ کے مغربی کنارے کے ساتھ ساتھ ملاتی ہے۔", "यह इंडस हाईवे का हिस्सा है, जो कराची को पेशावर से दरियाए सिंध के मग़रिबी किनारे के साथ साथ मिलाती है।", "MAP", 0, {}),
  ("اسی سڑک پر کوہاٹ سے بنوں کی طرف جاتے ہوئے کرک کا علاقہ آتا ہے، جہاں نمک کے بڑے ذخیرے ہیں۔", "इसी सड़क पर कोहाट से बन्नूं की तरफ़ जाते हुए करक का इलाक़ा आता है, जहाँ नमक के बड़े ज़ख़ीरे हैं।", "pinkish salt rock exposed on a hillside beside a road, afternoon", 0, {}),
  ("اب جو سفر گھنٹوں میں ہوتا تھا، وہ بہت کم وقت میں ہو جاتا ہے۔", "अब जो सफ़र घंटों में होता था, वह बहुत कम वक़्त में हो जाता है।", "cars exiting a tunnel into bright sunlight with a valley view, slow motion", 0, {}),
 ]),
 ("امرود کا شہر", "warm", [
  ("کوہاٹ کی ایک اور پہچان ہے، اس کے امرود۔", "कोहाट की एक और पहचान है, इसके अमरूद।", "basket full of fresh green guavas, close up, warm light", 0, {"label": "امرود", "hit": True}),
  ("ایک سرکاری افسر کے مطابق یہاں تقریباً ساڑھے تین ہزار ایکڑ پر امرود کے باغ ہیں۔", "एक सरकारी अफ़सर के मुताबिक़ यहाँ तक़रीबन साढ़े तीन हज़ार एकड़ पर अमरूद के बाग़ हैं।", "rows of guava trees in a large orchard, aerial, morning", 0, {"stamp": "3,500 acres"}),
  ("ہنگو روڈ پر کاغذئی کے باغ سب سے مشہور ہیں۔", "हंगू रोड पर काग़ज़ई के बाग़ सबसे मशहूर हैं।", "roadside orchard with a small fruit stall by a mountain road, afternoon", 0, {}),
  ("کوہاٹ کا امرود اپنی مٹھاس اور خوشبو کی وجہ سے پسند کیا جاتا ہے۔", "कोहाट का अमरूद अपनी मिठास और ख़ुशबू की वजह से पसंद किया जाता है।", "guava sliced with chaat masala on a plate, close up", 0, {}),
  ("اور وہاں ایک نایاب گلابی رنگ کا امرود بھی ملتا ہے، جسے لال دانہ کہتے ہیں۔", "और वहाँ एक नायाब गुलाबी रंग का अमरूद भी मिलता है, जिसे लाल दाना कहते हैं।", "guava cut in half showing pink flesh, macro, soft light", 0, {"label": "لال دانہ"}),
  ("ایک تحقیق کے مطابق دو ہزار چار پانچ میں صوبے کے تقریباً ایک تہائی امرود اکیلے کوہاٹ میں اگے۔", "एक तहक़ीक़ के मुताबिक़ दो हज़ार चार पाँच में सूबे के तक़रीबन एक तिहाई अमरूद अकेले कोहाट में उगे।", "crates of guavas being loaded on a truck, workers seen from behind", 1, {"stamp": "33%"}),
  ("ایک اور تحقیق کے مطابق کوہاٹ کے امرود میں پوٹاشیم اور مینگنیز کی مقدار زیادہ پائی گئی۔", "एक और तहक़ीक़ के मुताबिक़ कोहाट के अमरूद में पोटैशियम और मैंगनीज़ की मिक़दार ज़्यादा पाई गई।", "lab table with sliced guava and test tubes, soft light", 0, {}),
  ("سردیوں میں یہاں کے امرود صوبے بھر کی منڈیوں میں جاتے ہیں۔", "सर्दियों में यहाँ के अमरूद सूबे भर की मंडियों में जाते हैं।", "fruit market with piles of guavas and buyers seen from far, morning", 1, {}),
 ]),
 ("تانڈہ ڈیم اور درہ آدم خیل", "mystery", [
  ("شہر سے تقریباً دس کلومیٹر دور تانڈہ ڈیم ہے، جو آس پاس کے کھیتوں کو پانی دیتا ہے۔", "शहर से तक़रीबन दस किलोमीटर दूर तांडा डैम है, जो आस पास के खेतों को पानी देता है।", "calm lake behind a small earth dam with hills around, sunset reflection", 0, {"label": "تانڈہ ڈیم", "stamp": "10 km"}),
  ("جھیل کے گرد پہاڑیوں کو جنگلی حیات کی محفوظ پناہ گاہ بنا دیا گیا ہے۔", "झील के गिर्द पहाड़ियों को जंगली हयात की महफ़ूज़ पनाह गाह बना दिया गया है।", "wooded hills around a lake with birds flying, morning mist", 0, {}),
  ("چھٹی کے دن لوگ یہاں پکنک منانے اور کشتی کی سیر کرنے آتے ہیں۔", "छुट्टी के दिन लोग यहाँ पिकनिक मनाने और कश्ती की सैर करने आते हैं।", "small boat on a calm lake with families seen from far on the shore", 1, {}),
  ("کوہاٹ اور پشاور کے بیچ درہ آدم خیل ہے، جو اب کوہاٹ ضلع کی ایک تحصیل ہے۔", "कोहाट और पेशावर के बीच दर्रा आदम ख़ैल है, जो अब कोहाट ज़िले की एक तहसील है।", "MAP", 0, {"label": "درہ آدم خیل"}),
  ("یہ جگہ صدی سے زیادہ عرصے سے ہاتھ سے ہتھیار بنانے والے کاریگروں کے لیے مشہور رہی ہے۔ یہ کام اٹھارہ سو ستانوے کے قریب شروع ہوا۔", "यह जगह सदी से ज़्यादा अरसे से हाथ से हथियार बनाने वाले कारीगरों के लिए मशहूर रही है। यह काम अठारह सौ सत्तानवे के क़रीब शुरू हुआ।", "small workshop with metal tools and lathes, sparks, close up of hands", 1, {"stamp": "1897"}),
  ("یہاں کے کاریگر سادہ اوزاروں سے لوہے کو کاٹ کر نئی چیزیں بنا لیتے تھے، اور ان کے ہنر کی کہانیاں دور دور تک مشہور ہوئیں۔", "यहाँ के कारीगर सादा औज़ारों से लोहे को काट कर नई चीज़ें बना लेते थे, और उनके हुनर की कहानियाँ दूर दूर तक मशहूर हुईं।", "craftsman's hands filing a metal part at a workbench, sparks, close up", 1, {}),
  ("مگر بعد کے برسوں میں حالات بدلے، اور یہ کاروبار پہلے جیسا کھلا نہیں رہا۔", "मगर बाद के बरसों में हालात बदले, और यह कारोबार पहले जैसा खुला नहीं रहा।", "quiet empty bazaar street with closed shutters, grey sky", 0, {}),
 ]),
 ("خدا حافظ کوہاٹ", "emotional", [
  ("ایک شہر جو پہاڑوں کے بیچ ہے، اور جس نے صدیوں تک مسافروں کو راستہ دیا۔", "एक शहर जो पहाड़ों के बीच है, और जिसने सदियों तक मुसाफ़िरों को रास्ता दिया।", "winding road through brown mountains at sunset, wide shot", 0, {}),
  ("جہاں پرانا درہ بھی ہے، نئی سرنگ بھی، اور میٹھے امرود بھی۔", "जहाँ पुराना दर्रा भी है, नई सुरंग भी, और मीठे अमरूद भी।", "hands holding a fresh guava with orchard behind, golden light", 1, {}),
  ("یہ تھا کوہاٹ۔", "यह था कोहाट।", "tunnel lights glowing at night with car light trails, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kohat Division", "https://en.wikipedia.org/wiki/Kohat_Division"),
 ("Research Article, Comparative analysis of guava varieties (Kohat)", "https://researcherslinks.com/current-issues/Decoding-the-Nutritional-Mystique-A-Comparative/41/1/7574"),
 ("Wikipedia, Bahadur Khel (salt deposits)", "https://en.wikipedia.org/wiki/Bahadur_Khel"),
 ("Wikipedia, Kohat (2017 city: 228,779; Raja Kohat tradition; tribes)", "https://en.wikipedia.org/wiki/Kohat"),
 ("Wikipedia, Kohat District (2023: 1,234,661)", "https://en.wikipedia.org/wiki/Kohat_District"),
 ("Wikipedia, Kohat Cantonment", "https://en.wikipedia.org/wiki/Kohat_Cantonment"),
 ("Wikipedia, Operations in the Kohat Pass (1850)", "https://en.wikipedia.org/wiki/Operations_in_the_Kohat_Pass_(1850)"),
 ("FIBIS, Kohat Pass Expedition 1850", "https://wiki.fibis.org/w/Kohat_Pass_Expedition"),
 ("Wikipedia, Kohat Tunnel (1.89 km; 1999–2003; Japan)", "https://en.wikipedia.org/wiki/Kohat_Tunnel"),
 ("Dawn, Kohat guava harvest (3,500 acres; Kaghazai; Laal Dana)", "https://www.dawn.com/news/1710994"),
 ("Sarhad Journal of Agriculture, Production constraints of guava in District Kohat", "https://sja.aup.edu.pk/sj_pdf/PRODUCTION%20CONSTRAINTS%20OF%20GUAVA%20IN%20DISTRICT%20KOHAT.pdf"),
 ("Wikipedia, Kohat Subdivision (Tanda Dam)", "https://en.wikipedia.org/wiki/Kohat_Subdivision"),
 ("Wikipedia, Darra Adam Khel (since 1897)", "https://en.wikipedia.org/wiki/Darra_Adam_Khel"),
]

build({"title": "Kohat ki Sair: Darra, Surang aur Amrood | کوہاٹ کی سیر: درہ، سرنگ اور امرود",
       "title_ur": "کوہاٹ کی سیر: درہ، سرنگ اور امرود", "thumb_ur": "کوہاٹ: پہاڑ کے اندر سرنگ", "place": "Kohat, Pakistan"},
      ['33.58,71.44', 'کوہاٹ', 'PAK', 'پشاور@34.01,71.58', 'بنوں@32.99,70.60', 'ہنگو@33.53,71.06'],
      chapters, sources, 'kohat.json')
