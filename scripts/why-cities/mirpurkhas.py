from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("آموں کی خوشبو", "mystery", [
  ("جون کی گرمی ہے، اور ہوا میں پکے ہوئے آموں کی میٹھی خوشبو پھیلی ہے۔", "जून की गर्मी है, और हवा में पके हुए आमों की मीठी ख़ुशबू फैली है।", "mango orchard with heavy ripe yellow mangoes hanging from branches, warm summer light", 0, S),
  ("درختوں کے نیچے لکڑی کی پیٹیاں رکھی ہیں، اور مزدور احتیاط سے آم توڑ رہے ہیں۔", "दरख़्तों के नीचे लकड़ी की पेटियाँ रखी हैं, और मज़दूर एहतियात से आम तोड़ रहे हैं।", "workers seen from behind picking mangoes into wooden crates under trees", 1, {"b": "close up of a ripe yellow mango with a drop of dew"}),
  ("اور کچھ ہی دور، ریت کا ایک بڑا ٹیلہ ہے، جس کے نیچے ڈیڑھ ہزار سال پرانا ایک راز دبا ہے۔", "और कुछ ही दूर, रेत का एक बड़ा टीला है, जिसके नीचे डेढ़ हज़ार साल पुराना एक राज़ दबा है।", "large eroded brick mound in a dry field at sunset, mysterious mood", 0, {"hit": True}),
  ("آج ہم چلیں گے آموں کے شہر کی سیر پر۔ میرپور خاص۔", "आज हम चलेंगे आमों के शहर की सैर पर। मीरपुर ख़ास।", "aerial view of a town surrounded by green orchards and fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("میرپور خاص سندھ میں، حیدرآباد سے مشرق کی طرف ہے۔", "मीरपुर ख़ास सिंध में, हैदराबाद से मशरिक़ की तरफ़ है।", "MAP", 0, {}),
  ("اس کے آگے تھر کا ریگستان شروع ہو جاتا ہے، اس لیے اسے تھر کا دروازہ بھی کہا جا سکتا ہے۔", "इसके आगे थर का रेगिस्तान शुरू हो जाता है, इसलिए इसे थर का दरवाज़ा भी कहा जा सकता है।", "MAP", 0, {"label": "تھر"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ اڑسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख अड़सठ हज़ार थी।", "busy town bazaar with fruit carts and rickshaws, people seen from far, afternoon", 1, {"stamp": "267,833"}),
  ("اور پورے ضلع میں تقریباً سولہ لاکھ اسی ہزار لوگ رہتے ہیں۔", "और पूरे ज़िले में तक़रीबन सोलह लाख अस्सी हज़ार लोग रहते हैं।", "village road with bullock cart and green fields, morning, people seen from far", 1, {"stamp": "1,681,386"}),
  ("یہاں سندھی کے علاوہ کئی اور زبانیں بھی بولی جاتی ہیں، اور ہندو اور مسلمان صدیوں سے ساتھ رہتے آئے ہیں۔", "यहाँ सिंधी के अलावा कई और ज़बानें भी बोली जाती हैं, और हिंदू और मुसलमान सदियों से साथ रहते आए हैं।", "colorful market street with shops and people in traditional clothes seen from far", 1, {}),
 ]),
 ("کاہو جو دڑو", "mystery", [
  ("شہر کے پاس ایک پرانی جگہ ہے، کاہو جو دڑو۔", "शहर के पास एक पुरानी जगह है, काहू जो दड़ो।", "remains of an ancient brick stupa mound in a dry landscape, aerial, morning", 0, {"label": "کاہو جو دڑو"}),
  ("یہاں بدھ مت کا ایک بڑا سٹوپا تھا، جو تقریباً سولہ سو سال پہلے، پانچویں صدی میں بنا۔", "यहाँ बुद्ध मत का एक बड़ा स्तूपा था, जो तक़रीबन सोलह सौ साल पहले, पाँचवीं सदी में बना।", "reconstruction painting of a tall brick buddhist stupa with decorations, soft light", 0, {"stamp": "~1600 saal"}),
  ("انیس سو نو میں ایک انگریز ماہر آثار، ہنری کزنز، نے یہاں کھدائی کی۔", "उन्नीस सौ नौ में एक अंग्रेज़ माहिर ए आसार, हेनरी कज़ंस, ने यहाँ खुदाई की।", "early 1900s excavation with workers seen from far at a brick mound, sepia photograph look", 1, {"stamp": "1909"}),
  ("اس وقت یہ سٹوپا اینٹوں کا ایک بڑا ٹیلہ بن چکا تھا، جس کے اندر کیا ہے، کسی کو معلوم نہیں تھا۔", "उस वक़्त यह स्तूपा ईंटों का एक बड़ा टीला बन चुका था, जिसके अंदर क्या है, किसी को मालूम नहीं था।", "large brick mound overgrown with bushes, early morning fog", 0, {}),
  ("سٹوپا کے اندر سے پتھر کا ایک صندوقچہ اور راکھ ملی۔", "स्तूपा के अंदर से पत्थर का एक संदूक़चा और राख मिली।", "small ancient carved stone casket on a museum cloth, close up, soft light", 0, {"hit": True}),
  ("اور یہاں سے پکی مٹی کی بہت سی خوبصورت تختیاں ملیں، جن پر بدھ کی بیٹھی ہوئی شکلیں بنی تھیں۔", "और यहाँ से पक्की मिट्टी की बहुत सी ख़ूबसूरत तख़्तियाँ मिलीं, जिन पर बुद्ध की बैठी हुई शक्लें बनी थीं।", "terracotta relief panel of a seated meditating figure in a museum, close up", 0, {}),
  ("آج یہ تختیاں دنیا کے بڑے بڑے میوزیموں میں رکھی ہیں۔", "आज यह तख़्तियाँ दुनिया के बड़े बड़े म्यूज़ियमों में रखी हैं।", "museum gallery with terracotta artifacts in glass cases, no people", 0, {}),
  ("مگر افسوس، انگریز دور میں ریلوے کے ٹھیکیداروں نے اس سٹوپا کی بہت سی اینٹیں اٹھا کر ریل کی پٹری کے نیچے ڈال دیں۔", "मगर अफ़सोस, अंग्रेज़ दौर में रेलवे के ठेकेदारों ने इस स्तूपा की बहुत सी ईंटें उठा कर रेल की पटरी के नीचे डाल दीं।", "old railway track with broken bricks used as ballast, close up, sad mood", 0, {}),
  ("دو ہزار بائیس میں ممبئی کے ایک میوزیم نے ایک کتاب شائع کی، جس میں کمپیوٹر کی مدد سے اس سٹوپا کی پرانی شکل دوبارہ بنائی گئی۔", "दो हज़ार बाईस में मुंबई के एक म्यूज़ियम ने एक किताब शाए की, जिसमें कंप्यूटर की मदद से इस स्तूपा की पुरानी शक्ल दोबारा बनाई गई।", "3d digital reconstruction of an ancient stupa on a computer screen, dark room", 0, {"stamp": "2022"}),
 ]),
 ("تالپوروں کا دارالحکومت", "epic", [
  ("اٹھارہویں صدی کے آخر میں سندھ پر تالپور خاندان کی حکومت قائم ہوئی۔", "अठारहवीं सदी के आख़िर में सिंध पर तालपुर ख़ानदान की हुकूमत क़ायम हुई।", "royal court of sindh with nobles in turbans seen from far, painting style", 1, {}),
  ("اس خاندان کی ایک شاخ کو اٹھارہ سو ایک میں یہ علاقہ ملا۔", "इस ख़ानदान की एक शाख़ को अठारह सौ एक में यह इलाक़ा मिला।", "MAP", 0, {"stamp": "1801"}),
  ("اور اٹھارہ سو چھ میں میر علی مراد تالپور نے یہاں ایک نیا شہر بسایا، اور اسے اپنا دارالحکومت بنایا۔", "और अठारह सौ छह में मीर अली मुराद तालपुर ने यहाँ एक नया शहर बसाया, और इसे अपना दारुल हुकूमत बनाया।", "new town with mud walls and a small palace being built, painting style, warm light", 1, {"stamp": "1806", "label": "میرپور خاص", "hit": True}),
  ("کہا جاتا ہے کہ شہر کا نام بھی میروں کے نام پر پڑا، میرپور۔ یعنی میروں کا شہر۔", "कहा जाता है कि शहर का नाम भी मीरों के नाम पर पड़ा, मीरपुर। यानी मीरों का शहर।", "old gate of a town with sindhi style decoration, afternoon light", 0, {}),
  ("پھر اٹھارہ سو تینتالیس میں انگریز آئے۔ میانی اور دبہ کی لڑائیوں میں تالپوروں کو شکست ہوئی۔", "फिर अठारह सौ तैंतालीस में अंग्रेज़ आए। मियानी और दब्बा की लड़ाइयों में तालपुरों को शिकस्त हुई।", "painting style battle scene with soldiers and smoke on a plain, dramatic", 1, {"stamp": "1843"}),
  ("اور یوں تقریباً ساٹھ سال کی تالپور حکومت ختم ہوئی، اور سندھ انگریزوں کے قبضے میں چلا گیا۔", "और यूँ तक़रीबन साठ साल की तालपुर हुकूमत ख़त्म हुई, और सिंध अंग्रेज़ों के क़ब्ज़े में चला गया।", "empty throne room with dust and light through a window, sad mood", 0, {}),
  ("مگر تالپوروں کی بنائی ہوئی عمارتیں اور ان کے مقبرے آج بھی اس دور کی یاد دلاتے ہیں۔", "मगर तालपुरों की बनाई हुई इमारतें और उनके मक़बरे आज भी उस दौर की याद दिलाते हैं।", "old sindhi style building with carved wooden balconies, afternoon light", 0, {}),
 ]),
 ("چتوڑی کے مقبرے", "sad", [
  ("میرپور خاص سے تقریباً بائیس کلومیٹر شمال مشرق میں، ایک پرانا قبرستان ہے۔ چتوڑی۔", "मीरपुर ख़ास से तक़रीबन बाईस किलोमीटर उत्तर पूरब में, एक पुराना क़ब्रिस्तान है। चतोड़ी।", "domed sandstone tombs in a dry open landscape, aerial, golden light", 0, {"label": "چتوڑی", "stamp": "22 km"}),
  ("یہ تالپور میروں کا خاندانی قبرستان ہے، اور تقریباً پینتیس ایکڑ پر پھیلا ہے۔", "यह तालपुर मीरों का ख़ानदानी क़ब्रिस्तान है, और तक़रीबन पैंतीस एकड़ पर फैला है।", "row of old domed tombs with carved stone canopies, afternoon light", 0, {"stamp": "35 acres"}),
  ("یہاں بارہ گنبد والے مقبرے ہیں۔ نو پیلے پتھر کے، اور تین پکی اینٹوں کے۔", "यहाँ बारह गुंबद वाले मक़बरे हैं। नौ पीले पत्थर के, और तीन पक्की ईंटों के।", "close up of finely carved yellow sandstone with floral patterns, side light", 0, {"stamp": "12", "hit": True}),
  ("انہی میں اس شہر کے بانی میر علی مراد تالپور کا مقبرہ بھی ہے۔", "इन्हीं में इस शहर के बानी मीर अली मुराद तालपुर का मक़बरा भी है।", "single elegant stone tomb with a dome under a clear blue sky", 0, {}),
  ("اور ٹنڈو اللہ یار بسانے والے میر اللہ یار تالپور بھی یہیں دفن ہیں۔", "और टंडो अल्लाह यार बसाने वाले मीर अल्लाह यार तालपुर भी यहीं दफ़्न हैं।", "two old tombs side by side with long shadows at sunset", 0, {}),
  ("ان مقبروں میں اسلامی فن اور راجستھانی طرز کی نقش نگاری ایک ساتھ نظر آتی ہے۔", "इन मक़बरों में इस्लामी फ़न और राजस्थानी तर्ज़ की नक़्श निगारी एक साथ नज़र आती है।", "carved stone pillar with mixed islamic and rajasthani patterns, close up", 0, {}),
  ("مگر آج ان میں سے کئی مقبرے خستہ حال ہیں، اور بارش کے پانی نے انہیں نقصان پہنچایا ہے۔", "मगर आज इनमें से कई मक़बरे ख़स्ता हाल हैं, और बारिश के पानी ने इन्हें नुक़सान पहुँचाया है।", "crumbling tomb wall with eroded stone and weeds, grey sky", 0, {}),
 ]),
 ("آموں کا بادشاہ", "festive", [
  ("آج میرپور خاص کو سندھ کا آموں کا دارالحکومت کہا جاتا ہے۔", "आज मीरपुर ख़ास को सिंध का आमों का दारुल हुकूमत कहा जाता है।", "huge piles of mangoes in a market with traders seen from far, sunny", 1, {"label": "آم", "hit": True}),
  ("یہاں کا سب سے مشہور آم ہے سندھڑی۔", "यहाँ का सबसे मशहूर आम है सिंधड़ी।", "large golden yellow sindhri mango on a plate, close up, studio light", 0, {"label": "سندھڑی"}),
  ("یہ بڑا، لمبا اور سنہری رنگ کا آم ہوتا ہے، اور اس کا گودا بہت میٹھا ہوتا ہے۔", "यह बड़ा, लंबा और सुनहरी रंग का आम होता है, और इसका गूदा बहुत मीठा होता है।", "cut mango showing bright orange flesh, macro, warm light", 0, {}),
  ("کہا جاتا ہے کہ انیس سو بتیس کے قریب جنوبی ہند سے ایک قسم کا پودا یہاں کے ایک تحقیقی فارم میں لایا گیا، اور سندھڑی گاؤں میں اگایا گیا۔", "कहा जाता है कि उन्नीस सौ बत्तीस के क़रीब जुनूबी हिंद से एक क़िस्म का पौधा यहाँ के एक तहक़ीक़ी फ़ार्म में लाया गया, और सिंधड़ी गाँव में उगाया गया।", "young mango sapling in a research farm with labels, sepia photograph look", 0, {"stamp": "~1932"}),
  ("اسی گاؤں کے نام پر یہ آم سندھڑی کہلایا، اور آج یہ دنیا بھر میں جاتا ہے۔", "इसी गाँव के नाम पर यह आम सिंधड़ी कहलाया, और आज यह दुनिया भर में जाता है।", "boxes of mangoes being loaded into a cargo container, workers seen from behind", 1, {}),
  ("انیس سو پینسٹھ سے یہاں ہر سال آم کا میلہ لگتا آیا ہے، جس میں سینکڑوں قسم کے آم سجائے جاتے ہیں۔", "उन्नीस सौ पैंसठ से यहाँ हर साल आम का मेला लगता आया है, जिसमें सैंकड़ों क़िस्म के आम सजाए जाते हैं।", "exhibition hall with tables full of different mango varieties with labels, visitors seen from far", 1, {"stamp": "1965"}),
  ("میلے میں کسان اپنے بہترین آم لاتے ہیں، اور لوگ دور دور سے انہیں دیکھنے اور چکھنے آتے ہیں۔", "मेले में किसान अपने बेहतरीन आम लाते हैं, और लोग दूर दूर से इन्हें देखने और चखने आते हैं।", "farmer's hands placing a perfect mango on a display table with a ribbon, close up", 1, {}),
  ("مگر دو ہزار چھبیس میں یہ میلہ منسوخ کر دیا گیا۔", "मगर दो हज़ार छब्बीस में यह मेला मंसूख़ कर दिया गया।", "empty exhibition hall with folded tables, quiet", 0, {"stamp": "2026"}),
  ("پھر بھی ہر گرمیوں میں یہاں کے باغ، منڈیاں اور سڑکیں آموں سے بھر جاتی ہیں۔", "फिर भी हर गर्मियों में यहाँ के बाग़, मंडियाँ और सड़कें आमों से भर जाती हैं।", "roadside stall with stacked mango crates at sunset, warm light", 0, {}),
 ]),
 ("تھر کا دروازہ", "warm", [
  ("میرپور خاص سے آگے، ریت کے ٹیلوں کا سمندر شروع ہوتا ہے۔ تھر۔", "मीरपुर ख़ास से आगे, रेत के टीलों का समंदर शुरू होता है। थर।", "golden sand dunes with sparse bushes and a camel far away, sunset", 0, {"label": "تھر"}),
  ("تھر جانے والے بہت سے لوگ پہلے یہیں رکتے ہیں، سامان خریدتے ہیں، اور پھر آگے بڑھتے ہیں۔", "थर जाने वाले बहुत से लोग पहले यहीं रुकते हैं, सामान ख़रीदते हैं, और फिर आगे बढ़ते हैं।", "bus loaded with luggage on the roof leaving a town toward the desert, morning", 0, {}),
  ("یہاں کے بازاروں میں تھر کی رنگین کڑھائی والی چیزیں بھی ملتی ہیں۔", "यहाँ के बाज़ारों में थर की रंगीन कढ़ाई वाली चीज़ें भी मिलती हैं।", "colorful embroidered cloth with mirror work hanging in a shop, close up", 0, {}),
  ("نہری پانی کی وجہ سے شہر کے آس پاس کی زمین سرسبز ہے، مگر چند کلومیٹر آگے ریگستان شروع ہو جاتا ہے۔", "नहरी पानी की वजह से शहर के आस पास की ज़मीन सरसब्ज़ है, मगर चंद किलोमीटर आगे रेगिस्तान शुरू हो जाता है।", "sharp line where green fields meet sandy desert, aerial, afternoon", 0, {"hit": True}),
 ]),
 ("خدا حافظ میرپور خاص", "emotional", [
  ("ایک شہر جو تالپور میروں نے بسایا، اور جس کی مٹی میں بدھ مت کا پرانا سٹوپا دبا ہے۔", "एक शहर जो तालपुर मीरों ने बसाया, और जिसकी मिट्टी में बुद्ध मत का पुराना स्तूपा दबा है।", "ancient mound and mango trees together at golden hour", 0, {}),
  ("جہاں گرمیوں میں ہر طرف آموں کی خوشبو ہوتی ہے۔", "जहाँ गर्मियों में हर तरफ़ आमों की ख़ुशबू होती है।", "hands holding a cut mango with juice dripping, close up, warm light", 1, {}),
  ("یہ تھا میرپور خاص۔", "यह था मीरपुर ख़ास।", "town lights at dusk with orchards dark around, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road between mango orchards at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chitorri (22 km; 35 acres; 12 tombs)", "https://en.wikipedia.org/wiki/Chitorri"),
 ("Express Tribune, The grandeur of Chitori", "https://tribune.com.pk/story/2315607/the-grandeur-of-chitori"),
 ("The News (TNS), Crumbling glory", "https://www.thenews.com.pk/tns/detail/562715-crumbling-glory-2"),
 ("Wikipedia, Mirpur Khas (2023: 267,833)", "https://en.wikipedia.org/wiki/Mirpur_Khas"),
 ("Wikipedia, Mirpur Khas District (2023: 1,681,386)", "https://en.wikipedia.org/wiki/Mirpur_Khas_District"),
 ("Wikipedia, Talpur dynasty (1801; city founded 1806)", "https://en.wikipedia.org/wiki/Talpur_dynasty"),
 ("Wikipedia, Ali Murad Talpur", "https://en.wikipedia.org/wiki/Ali_Murad_Talpur"),
 ("Wikipedia, Battle of Hyderabad (Dubbo), 24 March 1843", "https://en.wikipedia.org/wiki/Battle_of_Hyderabad"),
 ("Wikipedia, British conquest of Sindh", "https://en.wikipedia.org/wiki/British_conquest_of_Sindh"),
 ("Wikipedia, Kahu-Jo-Darro (5th century; Cousens 1909; bricks as ballast)", "https://en.wikipedia.org/wiki/Kahu-Jo-Darro"),
 ("The Pioneer, The lost stupa (relic casket)", "https://www.dailypioneer.com/2023/sunday-edition/the-lost-stupa.html"),
 ("The News (TNS), Preserving heritage", "https://www.thenews.com.pk/tns/detail/914072-preserving-heritage"),
 ("Dawn, A Sindhri empire", "https://www.dawn.com/news/1640951/a-sindhri-empire"),
 ("The News (TNS), Khas aam", "https://www.thenews.com.pk/tns/detail/1090866-khas-aam"),
 ("Express Tribune, The king's festival: Sindh Mango Festival", "https://tribune.com.pk/story/718023/entertainment"),
 ("Dawn, Mirpurkhas mango festival cancelled (2026)", "https://www.dawn.com/news/2005514"),
]

build({"title": "Mirpur Khas ki Sair: Aamon ka Shehar | میرپور خاص کی سیر: آموں کا شہر",
       "title_ur": "میرپور خاص کی سیر: آموں کا شہر", "thumb_ur": "میرپور خاص: سندھڑی آم", "place": "Mirpur Khas, Pakistan"},
      ['25.53,69.01', 'میرپور خاص', 'PAK', 'حیدرآباد@25.39,68.37', 'کراچی@24.86,67.01', 'تھر@24.70,70.20'],
      chapters, sources, 'mirpurkhas.json')
