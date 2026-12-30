from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لکڑی میں جان", "mystery", [
  ("ایک کاریگر کے ہاتھ میں چھینی ہے، اور سامنے شیشم کی لکڑی کا ایک ٹکڑا۔", "एक कारीगर के हाथ में छैनी है, और सामने शीशम की लकड़ी का एक टुकड़ा।", "craftsman's hands carving dark wood with a chisel, close up, warm light", 1, S),
  ("گھنٹوں کی محنت کے بعد لکڑی پر بیلیں، پھول اور جالیاں ابھر آتی ہیں، جیسے لکڑی میں جان آ گئی ہو۔", "घंटों की मेहनत के बाद लकड़ी पर बेलें, फूल और जालियाँ उभर आती हैं, जैसे लकड़ी में जान आ गई हो।", "intricately carved wooden panel with floral patterns, slow pan", 0, {"hit": True}),
  ("اور اسی شہر میں ایک کئی منزلہ محل ہے، جس کی کہانی خوشی سے شروع ہو کر دکھ پر ختم ہوتی ہے۔", "और इसी शहर में एक कई मंज़िला महल है, जिसकी कहानी ख़ुशी से शुरू हो कर दुख पर ख़त्म होती है।", "tall ornate old mansion with wooden balconies in a narrow street, afternoon", 0, {}),
  ("آج ہم چلیں گے چنیوٹ کی سیر پر۔", "आज हम चलेंगे चिनियोट की सैर पर।", "aerial view of a town by a wide river with rocky hills nearby, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چنیوٹ پنجاب میں دریائے چناب کے کنارے ہے، فیصل آباد کے شمال مغرب میں۔", "चिनियोट पंजाब में दरियाए चनाब के किनारे है, फ़ैसलाबाद के उत्तर पच्छिम में।", "MAP", 0, {}),
  ("شہر کے پاس چھوٹی چھوٹی چٹانی پہاڑیاں ہیں، جو پنجاب کے میدانوں میں کم ہی نظر آتی ہیں۔", "शहर के पास छोटी छोटी चट्टानी पहाड़ियाँ हैं, जो पंजाब के मैदानों में कम ही नज़र आती हैं।", "low rocky hills beside a river with fields around, morning haze", 0, {}),
  ("ان پہاڑیوں کا پتھر صدیوں سے عمارتوں میں استعمال ہوتا آیا ہے۔", "इन पहाड़ियों का पत्थर सदियों से इमारतों में इस्तेमाल होता आया है।", "stone quarry on a rocky hill with workers seen from far, dust", 1, {}),
  ("پہلے یہ جھنگ ضلع کی ایک تحصیل تھا۔ جولائی دو ہزار نو میں یہ الگ ضلع بنا۔", "पहले यह झंग ज़िले की एक तहसील था। जुलाई दो हज़ार नौ में यह अलग ज़िला बना।", "MAP", 0, {"stamp": "2009"}),
  ("دو ہزار تئیس کی مردم شماری میں ضلع کی آبادی تقریباً پندرہ لاکھ تریسٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में ज़िले की आबादी तक़रीबन पंद्रह लाख तिरसठ हज़ार थी।", "busy old bazaar street with furniture shops, people seen from far", 1, {"stamp": "1,563,024"}),
  ("دو ہزار سترہ میں یہ تقریباً تیرہ لاکھ انہتر ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन तेरह लाख उनहत्तर हज़ार थी।", "MAP", 0, {"stamp": "1,368,659"}),
  ("ضلع کی تین تحصیلیں ہیں۔ چنیوٹ، لالیاں اور بھوانہ۔", "ज़िले की तीन तहसीलें हैं। चिनियोट, लालियाँ और भवाना।", "MAP", 0, {}),
 ]),
 ("شاہی مسجد", "epic", [
  ("سترہویں صدی میں مغل بادشاہ شاہ جہاں کے دور میں چنیوٹ کا ایک بیٹا بہت بڑے عہدے تک پہنچا۔", "सत्रहवीं सदी में मुग़ल बादशाह शाह जहाँ के दौर में चिनियोट का एक बेटा बहुत बड़े ओहदे तक पहुँचा।", "mughal court with nobles seen from far, painting style, rich colors", 1, {}),
  ("یہ تھے نواب سعد اللہ خان، جو شاہ جہاں کے وزیر بنے۔", "यह थे नवाब सादुल्लाह ख़ान, जो शाह जहाँ के वज़ीर बने।", "old persian manuscript with a portrait border, no face detail, close up", 0, {"label": "سعد اللہ خان"}),
  ("کہا جاتا ہے کہ وہ ایک عام گھرانے سے تھے، اور اپنی قابلیت کی وجہ سے سلطنت کے سب سے بڑے عہدے تک پہنچے۔", "कहा जाता है कि वह एक आम घराने से थे, और अपनी क़ाबिलियत की वजह से सल्तनत के सबसे बड़े ओहदे तक पहुँचे।", "young scholar seen from behind reading by lamp light, painting style", 1, {}),
  ("انہوں نے اپنے شہر میں ایک خوبصورت شاہی مسجد بنوائی۔", "उन्होंने अपने शहर में एक ख़ूबसूरत शाही मस्जिद बनवाई।", "mughal mosque built of stone with domes in a small town, morning light", 0, {"label": "شاہی مسجد", "hit": True}),
  ("یہ مسجد شاہ جہاں کے دور، یعنی سولہ سو اٹھائیس سے سولہ سو اٹھاون کے بیچ بنی۔", "यह मस्जिद शाह जहाँ के दौर, यानी सोलह सौ अट्ठाईस से सोलह सौ अट्ठावन के बीच बनी।", "MAP", 0, {"stamp": "1628–1658"}),
  ("اس کے پتھر کا کام آج بھی مغل فن کی یاد دلاتا ہے۔", "इसके पत्थर का काम आज भी मुग़ल फ़न की याद दिलाता है।", "close up of carved stone arches and patterns, side light", 0, {}),
  ("مسجد شہر کے پرانے حصے میں ہے، اور اس کے آس پاس کی گلیوں میں آج بھی پرانے گھر نظر آتے ہیں۔", "मस्जिद शहर के पुराने हिस्से में है, और इसके आस पास की गलियों में आज भी पुराने घर नज़र आते हैं।", "narrow old street with carved wooden doors and balconies, morning", 0, {}),
 ]),
 ("عمر حیات محل", "emotional", [
  ("چنیوٹ کا ایک تاجر، شیخ عمر حیات، اٹھارہ سو نوے کی دہائی میں شہر چھوڑ کر گیا، اور انیس سو بیس میں واپس آیا۔", "चिनियोट का एक ताजिर, शेख़ उमर हयात, अठारह सौ नब्बे की दहाई में शहर छोड़ कर गया, और उन्नीस सौ बीस में वापस आया।", "old merchant seen from far behind arriving at a town with luggage, sepia look", 1, {}),
  ("انیس سو تئیس میں اس نے اپنے بیٹے کے لیے ایک شاندار گھر بنوانا شروع کیا، گلزار منزل۔", "उन्नीस सौ तेईस में उसने अपने बेटे के लिए एक शानदार घर बनवाना शुरू किया, गुलज़ार मंज़िल।", "tall ornate wooden mansion under construction with scaffolding, sepia", 0, {"stamp": "1923", "label": "گلزار منزل"}),
  ("اس کی لکڑی کی سجاوٹ چنیوٹ کے بہترین کاریگروں نے کی، جو مناّبت کاری کے استاد تھے۔", "इसकी लकड़ी की सजावट चिनियोट के बेहतरीन कारीगरों ने की, जो मुनब्बत कारी के उस्ताद थे।", "carved wooden ceiling with intricate geometric patterns, warm light", 0, {"hit": True}),
  ("ایک ذریعے کے مطابق ان کاریگروں میں رحیم بخش اور الٰہی بخش پرجھا کے نام سب سے مشہور ہیں۔", "एक ज़रिये के मुताबिक़ इन कारीगरों में रहीम बख़्श और इलाही बख़्श परझा के नाम सबसे मशहूर हैं।", "detailed wooden staircase with carved railings, warm light", 0, {}),
  ("محل کی کھڑکیاں، دروازے، چھتیں اور بالکونیاں سب لکڑی کی نقاشی سے بھری ہیں۔", "महल की खिड़कियाँ, दरवाज़े, छतें और बालकनियाँ सब लकड़ी की नक़्क़ाशी से भरी हैं।", "carved wooden window frame with colored glass, light coming through", 0, {}),
  ("مگر کہا جاتا ہے کہ شیخ عمر حیات محل مکمل ہونے سے پہلے ہی دنیا سے چلے گئے۔", "मगर कहा जाता है कि शेख़ उमर हयात महल मुकम्मल होने से पहले ही दुनिया से चले गए।", "empty grand room with dust in light beams, sad", 0, {}),
  ("اور کہا جاتا ہے کہ ان کا بیٹا گلزار شادی کے کچھ ہی دن بعد اسی گھر میں انتقال کر گیا، اور یہیں دفن ہوا۔", "और कहा जाता है कि उनका बेटा गुलज़ार शादी के कुछ ही दिन बाद इसी घर में इंतक़ाल कर गया, और यहीं दफ़्न हुआ।", "single grave in a quiet courtyard of an old house, soft light", 0, {}),
  ("آج یہ محل ایک کتب خانہ، میوزیم اور ثقافتی مرکز ہے۔", "आज यह महल एक कुतुब ख़ाना, म्यूज़ियम और सक़ाफ़ती मरकज़ है।", "library room with old books and carved wooden shelves, afternoon light", 0, {}),
  ("مگر ایک رپورٹ کے مطابق اس کی دیکھ بھال کی کمی سے یہ عمارت خراب ہو رہی ہے۔", "मगर एक रिपोर्ट के मुताबिक़ इसकी देख भाल की कमी से यह इमारत ख़राब हो रही है।", "peeling paint and cracked wood on an old building facade, grey light", 0, {}),
 ]),
 ("فرنیچر کا شہر", "warm", [
  ("چنیوٹ آج پورے پاکستان میں لکڑی کے فرنیچر کے لیے مشہور ہے۔", "चिनियोट आज पूरे पाकिस्तान में लकड़ी के फ़र्नीचर के लिए मशहूर है।", "showroom full of carved wooden beds and chairs, warm light", 0, {"label": "Chiniot furniture", "hit": True}),
  ("یہاں زیادہ تر شیشم اور روز ووڈ کی لکڑی استعمال ہوتی ہے۔", "यहाँ ज़्यादा तर शीशम और रोज़ वुड की लकड़ी इस्तेमाल होती है।", "stacks of dark wooden planks in a workshop, close up", 0, {}),
  ("ایک رپورٹ کے مطابق یہاں کے نقاش زیادہ تر ترکھان برادری سے ہیں، جو بہت پہلے سے یہ کام کرتی آئی ہے۔", "एक रिपोर्ट के मुताबिक़ यहाँ के नक़्क़ाश ज़्यादा तर तरखान बिरादरी से हैं, जो बहुत पहले से यह काम करती आई है।", "carpenters seen from far working in an open workshop, sawdust in light", 1, {}),
  ("پرانے زمانے میں کشمیر کی لکڑی دریائے چناب میں بہا کر چنیوٹ تک لائی جاتی تھی۔", "पुराने ज़माने में कश्मीर की लकड़ी दरियाए चनाब में बहा कर चिनियोट तक लाई जाती थी।", "logs floating down a wide river, painting style, morning", 0, {}),
  ("کہا جاتا ہے کہ یہاں کے کاریگروں نے مغل دور کی کئی بڑی عمارتوں میں بھی کام کیا۔", "कहा जाता है कि यहाँ के कारीगरों ने मुग़ल दौर की कई बड़ी इमारतों में भी काम किया।", "craftsmen seen from far working on a large carved door, painting style", 1, {}),
  ("یہ ہنر نسل در نسل باپ سے بیٹے کو منتقل ہوتا آیا ہے۔", "यह हुनर नस्ल दर नस्ल बाप से बेटे को मुंतक़िल होता आया है।", "old man's and young man's hands carving wood together, close up", 1, {}),
  ("چنیوٹ کے بنے پلنگ، صوفے اور دروازے ملک بھر کے گھروں میں جاتے ہیں، اور شادیوں کے جہیز میں خاص طور پر پسند کیے جاتے ہیں۔", "चिनियोट के बने पलंग, सोफ़े और दरवाज़े मुल्क भर के घरों में जाते हैं, और शादियों के जहेज़ में ख़ास तौर पर पसंद किए जाते हैं।", "carved wooden bed with decorations in a bright room, warm light", 0, {}),
 ]),
 ("زمین کا خزانہ", "upbeat", [
  ("فروری دو ہزار پندرہ میں حکومت نے اعلان کیا کہ چنیوٹ کے پاس لوہے اور تانبے کے بڑے ذخیرے ملے ہیں۔", "फ़रवरी दो हज़ार पंद्रह में हुकूमत ने ऐलान किया कि चिनियोट के पास लोहे और ताँबे के बड़े ज़ख़ीरे मिले हैं।", "drilling rig in a field near rocky hills, daylight", 0, {"stamp": "2015", "hit": True}),
  ("یہ جگہ رجوعہ کہلاتی ہے، جو شہر سے تقریباً تین کلومیٹر جنوب میں ہے۔", "यह जगह रजूआ कहलाती है, जो शहर से तक़रीबन तीन किलोमीटर दक्षिण में है।", "MAP", 0, {"label": "رجوعہ", "stamp": "3 km"}),
  ("ماہرین نے یہاں زمین میں گہرے سوراخ کر کے پتھروں کے نمونے نکالے اور ان کی جانچ کی۔", "माहिरीन ने यहाँ ज़मीन में गहरे सुराख़ कर के पत्थरों के नमूने निकाले और इनकी जाँच की।", "core drill samples laid out in boxes, close up", 0, {}),
  ("اس وقت سونے کے ذخیرے کی باتیں بھی ہوئیں، مگر ایک رپورٹ کے مطابق یہ دعوے بڑھا چڑھا کر کیے گئے تھے۔", "उस वक़्त सोने के ज़ख़ीरे की बातें भी हुईं, मगर एक रिपोर्ट के मुताबिक़ यह दावे बढ़ा चढ़ा कर किए गए थे।", "rock samples in a laboratory tray with labels, close up", 0, {}),
  ("یوں چنیوٹ کی زمین کے اوپر لکڑی کا ہنر ہے، اور نیچے لوہے کا خزانہ۔", "यूँ चिनियोट की ज़मीन के ऊपर लकड़ी का हुनर है, और नीचे लोहे का ख़ज़ाना।", "split view of carved wood above and iron ore rock below, concept", 0, {}),
 ]),
 ("خدا حافظ چنیوٹ", "emotional", [
  ("ایک شہر جہاں مغل وزیر پیدا ہوا، جہاں ایک باپ کا خواب محل بن کر کھڑا ہے، اور جہاں لکڑی بولتی ہے۔", "एक शहर जहाँ मुग़ल वज़ीर पैदा हुआ, जहाँ एक बाप का ख़्वाब महल बन कर खड़ा है, और जहाँ लकड़ी बोलती है।", "ornate mansion balcony at sunset with birds", 0, {}),
  ("یہ تھا چنیوٹ۔", "यह था चिनियोट।", "river chenab at dusk with rocky hills, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road along a river at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chiniot", "https://en.wikipedia.org/wiki/Chiniot"),
 ("Wikipedia, Chiniot District (July 2009)", "https://en.wikipedia.org/wiki/Chiniot_District"),
 ("CityPopulation.de, Chiniot District (2017: 1,368,659; 2023: 1,563,024)", "https://citypopulation.de/en/pakistan/punjab/admin/735__chiniot"),
 ("District Government Chiniot, Our history (Saadullah Khan; Shahi Mosque)", "https://chiniot.punjab.gov.pk/node/64"),
 ("Wikipedia, Omar Hayat Mahal (1923–1935)", "https://en.wikipedia.org/wiki/Omar_Hayat_Mahal"),
 ("Dawn, Umar Hayat Mahal: Chiniot's dying 'wonder'", "https://www.dawn.com/news/1221723"),
 ("Daily Times, Omar Hayat Mahal: a wonder of Chiniot", "https://dailytimes.com.pk/375620/omar-hayat-mahal-a-wonder-of-chiniot/"),
 ("Dawn, Chiniot wood carving", "https://www.dawn.com/news/73236"),
 ("The News (TNS), Hidden jewel", "https://thenews.com.pk/tns/detail/710029-hidden-jewel"),
 ("Express Tribune, PM announces discovery of huge iron deposits (2015)", "https://tribune.com.pk/story/836983/entertainment"),
 ("Dawn, Chiniot reserves (gold claims exaggerated)", "https://www.dawn.com/news/1164671"),
]

build({"title": "Chiniot ki Sair: Lakri ka Jadu | چنیوٹ کی سیر: لکڑی کا جادو",
       "title_ur": "چنیوٹ کی سیر: لکڑی کا جادو", "thumb_ur": "چنیوٹ: عمر حیات محل", "place": "Chiniot, Pakistan"},
      ['31.72,72.98', 'چنیوٹ', 'PAK', 'فیصل آباد@31.42,73.08', 'جھنگ@31.27,72.32', 'سرگودھا@32.08,72.67'],
      chapters, sources, 'chiniot.json')
