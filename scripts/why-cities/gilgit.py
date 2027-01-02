from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑوں کے بیچ", "mystery", [
  ("چاروں طرف اونچے پہاڑ ہیں، جن کی چوٹیوں پر برف چمک رہی ہے۔", "चारों तरफ़ ऊँचे पहाड़ हैं, जिनकी चोटियों पर बर्फ़ चमक रही है।", "snow capped mountain peaks around a green valley, morning light, wide shot", 0, S),
  ("نیچے ایک تیز دریا بہتا ہے، اور اس کے کنارے ایک شہر آباد ہے۔", "नीचे एक तेज़ दरिया बहता है, और उसके किनारे एक शहर आबाद है।", "fast turquoise river running through a mountain town, aerial", 0, {}),
  ("اسی شہر کے پاس دنیا کے سب سے پرانے ہاتھ سے لکھے بدھ مسودوں میں سے کچھ ملے تھے۔", "इसी शहर के पास दुनिया के सबसे पुराने हाथ से लिखे बुद्ध मसव्वदों में से कुछ मिले थे।", "ancient birch bark manuscript pages with faded script, close up, soft light", 0, {"hit": True}),
  ("آج ہم چلیں گے گلگت کی سیر پر۔", "आज हम चलेंगे गिलगित की सैर पर।", "aerial view of a mountain town in a valley with poplar trees, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("گلگت، گلگت بلتستان کا دارالحکومت ہے، پاکستان کے بالکل شمال میں۔", "गिलगित, गिलगित बल्तिस्तान का दारुल हुकूमत है, पाकिस्तान के बिल्कुल उत्तर में।", "MAP", 0, {}),
  ("یہ دریائے گلگت کے کنارے ہے، اور اس کے پاس ہی ہنزہ کا دریا آ کر ملتا ہے۔", "यह दरियाए गिलगित के किनारे है, और इसके पास ही हुंज़ा का दरिया आ कर मिलता है।", "MAP", 0, {"label": "دریائے گلگت"}),
  ("گلگت کے جنوب میں ایک ایسی جگہ ہے جہاں دنیا کے تین بڑے پہاڑی سلسلے ملتے ہیں۔ ہمالیہ، قراقرم اور ہندوکش۔", "गिलगित के दक्षिण में एक ऐसी जगह है जहाँ दुनिया के तीन बड़े पहाड़ी सिलसिले मिलते हैं। हिमालया, क़राक़ुरम और हिंदूकुश।", "viewpoint with a sign overlooking a river confluence and three mountain ranges", 0, {"label": "3 پہاڑی سلسلے", "hit": True}),
  ("وہیں دریائے گلگت دریائے سندھ میں جا ملتا ہے۔", "वहीं दरियाए गिलगित दरियाए सिंध में जा मिलता है।", "two rivers of different colors meeting in a rocky gorge, aerial", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں پورے گلگت بلتستان کی آبادی تقریباً چودہ لاکھ نوے ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में पूरे गिलगित बल्तिस्तान की आबादी तक़रीबन चौदह लाख नब्बे हज़ार थी।", "mountain village with stone houses and terraced fields, morning", 0, {"stamp": "~1.49M"}),
  ("ایک اندازے کے مطابق گلگت شہر میں تقریباً دو لاکھ لوگ رہتے ہیں۔", "एक अंदाज़े के मुताबिक़ गिलगित शहर में तक़रीबन दो लाख लोग रहते हैं।", "busy mountain town bazaar with jeeps and shops, people seen from far", 1, {"stamp": "~200,000"}),
  ("یہاں شینا زبان سب سے زیادہ بولی جاتی ہے، اور اردو بھی سب سمجھتے ہیں۔", "यहाँ शीना ज़बान सबसे ज़्यादा बोली जाती है, और उर्दू भी सब समझते हैं।", "men seen from far in woolen caps talking at a tea shop, mountains behind", 1, {}),
  ("اسلام آباد سے یہاں جہاز بھی آتا ہے، مگر پہاڑوں کی وجہ سے پرواز صرف صاف موسم میں ہی ہو پاتی ہے۔", "इस्लामाबाद से यहाँ जहाज़ भी आता है, मगर पहाड़ों की वजह से परवाज़ सिर्फ़ साफ़ मौसम में ही हो पाती है।", "small passenger plane flying between snowy mountain peaks, clear sky", 0, {}),
 ]),
 ("بدھ مت کا مرکز", "mystery", [
  ("آثار بتاتے ہیں کہ تیسری سے گیارہویں صدی تک گلگت بدھ مت کا ایک بڑا مرکز تھا۔", "आसार बताते हैं कि तीसरी से ग्यारहवीं सदी तक गिलगित बुद्ध मत का एक बड़ा मरकज़ था।", "ruins of a small stupa on a mountain slope, soft morning light", 0, {"stamp": "3rd–11th c."}),
  ("انیس سو اکتیس میں نپور گاؤں کے پاس ایک پرانے سٹوپے سے مسودوں کا ایک ذخیرہ ملا۔", "उन्नीस सौ इकत्तीस में नपूर गाँव के पास एक पुराने स्तूपे से मसव्वदों का एक ज़ख़ीरा मिला।", "villagers seen from far digging at an old mound in the mountains, sepia look", 1, {"stamp": "1931", "hit": True}),
  ("یہ مسودے برچ کے درخت کی چھال پر لکھے گئے تھے۔", "यह मसव्वदे बर्च के दरख़्त की छाल पर लिखे गए थे।", "birch tree bark peeling, close up, soft light", 0, {}),
  ("انہیں گلگت کے مسودے کہا جاتا ہے، اور یہ دنیا کے سب سے پرانے بدھ مسودوں میں شمار ہوتے ہیں۔", "इन्हें गिलगित के मसव्वदे कहा जाता है, और यह दुनिया के सबसे पुराने बुद्ध मसव्वदों में शुमार होते हैं।", "museum case with fragile ancient manuscript leaves, dim light", 0, {"label": "Gilgit Manuscripts"}),
  ("یونیسکو نے انہیں دنیا کی یادداشت کے رجسٹر میں شامل کیا ہے۔", "यूनेस्को ने इन्हें दुनिया की यादाश्त के रजिस्टर में शामिल किया है।", "old library archive with manuscript boxes, warm light", 0, {"label": "UNESCO Memory of the World"}),
  ("یہ مسودے آج دنیا کے مختلف کتب خانوں اور میوزیموں میں محفوظ ہیں، اور محقق ان پر آج بھی کام کر رہے ہیں۔", "यह मसव्वदे आज दुनिया के मुख़्तलिफ़ कुतुब ख़ानों और म्यूज़ियमों में महफ़ूज़ हैं, और मुहक़्क़िक़ इन पर आज भी काम कर रहे हैं।", "researcher's hands with gloves turning a fragile manuscript page", 1, {}),
 ]),
 ("کارگاہ کا بدھ", "warm", [
  ("گلگت سے تقریباً دس کلومیٹر مغرب میں، کارگاہ نالے کے پاس ایک چٹان پر ایک بڑی شکل کندہ ہے۔", "गिलगित से तक़रीबन दस किलोमीटर मग़रिब में, कारगाह नाले के पास एक चट्टान पर एक बड़ी शक्ल कुंदा है।", "large carved standing figure on a high cliff face above a stream, morning light", 0, {"label": "کارگاہ بدھ", "stamp": "~10 km"}),
  ("مؤرخین اسے ساتویں صدی کا بتاتے ہیں۔", "मुअर्रिख़ीन इसे सातवीं सदी का बताते हैं।", "close up of weathered rock carving with sunlight, side light", 0, {"stamp": "7th c."}),
  ("یہ چٹان کافی اونچی جگہ پر ہے، اس لیے صدیوں سے یہ شکل ہوا اور بارش کے باوجود کھڑی ہے۔", "यह चट्टान काफ़ी ऊँची जगह पर है, इसलिए सदियों से यह शक्ल हवा और बारिश के बावजूद खड़ी है।", "cliff with carving above a rushing mountain stream, wide shot", 0, {"hit": True}),
  ("مقامی لوگ اسے یشنی کہتے تھے، اور اس کے بارے میں کئی لوک کہانیاں مشہور ہیں۔", "मक़ामी लोग इसे यशनी कहते थे, और इसके बारे में कई लोक कहानियाँ मशहूर हैं।", "old village elder seen from behind telling a story by a fire at night", 1, {}),
  ("ایک رپورٹ کے مطابق اس جگہ کو حکومت کی زیادہ توجہ کی ضرورت ہے، تاکہ یہ خزانہ محفوظ رہے۔", "एक रिपोर्ट के मुताबिक़ इस जगह को हुकूमत की ज़्यादा तवज्जो की ज़रूरत है, ताकि यह ख़ज़ाना महफ़ूज़ रहे।", "rock carving with graffiti and erosion marks, close up, grey light", 0, {}),
 ]),
 ("یکم نومبر", "epic", [
  ("انیس سو سینتالیس میں جب برصغیر تقسیم ہوا، تو گلگت کشمیر کے مہاراجہ کے کنٹرول میں تھا۔", "उन्नीस सौ सैंतालीस में जब बर्रे सग़ीर तक़सीम हुआ, तो गिलगित कश्मीर के महाराजा के कंट्रोल में था।", "MAP", 0, {"stamp": "1947"}),
  ("گلگت کے لوگ مہاراجہ کے بھارت سے الحاق کے حق میں نہیں تھے۔", "गिलगित के लोग महाराजा के भारत से इल्हाक़ के हक़ में नहीं थे।", "crowd seen from far gathering in a mountain town square, painting style", 1, {}),
  ("یکم نومبر انیس سو سینتالیس کو گلگت سکاؤٹس نے بغاوت کی، اور مہاراجہ کے گورنر کو ہٹا دیا۔", "पहली नवंबर उन्नीस सौ सैंतालीस को गिलगित स्काउट्स ने बग़ावत की, और महाराजा के गवर्नर को हटा दिया।", "soldiers seen from far raising a flag on a hill above a valley, dramatic sky", 1, {"stamp": "1 Nov 1947", "hit": True}),
  ("اس کے بعد یہ علاقہ پاکستان کا حصہ بن گیا۔", "इसके बाद यह इलाक़ा पाकिस्तान का हिस्सा बन गया।", "green and white flag waving against snowy mountains", 0, {}),
  ("آج بھی ہر سال یکم نومبر کو گلگت بلتستان میں یوم آزادی منایا جاتا ہے۔", "आज भी हर साल पहली नवंबर को गिलगित बल्तिस्तान में यौम ए आज़ादी मनाया जाता है।", "parade with flags in a mountain town, people seen from far, sunny", 1, {}),
 ]),
 ("شاہراہ قراقرم", "upbeat", [
  ("گلگت سے ایک مشہور سڑک گزرتی ہے، شاہراہ قراقرم۔", "गिलगित से एक मशहूर सड़क गुज़रती है, शाहराह ए क़राक़ुरम।", "winding mountain highway along a river gorge, aerial, dramatic", 0, {"label": "KKH"}),
  ("اسے پاکستان اور چین نے مل کر بنایا، اور یہ انیس سو اٹھہتر میں عام لوگوں کے لیے کھولی گئی۔", "इसे पाकिस्तान और चीन ने मिल कर बनाया, और यह उन्नीस सौ अठहत्तर में आम लोगों के लिए खोली गई।", "MAP", 0, {"stamp": "1978"}),
  ("چین میں اسے دوستی کی شاہراہ بھی کہا جاتا ہے۔", "चीन में इसे दोस्ती की शाहराह भी कहा जाता है।", "trucks decorated with colorful art driving on a mountain road", 0, {}),
  ("یہ سڑک گلگت سے ہنزہ اور نگر کی وادیوں سے ہوتی ہوئی چین کی سرحد تک جاتی ہے۔", "यह सड़क गिलगित से हुंज़ा और नगर की वादियों से होती हुई चीन की सरहद तक जाती है।", "road through a green valley with apricot trees and peaks, spring", 0, {"hit": True}),
  ("راستے میں نانگا پربت اور راکاپوشی جیسی اونچی چوٹیاں نظر آتی ہیں۔", "रास्ते में नांगा पर्बत और राकापोशी जैसी ऊँची चोटियाँ नज़र आती हैं।", "massive snow covered peak rising above a valley road, morning light", 0, {}),
  ("اسے دنیا کی سب سے اونچی پکی سڑکوں میں گنا جاتا ہے، اور اس کے بننے میں بہت سے مزدوروں نے جان دی۔", "इसे दुनिया की सबसे ऊँची पक्की सड़कों में गिना जाता है, और इसके बनने में बहुत से मज़दूरों ने जान दी।", "memorial stone by a mountain road with flowers, quiet", 0, {}),
  ("آج یہ سڑک چین پاکستان اقتصادی راہداری کا بھی حصہ ہے، اور اس پر ٹرکوں کی آمد و رفت بڑھ گئی ہے۔", "आज यह सड़क चीन पाकिस्तान इक़्तिसादी राहदारी का भी हिस्सा है, और इस पर ट्रकों की आमद ओ रफ़्त बढ़ गई है।", "line of cargo trucks on a mountain highway, dust, afternoon", 0, {}),
 ]),
 ("پہاڑی ذائقے", "warm", [
  ("گلگت اور آس پاس کی وادیوں میں خوبانی، چیری اور سیب کے باغ ہیں۔", "गिलगित और आस पास की वादियों में ख़ूबानी, चेरी और सेब के बाग़ हैं।", "apricot trees full of orange fruit in a mountain orchard, summer", 0, {"hit": True}),
  ("گرمیوں میں گھروں کی چھتوں پر خوبانیاں سوکھنے کے لیے رکھی جاتی ہیں، تاکہ سردیوں میں کھائی جا سکیں۔", "गर्मियों में घरों की छतों पर ख़ूबानियाँ सूखने के लिए रखी जाती हैं, ताकि सर्दियों में खाई जा सकें।", "apricots drying on a flat rooftop in the sun, close up", 0, {}),
  ("سردیوں میں یہاں سخت سردی ہوتی ہے، اور لوگ گرم چائے اور مقامی روٹیوں سے دن گزارتے ہیں۔", "सर्दियों में यहाँ सख़्त सर्दी होती है, और लोग गर्म चाय और मक़ामी रोटियों से दिन गुज़ारते हैं।", "steaming cup of tea and flat bread on a wooden table, winter light", 0, {}),
 ]),
 ("پولو کا شہر", "festive", [
  ("گلگت کی ایک بڑی پہچان ہے، پولو۔", "गिलगित की एक बड़ी पहचान है, पोलो।", "horses galloping on a dusty polo ground with mountains behind", 0, {"label": "پولو", "hit": True}),
  ("یہاں پولو پرانے پہاڑی انداز میں کھیلا جاتا ہے، جس میں قاعدے کم اور جوش بہت زیادہ ہوتا ہے۔", "यहाँ पोलो पुराने पहाड़ी अंदाज़ में खेला जाता है, जिसमें क़ायदे कम और जोश बहुत ज़्यादा होता है।", "riders seen from far chasing a ball on horses, dust, action", 1, {}),
  ("میچ کے ساتھ ڈھول اور شہنائی بجتی ہے، اور پورا شہر دیکھنے آتا ہے۔", "मैच के साथ ढोल और शहनाई बजती है, और पूरा शहर देखने आता है।", "drummers seen from far at the edge of a polo field, crowd in stands", 1, {}),
  ("ہر سال شندور کے میدان میں گلگت اور چترال کی ٹیموں کے بیچ مشہور مقابلہ ہوتا ہے۔", "हर साल शंदूर के मैदान में गिलगित और चित्राल की टीमों के बीच मशहूर मुक़ाबला होता है।", "high altitude polo ground by a lake surrounded by mountains, summer", 0, {"label": "شندور"}),
  ("شندور کا میدان تقریباً بارہ ہزار فٹ کی اونچائی پر ہے، اور اسے دنیا کا سب سے اونچا پولو گراؤنڈ کہا جاتا ہے۔", "शंदूर का मैदान तक़रीबन बारह हज़ार फ़ुट की ऊँचाई पर है, और इसे दुनिया का सबसे ऊँचा पोलो ग्राउंड कहा जाता है।", "polo ground on a high plateau with clouds close above, wide shot", 0, {"stamp": "~12,000 ft"}),
 ]),
 ("خدا حافظ گلگت", "emotional", [
  ("ایک شہر جہاں پرانے مسودے ملے، جہاں لوگوں نے اپنی آزادی خود لی، اور جہاں سے دنیا کی بلند سڑک گزرتی ہے۔", "एक शहर जहाँ पुराने मसव्वदे मिले, जहाँ लोगों ने अपनी आज़ादी ख़ुद ली, और जहाँ से दुनिया की बुलंद सड़क गुज़रती है।", "mountain town at sunset with peaks glowing pink", 0, {}),
  ("یہ تھا گلگت۔", "यह था गिलगित।", "river and town lights at dusk under snowy peaks, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gilgit", "https://en.wikipedia.org/wiki/Gilgit"),
 ("Wikipedia, History of Gilgit-Baltistan (Buddhist centre; 1 Nov 1947)", "https://en.wikipedia.org/wiki/History_of_Gilgit-Baltistan"),
 ("Wikipedia, Gilgit manuscripts (1931; UNESCO Memory of the World)", "https://en.wikipedia.org/wiki/Gilgit_manuscripts"),
 ("Daily Times, The mystery of Gilgit manuscripts", "https://dailytimes.com.pk/274472/the-mystery-of-gilgit-manuscripts/"),
 ("Wikipedia, Kargah Buddha (7th century)", "https://en.wikipedia.org/wiki/Kargah_Buddha"),
 ("Tricycle, Kargah Buddha, Pakistan", "https://tricycle.org/magazine/kargah-buddha-pakistan/"),
 ("Dawn, Buddhist treasure in Gilgit cries out for govt's attention", "https://www.dawn.com/news/1492753"),
 ("Wikipedia, Karakoram Highway (opened 1978)", "https://en.wikipedia.org/wiki/Karakoram_Highway"),
 ("Wikipedia, Tourism in Gilgit-Baltistan", "https://en.wikipedia.org/wiki/Tourism_in_Gilgit-Baltistan"),
 ("Wikipedia, Shandur Polo Festival", "https://en.wikipedia.org/wiki/Shandur_Polo_Festival"),
]

build({"title": "Gilgit ki Sair: Paharon ka Darwaza | گلگت کی سیر: پہاڑوں کا دروازہ",
       "title_ur": "گلگت کی سیر: پہاڑوں کا دروازہ", "thumb_ur": "گلگت: پرانے مسودے", "place": "Gilgit, Pakistan"},
      ['35.92,74.31', 'گلگت', 'PAK', 'ہنزہ@36.32,74.65', 'سکردو@35.30,75.63', 'اسلام آباد@33.70,73.06'],
      chapters, sources, 'gilgit.json')
