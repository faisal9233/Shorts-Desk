from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ہنزہ کا دل", "mystery", [
  ("برف سے ڈھکی چوٹیاں، خوبانی کے باغ، اور پہاڑ کی ڈھلوان پر ایک پرانا قلعہ۔", "बर्फ़ से ढकी चोटियाँ, ख़ूबानी के बाग़, और पहाड़ की ढलान पर एक पुराना क़िला।", "snow peaks above a valley with an old fort on a slope, morning", 0, S),
  ("یہ وادی ہنزہ ہے، اور اس کا مرکزی قصبہ یہاں ہے۔", "यह वादी हुंज़ा है, और इसका मरकज़ी क़स्बा यहाँ है।", "terraced village on a mountainside", 0, {"hit": True}),
  ("آج ہم چلیں گے کریم آباد کی سیر پر۔", "आज हम चलेंगे करीमाबाद की सैर पर।", "aerial view of a mountain town under snow peaks, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کریم آباد گلگت بلتستان میں ضلع ہنزہ کا صدر مقام ہے۔", "करीमाबाद गिलगित बल्तिस्तान में ज़िला हुंज़ा का सदर मक़ाम है।", "MAP", 0, {}),
  ("اس کی آبادی کے بارے میں ذرائع کے عدد بہت مختلف ہیں، اور سب پرانے ہیں۔ اس لیے ہم کوئی پکا عدد نہیں بتا رہے۔", "इसकी आबादी के बारे में ज़राए के अदद बहुत मुख़्तलिफ़ हैं, और सब पुराने हैं। इसलिए हम कोई पक्का अदद नहीं बता रहे।", "narrow stone lanes, people seen from behind", 1, {"hit": True}),
 ]),
 ("بلتت کا قلعہ", "epic", [
  ("کریم آباد کے اوپر بلتت قلعہ ہے، جو صدیوں تک ہنزہ کے حکمرانوں کا گھر رہا۔", "करीमाबाद के ऊपर बलतित क़िला है, जो सदियों तक हुंज़ा के हुक्मरानों का घर रहा।", "old wooden and stone fort on a hill above a valley", 0, {"label": "Baltit Fort", "hit": True}),
  ("دو ہزار چار سے یہ قلعہ یونیسکو کی ممکنہ عالمی ورثہ کی فہرست میں ہے۔", "दो हज़ार चार से यह क़िला यूनेस्को की मुमकिना आलमी विरसा की फ़ेहरिस्त में है।", "fort walls close up", 0, {"stamp": "UNESCO tentative 2004"}),
  ("ایک ثقافتی ٹرسٹ نے اس قلعے کی مرمت کی، اور کریم آباد کے پرانے حصے کو بھی سنبھالا۔", "एक सक़ाफ़ती ट्रस्ट ने इस क़िले की मरम्मत की, और करीमाबाद के पुराने हिस्से को भी सँभाला।", "restored old stone houses", 0, {}),
 ]),
 ("التت کا قلعہ", "upbeat", [
  ("قریب ہی التت کا قلعہ ہے، جسے کئی سو سال پرانا بتایا جاتا ہے۔", "क़रीब ही अलतित का क़िला है, जिसे कई सौ साल पुराना बताया जाता है।", "fort tower on a cliff above a river", 0, {"label": "Altit Fort", "hit": True}),
  ("دو ہزار گیارہ میں اسے ثقافتی ورثہ بچانے پر یونیسکو کا ایشیا پیسفک ایوارڈ ملا۔", "दो हज़ार ग्यारह में इसे सक़ाफ़ती विरसा बचाने पर यूनेस्को का एशिया पैसिफ़िक अवार्ड मिला।", "fort courtyard with apricot trees", 0, {"stamp": "2011"}),
  ("یاد رہے، گلگت کی سیر ہم پہلے کر چکے ہیں، جو یہاں سے جنوب میں ہے۔", "याद रहे, गिलगित की सैर हम पहले कर चुके हैं, जो यहाँ से जुनूब में है।", "MAP", 0, {}),
 ]),
 ("سیاحوں کی منزل", "modern", [
  ("آج کریم آباد پاکستان آنے والے سیاحوں کی ایک مشہور منزل ہے۔", "आज करीमाबाद पाकिस्तान आने वाले सय्याहों की एक मशहूर मंज़िल है।", "tourists seen from behind looking at mountains", 1, {"hit": True}),
 ]),
 ("خدا حافظ کریم آباد", "emotional", [
  ("برف پوش چوٹیوں کے نیچے، دو پرانے قلعوں والا قصبہ۔", "बर्फ़पोश चोटियों के नीचे, दो पुराने क़िलों वाला क़स्बा।", "snow peaks glowing at sunset", 0, {}),
  ("یہ تھا کریم آباد۔", "यह था करीमाबाद।", "mountain town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Karimabad, Gilgit-Baltistan (Hunza District capital)", "https://en.wikipedia.org/wiki/Karimabad,_Gilgit-Baltistan"),
 ("Wikipedia, Baltit Fort (UNESCO tentative list 2004; restoration)", "https://en.wikipedia.org/wiki/Baltit_Fort"),
 ("Wikipedia, Altit Fort (2011 UNESCO Asia-Pacific award)", "https://en.wikipedia.org/wiki/Altit_Fort"),
 ("AKDN, Conservation and development in Gilgit-Baltistan", "https://the.akdn/en/where-we-work/south-asia/pakistan/conservation-and-development-in-gilgit-baltistan-pakistan"),
]

build({"title": "Karimabad ki Sair: Hunza ka Dil | کریم آباد کی سیر: ہنزہ کا دل",
       "title_ur": "کریم آباد کی سیر: ہنزہ کا دل", "thumb_ur": "کریم آباد", "place": "Karimabad, Pakistan"},
      ['36.33,74.66', 'کریم آباد', 'PAK', 'گلگت@35.92,74.31', 'التت@36.32,74.68', 'علی آباد@36.31,74.62'],
      chapters, sources, 'karimabad.json')
