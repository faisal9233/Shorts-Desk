from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ایک ہرن کی یاد", "mystery", [
  ("ایک بڑے تالاب کے بیچ، پانی پر ایک خوبصورت عمارت کھڑی ہے۔", "एक बड़े तालाब के बीच, पानी पर एक ख़ूबसूरत इमारत खड़ी है।", "octagonal mughal pavilion in the middle of a large square water tank, morning mist, reflection", 0, S),
  ("اور کنارے پر ایک اونچا مینار، جو کسی بادشاہ نے کسی انسان کے لیے نہیں، ایک ہرن کے لیے بنوایا تھا۔", "और किनारे पर एक ऊँचा मीनार, जो किसी बादशाह ने किसी इंसान के लिए नहीं, एक हिरन के लिए बनवाया था।", "tall round brick minaret beside a water tank at sunrise, low angle", 0, {"b": "deer standing in tall grass at dawn, soft light", "hit": True}),
  ("یہ کہانی ہے محبت، شکار اور ایک مغل شہزادے کی۔", "यह कहानी है मोहब्बत, शिकार और एक मुग़ल शहज़ादे की।", "mughal royal hunting party on horses seen from far in a forest, painting style", 1, {}),
  ("آج ہم چلیں گے شیخوپورہ کی سیر پر۔", "आज हम चलेंगे शेख़ूपुरा की सैर पर।", "aerial view of a busy punjabi city with fields and factories around, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("شیخوپورہ لاہور سے تقریباً چالیس کلومیٹر شمال مغرب میں ہے۔", "शेख़ूपुरा लाहौर से तक़रीबन चालीस किलोमीटर उत्तर पच्छिम में है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً پانچ لاکھ اکانوے ہزار تھی، اور یہ پاکستان کا پندرہواں بڑا شہر ہے۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन पाँच लाख इक्यानवे हज़ार थी, और यह पाकिस्तान का पंद्रहवाँ बड़ा शहर है।", "MAP", 0, {"stamp": "591,424"}),
  ("پورے ضلع میں تقریباً چالیس لاکھ لوگ رہتے ہیں۔", "पूरे ज़िले में तक़रीबन चालीस लाख लोग रहते हैं।", "busy city road with trucks, rickshaws and motorbikes, people seen from far", 1, {"stamp": "4,049,418"}),
  ("دو ہزار پانچ میں اس ضلع کا ایک حصہ الگ کر کے ننکانہ صاحب کا نیا ضلع بنایا گیا۔", "दो हज़ार पाँच में इस ज़िले का एक हिस्सा अलग कर के ननकाना साहिब का नया ज़िला बनाया गया।", "MAP", 0, {"stamp": "2005"}),
  ("آج یہ لاہور کے پاس ایک بڑا صنعتی شہر ہے، جہاں ہزاروں لوگ کارخانوں میں کام کرتے ہیں۔", "आज यह लाहौर के पास एक बड़ा सनअती शहर है, जहाँ हज़ारों लोग कारख़ानों में काम करते हैं।", "factory buildings with chimneys beside green fields, aerial, morning haze", 0, {}),
 ]),
 ("شیخو کا شہر", "epic", [
  ("چار سو سال پہلے یہاں گھنے جنگل تھے، جن میں ہرن اور دوسرے جانور رہتے تھے۔", "चार सौ साल पहले यहाँ घने जंगल थे, जिनमें हिरन और दूसरे जानवर रहते थे।", "dense green forest with deer grazing in a clearing, painting style, morning light", 0, {}),
  ("مغل شہزادہ جہانگیر، جو بعد میں بادشاہ بنا، یہاں شکار کھیلنے آتا تھا۔", "मुग़ल शहज़ादा जहांगीर, जो बाद में बादशाह बना, यहाँ शिकार खेलने आता था।", "mughal prince seen from far behind on a decorated horse in a forest, painting style", 1, {}),
  ("بچپن میں اسے پیار سے شیخو کہا جاتا تھا۔ اور کہا جاتا ہے کہ اسی نام سے شہر کا نام شیخوپورہ پڑا۔", "बचपन में उसे प्यार से शेख़ू कहा जाता था। और कहा जाता है कि इसी नाम से शहर का नाम शेख़ूपुरा पड़ा।", "old mughal miniature painting style of a young prince in a garden, no face detail", 0, {"label": "شیخو + پورہ", "hit": True}),
  ("سولہ سو سات میں جہانگیر نے یہاں شہر اور ایک قلعے کی بنیاد رکھی۔", "सोलह सौ सात में जहांगीर ने यहाँ शहर और एक क़िले की बुनियाद रखी।", "workers seen from far building thick brick fort walls, painting style, dust", 1, {"stamp": "1607"}),
  ("یہ جگہ لاہور سے قریب تھی، اس لیے شاہی قافلے آسانی سے یہاں پہنچ جاتے تھے۔", "यह जगह लाहौर से क़रीब थी, इसलिए शाही क़ाफ़िले आसानी से यहाँ पहुँच जाते थे।", "royal caravan with camels and horses seen from far on a dusty road, painting style", 1, {}),
  ("یہ جگہ اس وقت جنڈیالہ شیر خان نام کے ایک پرانے قصبے کے پاس تھی۔", "यह जगह उस वक़्त जंडियाला शेर ख़ान नाम के एक पुराने क़स्बे के पास थी।", "MAP", 0, {}),
 ]),
 ("ہرن مینار", "emotional", [
  ("جہانگیر کا ایک پالتو ہرن تھا، جس کا نام منس راج تھا۔", "जहांगीर का एक पालतू हिरन था, जिसका नाम मंस राज था।", "graceful antelope standing near a pond in soft morning light, close up", 0, {"label": "منس راج"}),
  ("جب یہ ہرن مر گیا، تو جہانگیر نے اس کی یاد میں ایک مینار بنوایا۔ ہرن مینار۔", "जब यह हिरन मर गया, तो जहांगीर ने इसकी याद में एक मीनार बनवाया। हिरन मीनार।", "tall old minaret in a quiet field at sunset, long shadow, emotional", 0, {"label": "ہرن مینار", "hit": True}),
  ("کہا جاتا ہے کہ مینار پر ایک پتھر میں اس ہرن کی یاد میں عبارت بھی لکھوائی گئی تھی۔", "कहा जाता है कि मीनार पर एक पत्थर में इस हिरन की याद में इबारत भी लिखवाई गई थी।", "old stone slab with faded persian inscription, close up, side light", 0, {}),
  ("یہ مینار تقریباً تیس میٹر، یعنی سو فٹ اونچا ہے، اور اس کا کام سولہ سو چھ سات میں شروع ہوا۔", "यह मीनार तक़रीबन तीस मीटर, यानी सौ फ़ुट ऊँचा है, और इसका काम सोलह सौ छह सात में शुरू हुआ।", "MAP", 0, {"stamp": "30 m"}),
  ("کہا جاتا ہے کہ اس کے آس پاس شاہی شکار گاہ تھی، جہاں بادشاہ اور ان کے ساتھی شکار کرتے تھے۔", "कहा जाता है कि इसके आस पास शाही शिकार गाह थी, जहाँ बादशाह और उनके साथी शिकार करते थे।", "wide open grassland with scattered trees and deer far away, golden light", 0, {}),
  ("سوچیں، ایک بادشاہ کو اپنے جانور سے اتنا پیار تھا کہ اس کی یاد آج چار سو سال بعد بھی کھڑی ہے۔", "सोचें, एक बादशाह को अपने जानवर से इतना प्यार था कि उसकी याद आज चार सौ साल बाद भी खड़ी है।", "close up of weathered bricks of an old minaret with sunlight, slow", 0, {}),
 ]),
 ("پانی کا محل", "warm", [
  ("مینار کے پاس ایک بہت بڑا چوکور تالاب ہے، تقریباً ساڑھے سات سو فٹ لمبا اور تقریباً نو سو فٹ چوڑا۔", "मीनार के पास एक बहुत बड़ा चौकोर तालाब है, तक़रीबन साढ़े सात सौ फ़ुट लंबा और तक़रीबन नौ सौ फ़ुट चौड़ा।", "huge square water tank with brick edges and steps, aerial, blue sky", 0, {"stamp": "750 × 895 ft"}),
  ("سولہ سو چونتیس میں جہانگیر کا بیٹا شاہ جہاں یہاں آیا، اور اس نے اس جگہ کو اور بڑھایا۔", "सोलह सौ चौंतीस में जहांगीर का बेटा शाह जहाँ यहाँ आया, और उसने इस जगह को और बढ़ाया।", "mughal royal procession with elephants seen from far approaching a lake, painting style", 1, {"stamp": "1634"}),
  ("تالاب کے بیچ میں ایک آٹھ کونوں والی بارہ دری بنی، جہاں شاہی لوگ آرام کرتے تھے۔", "तालाब के बीच में एक आठ कोनों वाली बारादरी बनी, जहाँ शाही लोग आराम करते थे।", "octagonal two storey pavilion with arches in the middle of water, sunset reflection", 0, {"label": "بارہ دری"}),
  ("کچھ ذرائع کے مطابق یہ بارہ دری سولہ سو بیس میں جہانگیر کے حکم پر شاہی رہائش کے لیے بنی تھی۔", "कुछ ज़राए के मुताबिक़ यह बारादरी सोलह सौ बीस में जहांगीर के हुक्म पर शाही रिहाइश के लिए बनी थी।", "inside of a mughal pavilion with arched openings framing the water, soft light", 0, {"stamp": "1620"}),
  ("کنارے سے بارہ دری تک ایک لمبا راستہ جاتا ہے، جو اکیس محرابوں والے ستونوں پر کھڑا ہے۔", "किनारे से बारादरी तक एक लंबा रास्ता जाता है, जो इक्कीस मेहराबों वाले सुतूनों पर खड़ा है।", "long arched brick causeway over water leading to a pavilion, low angle", 0, {"stamp": "21 arches", "hit": True}),
  ("یونیسکو نے ہرن مینار اور اس تالاب کو عالمی ورثے کی ابتدائی فہرست میں رکھا ہے۔", "यूनेस्को ने हिरन मीनार और इस तालाब को आलमी विरसे की इब्तिदाई फ़ेहरिस्त में रखा है।", "families seen from far walking on the causeway at sunset, peaceful", 1, {"label": "UNESCO"}),
  ("آج ہفتے کے دن یہاں لاہور اور آس پاس سے بہت سے لوگ پکنک منانے آتے ہیں۔", "आज हफ़्ते के दिन यहाँ लाहौर और आस पास से बहुत से लोग पिकनिक मनाने आते हैं।", "small boats on a large tank with people seen from far, sunny afternoon", 1, {}),
 ]),
 ("شیخوپورہ کا قلعہ", "sad", [
  ("شہر میں شیخوپورہ کا قلعہ بھی ہے۔ روایت ہے کہ اسے جہانگیر نے بنوایا۔", "शहर में शेख़ूपुरा का क़िला भी है। रिवायत है कि इसे जहांगीर ने बनवाया।", "old brick fort with tall gate and walls, afternoon light, slightly ruined", 0, {"label": "شیخوپورہ قلعہ"}),
  ("مگر جہانگیر کی اپنی یادداشتوں کے مطابق اس نے یہ کام اپنے ایک افسر کو سونپا تھا۔", "मगर जहांगीर की अपनी यादाश्तों के मुताबिक़ उसने यह काम अपने एक अफ़सर को सौंपा था।", "old persian manuscript with ornate illustrations on a table, candle light", 0, {}),
  ("بعد میں سکھ دور میں مہاراجہ رنجیت سنگھ نے یہ قلعہ اپنے قبضے میں لے لیا۔", "बाद में सिख दौर में महाराजा रंजीत सिंह ने यह क़िला अपने क़ब्ज़े में ले लिया।", "sikh era soldiers seen from far at a fort gate, painting style", 1, {}),
  ("اور اسی قلعے میں مہارانی جنداں کو قید کیا گیا تھا۔", "और इसी क़िले में महारानी जिंदाँ को क़ैद किया गया था।", "dark old room with a small barred window and a beam of light, sad mood", 0, {}),
  ("قلعے کے اندر کی دیواروں پر پرانی تصویریں بنی ہیں، جن پر تحقیق کے مقالے لکھے گئے ہیں۔", "क़िले के अंदर की दीवारों पर पुरानी तस्वीरें बनी हैं, जिन पर तहक़ीक़ के मक़ाले लिखे गए हैं।", "faded old fresco painting on a crumbling wall, close up, soft light", 0, {}),
  ("مگر آج یہ قلعہ ٹوٹ پھوٹ کا شکار ہے، اور اسے بچانے کی ضرورت ہے۔", "मगर आज यह क़िला टूट फूट का शिकार है, और इसे बचाने की ज़रूरत है।", "crumbling fort wall with plants growing from cracks, grey sky", 0, {"hit": True}),
 ]),
 ("وارث شاہ کی دھرتی", "emotional", [
  ("شیخوپورہ سے تقریباً چودہ کلومیٹر دور، جنڈیالہ شیر خان میں ایک مشہور مزار ہے۔", "शेख़ूपुरा से तक़रीबन चौदह किलोमीटर दूर, जंडियाला शेर ख़ान में एक मशहूर मज़ार है।", "white domed mausoleum with green fields around, morning light", 0, {"stamp": "14 km"}),
  ("یہ پنجابی کے عظیم شاعر وارث شاہ کا مزار ہے، جنہوں نے ہیر رانجھا کی کہانی لکھی۔", "यह पंजाबी के अज़ीम शायर वारिस शाह का मज़ार है, जिन्होंने हीर रांझा की कहानी लिखी।", "old book of punjabi poetry open on a wooden stand, warm light, close up", 0, {"label": "وارث شاہ", "hit": True}),
  ("ہیر رانجھا پنجاب کی سب سے مشہور محبت کی داستان ہے، اور وارث شاہ کی ہیر کو پنجابی ادب کا شاہکار مانا جاتا ہے۔", "हीर रांझा पंजाब की सबसे मशहूर मोहब्बत की दास्तान है, और वारिस शाह की हीर को पंजाबी अदब का शाहकार माना जाता है।", "flute lying on grass by a river at sunset, romantic mood", 0, {}),
  ("ان کا انتقال سترہ سو اٹھانوے کے قریب ہوا۔", "उनका इंतक़ाल सत्रह सौ अट्ठानवे के क़रीब हुआ।", "MAP", 0, {"stamp": "~1798"}),
  ("موجودہ مزار انیس سو اٹھہتر میں مکمل ہوا، اور ہر سال یہاں ان کا عرس منایا جاتا ہے۔", "मौजूदा मज़ार उन्नीस सौ अठहत्तर में मुकम्मल हुआ, और हर साल यहाँ उनका उर्स मनाया जाता है।", "crowd seen from far at a shrine courtyard with lights at evening", 1, {"stamp": "1978"}),
  ("آج بھی پنجاب کے گاؤں میں لوگ ہیر کے بول گا کر سناتے ہیں۔", "आज भी पंजाब के गाँव में लोग हीर के बोल गा कर सुनाते हैं।", "village elder seen from behind singing under a tree with others listening, evening", 1, {}),
 ]),
 ("نیا صنعتی شہر", "modern", [
  ("آج شیخوپورہ کی پہچان صرف پرانی عمارتیں نہیں، کارخانے بھی ہیں۔", "आज शेख़ूपुरा की पहचान सिर्फ़ पुरानी इमारतें नहीं, कारख़ाने भी हैं।", "modern factory sheds with trucks loading goods, morning, no faces", 0, {}),
  ("لاہور اسلام آباد موٹر وے یہاں سے گزرتی ہے، اور اس کا ایک انٹرچینج ہرن مینار کے نام پر ہے۔", "लाहौर इस्लामाबाद मोटरवे यहाँ से गुज़रती है, और इसका एक इंटरचेंज हिरन मीनार के नाम पर है।", "motorway interchange loops with cars among green fields, aerial", 0, {"label": "M-2"}),
  ("شہر کے پاس پنجاب حکومت نے قائد اعظم بزنس پارک بنایا ہے، جو تقریباً پندرہ سو چھتیس ایکڑ پر پھیلا ہے۔", "शहर के पास पंजाब हुकूमत ने क़ायद ए आज़म बिज़नेस पार्क बनाया है, जो तक़रीबन पंद्रह सौ छत्तीस एकड़ पर फैला है।", "large new industrial park with wide roads and plots, aerial, sunny", 0, {"stamp": "1,536 acres", "hit": True}),
  ("اسے خصوصی اقتصادی زون کا درجہ دیا گیا ہے، یعنی یہاں کارخانہ لگانے والوں کو دس سال تک انکم ٹیکس میں چھوٹ ملتی ہے۔", "इसे ख़ुसूसी इक़्तिसादी ज़ोन का दर्जा दिया गया है, यानी यहाँ कारख़ाना लगाने वालों को दस साल तक इनकम टैक्स में छूट मिलती है।", "businessmen seen from behind looking at a site plan board, daylight", 1, {"stamp": "10 years"}),
  ("مزدوروں کے رہنے کے لیے الگ سے دو سو ایکڑ پر ایک کالونی کا منصوبہ بھی ہے۔", "मज़दूरों के रहने के लिए अलग से दो सौ एकड़ पर एक कॉलोनी का मंसूबा भी है।", "rows of new small houses under construction, aerial, morning", 0, {}),
  ("یہاں کئی کارخانوں نے کام شروع کر دیا ہے، اور ہر سال نئے یونٹ کھل رہے ہیں۔", "यहाँ कई कारख़ानों ने काम शुरू कर दिया है, और हर साल नए यूनिट खुल रहे हैं।", "workers seen from behind operating machines in a bright factory hall", 1, {}),
 ]),
 ("خدا حافظ شیخوپورہ", "emotional", [
  ("ایک شہر جو ایک شہزادے کی شکار گاہ سے بنا، اور آج کارخانوں کا شہر ہے۔", "एक शहर जो एक शहज़ादे की शिकार गाह से बना, और आज कारख़ानों का शहर है।", "minaret and factories in one frame at sunset, golden light", 0, {}),
  ("جہاں ایک ہرن کی یاد میں مینار کھڑا ہے، اور پاس ہی ہیر کا شاعر سوتا ہے۔", "जहाँ एक हिरन की याद में मीनार खड़ा है, और पास ही हीर का शायर सोता है।", "deer silhouette at the edge of a pond at dusk, reflections", 0, {}),
  ("یہ تھا شیخوپورہ۔", "यह था शेख़ूपुरा।", "lit pavilion in a dark water tank at night, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through green fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Punjab Government, Special Economic Zones (Quaid-e-Azam Business Park, 1,536 acres)", "https://punjab.gov.pk/node/6247"),
 ("Wikipedia, Quaid-e-Azam Business Park Sheikhupura", "https://en.wikipedia.org/wiki/Quaid-E-Azam_Business_Park"),
 ("APP, 11 factories begin production at Quaid-e-Azam Business Park", "https://www.app.com.pk/national/11-factories-begin-production-at-quaid-e-azam-business-park/"),
 ("Wikipedia, Sheikhupura (2023: 591,424; 15th largest)", "https://en.wikipedia.org/wiki/Sheikhupura"),
 ("Wikipedia, Sheikhupura District (2023: 4,049,418; Nankana Sahib split 2005)", "https://en.wikipedia.org/wiki/Sheikhupura_District"),
 ("CityPopulation.de, Sheikhupura", "https://citypopulation.de/en/pakistan/punjab/admin/sheikhupura/73103__sheikhupura"),
 ("Archnet, Hiran Minar Complex (name from Jahangir's nickname)", "https://www.archnet.org/sites/20792"),
 ("Wikipedia, Hiran Minar (30 m; causeway on 21 arches)", "https://en.wikipedia.org/wiki/Hiran_Minar"),
 ("Atlas Obscura, Hiran Minar (tank 750 × 895 ft; Shah Jahan 1634)", "https://atlasobscura.com/places/hiran-minar"),
 ("UNESCO tentative list, Hiran Minar and Tank, Sheikhupura", "https://whc.unesco.org/en/tentativelists/1281"),
 ("The News (TNS), A timeless spectacle", "https://www.thenews.com.pk/tns/detail/1083755-a-timeless-spectacle"),
 ("Wikipedia, Sheikhupura Fort", "https://en.wikipedia.org/wiki/Sheikhupura_Fort"),
 ("Dawn, The crumbling glory of Sheikhupura Fort", "https://www.dawn.com/news/1129629"),
 ("Express Tribune, Sheikhupura Fort's crumbling glory", "https://tribune.com.pk/story/1359983/entertainment"),
 ("Wikipedia, Waris Shah", "https://en.wikipedia.org/wiki/Waris_Shah"),
 ("Dawn, In the land of Waris Shah (Jandiala Sher Khan, 14 km)", "https://www.dawn.com/news/1502183"),
 ("Wikipedia, Jandiala Sher Khan", "https://en.wikipedia.org/wiki/Jandiala_Sher_Khan"),
]

build({"title": "Sheikhupura ki Sair: Ek Hiran ki Yaad | شیخوپورہ کی سیر: ایک ہرن کی یاد",
       "title_ur": "شیخوپورہ کی سیر: ایک ہرن کی یاد", "thumb_ur": "شیخوپورہ: ہرن مینار", "place": "Sheikhupura, Pakistan"},
      ['31.71,73.98', 'شیخوپورہ', 'PAK', 'لاہور@31.55,74.34', 'گوجرانوالہ@32.16,74.19', 'ننکانہ صاحب@31.45,73.70'],
      chapters, sources, 'sheikhupura.json')
