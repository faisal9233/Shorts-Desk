from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("میں کون ہوں؟", "mystery", [
  ("ایک شاعر نے تین سو سال پہلے ایک سوال پوچھا تھا۔ بلھیا، کی جاناں میں کون؟", "एक शायर ने तीन सौ साल पहले एक सवाल पूछा था। बुल्लेया, की जाणा मैं कौन?", "old sufi poet seen from far behind sitting under a tree at dusk, painting style", 1, S),
  ("یعنی، بلھے، میں کیا جانوں کہ میں کون ہوں؟", "यानी, बुल्ले, मैं क्या जानूँ कि मैं कौन हूँ?", "flickering oil lamp in a dark room, close up, mystical", 0, {"hit": True}),
  ("یہ سوال آج بھی پنجاب کے گیتوں میں گونجتا ہے۔ اور یہ شاعر ایک ایسے شہر میں دفن ہے، جو اپنی میتھی، اندرسوں اور سُروں کے لیے مشہور ہے۔", "यह सवाल आज भी पंजाब के गीतों में गूँजता है। और यह शायर एक ऐसे शहर में दफ़्न है, जो अपनी मेथी, अंदरसों और सुरों के लिए मशहूर है।", "dried fenugreek leaves in a basket, close up, warm light", 0, {}),
  ("آج ہم چلیں گے قصور کی سیر پر۔", "आज हम चलेंगे क़सूर की सैर पर।", "aerial view of a punjabi city with old town and green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("قصور لاہور کے جنوب میں، بھارت کی سرحد کے بالکل پاس ہے۔", "क़सूर लाहौर के दक्षिण में, भारत की सरहद के बिल्कुल पास है।", "MAP", 0, {}),
  ("لاہور سے یہاں سڑک کے راستے ایک گھنٹے کے آس پاس کا سفر ہے، اس لیے بہت سے لوگ روز لاہور کام پر جاتے ہیں۔", "लाहौर से यहाँ सड़क के रास्ते एक घंटे के आस पास का सफ़र है, इसलिए बहुत से लोग रोज़ लाहौर काम पर जाते हैं।", "highway with buses and cars between green fields, morning", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً پانچ لاکھ گیارہ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन पाँच लाख ग्यारह हज़ार थी।", "busy old bazaar with shops and people seen from far, afternoon", 1, {"stamp": "510,875"}),
  ("پاکستان کے بڑے شہروں میں اس کا نمبر تقریباً بائیسواں ہے۔", "पाकिस्तान के बड़े शहरों में इसका नंबर तक़रीबन बाईसवाँ है।", "MAP", 0, {"stamp": "#22"}),
  ("ضلع میں چونیاں، پتوکی اور کوٹ رادھا کشن جیسے قصبے بھی ہیں۔", "ज़िले में चूनियाँ, पत्तोकी और कोट राधा किशन जैसे क़स्बे भी हैं।", "MAP", 0, {}),
  ("یہاں زیادہ تر زمین کھیتی کی ہے، اور دریائے ستلج ضلع کی جنوبی سرحد کے ساتھ بہتا ہے۔", "यहाँ ज़्यादा तर ज़मीन खेती की है, और दरियाए सतलुज ज़िले की जुनूबी सरहद के साथ बहता है।", "wide river with sandy banks and green fields, aerial, morning", 0, {}),
 ]),
 ("قلعوں کا شہر", "epic", [
  ("قصور کے پرانے ہونے کی کئی کہانیاں سنائی جاتی ہیں۔", "क़सूर के पुराने होने की कई कहानियाँ सुनाई जाती हैं।", "old fortified town walls painted in miniature style, warm light", 0, {}),
  ("مگر تاریخی ریکارڈ کے مطابق یہ پندرہ سو پچیس کے قریب ایک قلعہ بند بستی کے طور پر بسا۔", "मगर तारीख़ी रिकॉर्ड के मुताबिक़ यह पंद्रह सौ पच्चीस के क़रीब एक क़िला बंद बस्ती के तौर पर बसा।", "brick fortified settlement with gates and watch towers, painting style", 0, {"stamp": "1525", "hit": True}),
  ("کہا جاتا ہے کہ قصور کا مطلب ہی ہے محل یا قلعے، کیونکہ یہاں کئی چھوٹے قلعے بنے تھے۔", "कहा जाता है कि क़सूर का मतलब ही है महल या क़िले, क्योंकि यहाँ कई छोटे क़िले बने थे।", "several small brick forts close together in an old town, aerial painting style", 0, {"label": "قصور = محل"}),
  ("یہاں پٹھان خاندان آ کر بسے، اور شہر کی تاریخ میں ان کا بڑا کردار رہا۔", "यहाँ पठान ख़ानदान आ कर बसे, और शहर की तारीख़ में उनका बड़ा किरदार रहा।", "turbaned men seen from far on horseback outside a brick fort, painting style", 1, {}),
  ("ان کے بنائے کوٹ، یعنی چھوٹی قلعہ بند بستیاں، آج بھی شہر کے کئی محلوں کے ناموں میں زندہ ہیں۔", "उनके बनाए कोट, यानी छोटी क़िला बंद बस्तियाँ, आज भी शहर के कई मोहल्लों के नामों में ज़िंदा हैं।", "old narrow lane with a brick arch gateway, afternoon light", 0, {}),
  ("سترہ سو چورانوے میں دو پٹھان بھائیوں نے سکھوں کو قصور سے نکالا، اور اٹھارہ سو سات تک یہاں حکومت کی۔", "सत्रह सौ चौरानवे में दो पठान भाइयों ने सिखों को क़सूर से निकाला, और अठारह सौ सात तक यहाँ हुकूमत की।", "MAP", 0, {"stamp": "1794–1807"}),
  ("پھر مہاراجہ رنجیت سنگھ نے قصور لے لیا، اور بعد میں یہ انگریزوں کے پاس چلا گیا۔", "फिर महाराजा रंजीत सिंह ने क़सूर ले लिया, और बाद में यह अंग्रेज़ों के पास चला गया।", "colonial soldiers seen from far at a town gate, sepia look", 1, {}),
  ("سنتالیس کی تقسیم کے وقت مشرقی پنجاب سے آئے بہت سے مہاجر یہاں آ کر بسے۔", "सैंतालीस की तक़सीम के वक़्त मशरिक़ी पंजाब से आए बहुत से मुहाजिर यहाँ आ कर बसे।", "families seen from far with bullock carts and bundles on a dusty road, sepia look", 1, {"stamp": "1947"}),
 ]),
 ("بابا بلھے شاہ", "emotional", [
  ("قصور کی سب سے بڑی پہچان ہیں بابا بلھے شاہ۔", "क़सूर की सबसे बड़ी पहचान हैं बाबा बुल्ले शाह।", "white shrine with a green dome and pigeons in the courtyard, morning", 0, {"label": "بلھے شاہ", "hit": True}),
  ("وہ تقریباً سولہ سو اسی میں پیدا ہوئے، اور سترہ سو ستاون کے قریب ان کا انتقال ہوا۔", "वह तक़रीबन सोलह सौ अस्सी में पैदा हुए, और सत्रह सौ सत्तावन के क़रीब उनका इंतक़ाल हुआ।", "MAP", 0, {"stamp": "~1680–1757"}),
  ("ان کی شاعری میں محبت، انسانیت اور اپنے آپ کو پہچاننے کی بات ہے۔", "उनकी शायरी में मोहब्बत, इंसानियत और अपने आप को पहचानने की बात है।", "old manuscript of punjabi poetry under candle light, close up", 0, {}),
  ("ان کے مرشد لاہور کے شاہ عنایت قادری تھے، جن سے ان کی محبت ان کی کئی کافیوں میں نظر آتی ہے۔", "उनके मुर्शिद लाहौर के शाह इनायत क़ादरी थे, जिनसे उनकी मोहब्बत उनकी कई काफ़ियों में नज़र आती है।", "old shrine in a crowded city lane, morning light", 0, {}),
  ("وہ ذات پات اور دکھاوے کے خلاف لکھتے تھے، اور سادہ پنجابی میں گہری باتیں کہتے تھے۔", "वह ज़ात पात और दिखावे के ख़िलाफ़ लिखते थे, और सादा पंजाबी में गहरी बातें कहते थे।", "village people of different backgrounds seen from far sitting together, warm evening", 1, {}),
  ("کہا جاتا ہے کہ ان کے بے باک خیالات کی وجہ سے اپنے دور میں کچھ لوگ ان سے ناراض بھی رہے۔", "कहा जाता है कि उनके बेबाक ख़्यालात की वजह से अपने दौर में कुछ लोग उनसे नाराज़ भी रहे।", "lonely figure seen from far walking on a dusty road at dusk", 1, {}),
  ("ان کی کافیاں آج بھی قوال، لوک گلوکار اور نئے فنکار گاتے ہیں۔", "उनकी काफ़ियाँ आज भी क़व्वाल, लोक गुलूकार और नए फ़नकार गाते हैं।", "qawwali group seen from far performing at night with harmonium and tabla", 1, {}),
  ("قصور میں ان کا مزار ہے، جہاں ہر سال عرس پر ہزاروں لوگ آتے ہیں، اور رات بھر دھمال اور قوالی ہوتی ہے۔", "क़सूर में उनका मज़ार है, जहाँ हर साल उर्स पर हज़ारों लोग आते हैं, और रात भर धमाल और क़व्वाली होती है।", "crowd seen from far at a lit shrine at night with drums, festive", 1, {}),
 ]),
 ("سُروں کا شہر", "warm", [
  ("قصور نے موسیقی کی دنیا کو بھی بڑے نام دیے۔", "क़सूर ने मौसीक़ी की दुनिया को भी बड़े नाम दिए।", "vintage microphone and harmonium in a dim studio, warm light", 0, {}),
  ("ملکہ ترنم نور جہاں اکیس ستمبر انیس سو چھبیس کو قصور میں پیدا ہوئیں۔", "मलिका ए तरन्नुम नूर जहाँ इक्कीस सितंबर उन्नीस सौ छब्बीस को क़सूर में पैदा हुईं।", "old vinyl records and a gramophone, nostalgic, close up", 0, {"stamp": "1926", "label": "ملکہ ترنم"}),
  ("انہوں نے ہزاروں گیت گائے، اور برصغیر کی سب سے مشہور آوازوں میں گنی جاتی ہیں۔", "उन्होंने हज़ारों गीत गाए, और बर्रे सग़ीर की सबसे मशहूर आवाज़ों में गिनी जाती हैं।", "old cinema hall with film posters, nostalgic evening light", 0, {"hit": True}),
  ("انہوں نے فلموں میں اداکاری بھی کی، اور ان کے ملی نغمے آج بھی یوم آزادی پر بجتے ہیں۔", "उन्होंने फ़िल्मों में अदाकारी भी की, और उनके मिल्ली नग़मे आज भी यौम ए आज़ादी पर बजते हैं।", "green and white flags and lights on a street at night, festive", 0, {}),
  ("کلاسیکی موسیقی کے استاد بڑے غلام علی خان بھی انیس سو دو میں قصور میں پیدا ہوئے۔", "क्लासिकी मौसीक़ी के उस्ताद बड़े ग़ुलाम अली ख़ान भी उन्नीस सौ दो में क़सूर में पैदा हुए।", "tanpura and tabla on a carpet in soft light, close up", 0, {"stamp": "1902"}),
  ("بعد میں وہ انیس سو ستاون میں ہندوستان چلے گئے، مگر ان کا تعلق ہمیشہ قصور گھرانے سے جوڑا جاتا ہے۔", "बाद में वह उन्नीस सौ सत्तावन में हिंदुस्तान चले गए, मगर उनका ताल्लुक़ हमेशा क़सूर घराने से जोड़ा जाता है।", "old black and white photo style of a music room, no faces", 0, {}),
  ("ان کی گائی ٹھمریاں آج بھی موسیقی کے طالب علم سیکھتے ہیں۔", "उनकी गाई ठुमरियाँ आज भी मौसीक़ी के तालिब इल्म सीखते हैं।", "young student seen from behind practicing with a harmonium, warm light", 1, {}),
 ]),
 ("قصوری ذائقے", "festive", [
  ("اگر آپ کسی سبزی میں قصوری میتھی ڈالتے ہیں، تو آپ قصور کا ذائقہ چکھ رہے ہیں۔", "अगर आप किसी सब्ज़ी में क़सूरी मेथी डालते हैं, तो आप क़सूर का ज़ायक़ा चख रहे हैं।", "hand sprinkling dried fenugreek over a curry in a pan, close up", 1, {"label": "قصوری میتھی", "hit": True}),
  ("یہ خشک میتھی کے پتے ہیں، جن کی خوشبو بہت تیز اور مزیدار ہوتی ہے، اور یہ دنیا بھر کی رسوئیوں میں استعمال ہوتے ہیں۔", "यह ख़ुश्क मेथी के पत्ते हैं, जिनकी ख़ुशबू बहुत तेज़ और मज़ेदार होती है, और यह दुनिया भर की रसोइयों में इस्तेमाल होते हैं।", "green fenugreek field with farmers seen from far, morning", 1, {}),
  ("قصور کے اندرسے بھی مشہور ہیں۔ چاول کے آٹے اور گڑ سے بنی میٹھی ٹکیاں، جن پر تل لگے ہوتے ہیں۔", "क़सूर के अंदरसे भी मशहूर हैं। चावल के आटे और गुड़ से बनी मीठी टिकियाँ, जिन पर तिल लगे होते हैं।", "sesame coated sweet fried cakes stacked on a tray, close up", 0, {"label": "اندرسے"}),
  ("دکاندار انہیں گرم گرم کڑاہی سے نکالتے ہیں، اور لوگ لاہور سے بھی انہیں خریدنے آتے ہیں۔", "दुकानदार इन्हें गर्म गर्म कड़ाही से निकालते हैं, और लोग लाहौर से भी इन्हें ख़रीदने आते हैं।", "sweets maker's hands lifting fried cakes from hot oil, steam, close up", 1, {}),
  ("اور یہاں کی مچھلی بھی شوق سے کھائی جاتی ہے۔", "और यहाँ की मछली भी शौक़ से खाई जाती है।", "fried fish on a plate with lemon at a street stall, steam, evening", 0, {}),
 ]),
 ("سرحد اور چیلنج", "sad", [
  ("قصور کے پاس گنڈا سنگھ والا کی سرحد ہے، جہاں ہر شام جھنڈا اتارنے کی تقریب ہوتی ہے۔", "क़सूर के पास गंडा सिंह वाला की सरहद है, जहाँ हर शाम झंडा उतारने की तक़रीब होती है।", "border gate with flags at sunset and soldiers seen from far marching", 1, {"label": "گنڈا سنگھ والا"}),
  ("لوگ دونوں طرف سے یہ تقریب دیکھنے آتے ہیں، اور نعرے لگاتے ہیں۔", "लोग दोनों तरफ़ से यह तक़रीब देखने आते हैं, और नारे लगाते हैं।", "crowd in stands seen from far waving flags at a border ceremony, sunset", 1, {}),
  ("مگر قصور کو ایک مشکل کا بھی سامنا ہے۔ یہاں چمڑا رنگنے کے بہت سے کارخانے ہیں۔", "मगर क़सूर को एक मुश्किल का भी सामना है। यहाँ चमड़ा रंगने के बहुत से कारख़ाने हैं।", "leather hides drying in a tannery yard, industrial", 0, {}),
  ("ایک پرانی رپورٹ کے مطابق یہاں دو سو تیس سے زیادہ ٹینریز تھیں، اور ان کے گندے پانی سے آلودگی پھیلی۔", "एक पुरानी रिपोर्ट के मुताबिक़ यहाँ दो सौ तीस से ज़्यादा टैनरीज़ थीं, और इनके गंदे पानी से आलूदगी फैली।", "polluted colored water flowing in a drain near a factory, grey sky", 0, {"stamp": "230+", "hit": True}),
  ("ایک اور رپورٹ کے مطابق قصور ملک میں چمڑا رنگنے کے سات بڑے مرکزوں میں سے ایک ہے۔", "एक और रिपोर्ट के मुताबिक़ क़सूर मुल्क में चमड़ा रंगने के सात बड़े मरकज़ों में से एक है।", "finished leather sheets stacked in a warehouse, warm light", 0, {"stamp": "1 of 7"}),
  ("اس مسئلے کو حل کرنے کے لیے پانی صاف کرنے کے منصوبے بنائے گئے، مگر یہ کام آج بھی جاری ہے۔", "इस मसले को हल करने के लिए पानी साफ़ करने के मंसूबे बनाए गए, मगर यह काम आज भी जारी है।", "water treatment tanks at a plant, aerial, daylight", 0, {}),
 ]),
 ("خدا حافظ قصور", "emotional", [
  ("ایک شہر جو قلعوں سے بنا، جہاں بلھے شاہ سوتے ہیں، اور جہاں سے نور جہاں کی آواز اٹھی۔", "एक शहर जो क़िलों से बना, जहाँ बुल्ले शाह सोते हैं, और जहाँ से नूर जहाँ की आवाज़ उठी।", "shrine dome at sunset with birds flying", 0, {}),
  ("یہ تھا قصور۔", "यह था क़सूर।", "lamps glowing at a shrine at night, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road through fenugreek fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kasur (2023: 510,875; 1525; Bulleh Shah)", "https://en.wikipedia.org/wiki/Kasur"),
 ("Wikipedia, Kasur District", "https://en.wikipedia.org/wiki/Kasur_District"),
 ("District Government Kasur, Our history (Pathan rule 1794–1807)", "https://kasur.punjab.gov.pk/our_history"),
 ("District Government Kasur, Important personalities (Noor Jehan; Bade Ghulam Ali Khan)", "https://kasur.punjab.gov.pk/important_personalities"),
 ("Wikipedia, Bulleh Shah", "https://en.wikipedia.org/wiki/Bulleh_Shah"),
 ("Wikipedia, Noor Jehan (born 21 Sep 1926, Kasur)", "https://en.wikipedia.org/wiki/Noor_Jehan"),
 ("Wikipedia, Bade Ghulam Ali Khan (born 1902, Kasur; to India 1957)", "https://en.wikipedia.org/wiki/Bade_Ghulam_Ali_Khan"),
 ("Dawn, Khans and the Kasuri factor", "https://www.dawn.com/news/1093639/khans-and-the-kasuri-factor"),
 ("Dawn, Globetrotting: On the border", "https://www.dawn.com/news/881951"),
 ("The New Humanitarian, Kasur tanneries pollution", "https://www.thenewhumanitarian.org/node/236602"),
 ("Dawn, Kasur tanneries and water pollution", "https://www.dawn.com/news/1591794"),
]

build({"title": "Kasur ki Sair: Bulleh Shah ka Shehar | قصور کی سیر: بلھے شاہ کا شہر",
       "title_ur": "قصور کی سیر: بلھے شاہ کا شہر", "thumb_ur": "قصور: میں کون ہوں؟", "place": "Kasur, Pakistan"},
      ['31.12,74.45', 'قصور', 'PAK', 'لاہور@31.55,74.34', 'پتوکی@31.02,73.85', 'گنڈا سنگھ والا@30.99,74.56'],
      chapters, sources, 'kasur.json')
