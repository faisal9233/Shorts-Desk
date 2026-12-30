from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ہاکی کی نرسری", "mystery", [
  ("شام ہوتے ہی ایک کچے میدان میں بچے ہاکی اسٹکس لے کر جمع ہو جاتے ہیں۔", "शाम होते ही एक कच्चे मैदान में बच्चे हॉकी स्टिक्स ले कर जमा हो जाते हैं।", "kids seen from far playing field hockey on a dusty ground at sunset", 1, S),
  ("گیند کی آواز، دوڑتے قدم، اور ایک ہی خواب، پاکستان کی ٹیم۔", "गेंद की आवाज़, दौड़ते क़दम, और एक ही ख़्वाब, पाकिस्तान की टीम।", "hockey stick hitting a ball, close up, dust flying", 0, {"hit": True}),
  ("اس چھوٹے سے شہر نے پاکستان کو سب سے زیادہ ہاکی کھلاڑی دیے ہیں۔", "इस छोटे से शहर ने पाकिस्तान को सबसे ज़्यादा हॉकी खिलाड़ी दिए हैं।", "old hockey trophies and medals in a glass cabinet", 0, {}),
  ("آج ہم چلیں گے گوجرہ کی سیر پر۔", "आज हम चलेंगे गोजरा की सैर पर।", "aerial view of a small punjab city among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("گوجرہ پنجاب کے ضلع ٹوبہ ٹیک سنگھ کی ایک تحصیل اور شہر ہے، فیصل آباد کے جنوب مغرب میں۔", "गोजरा पंजाब के ज़िले टोबा टेक सिंह की एक तहसील और शहर है, फ़ैसलाबाद के दक्षिण पच्छिम में।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ چودہ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख चौदह हज़ार थी।", "busy city bazaar with shops, people seen from far", 1, {"stamp": "214,349", "hit": True}),
  ("دو ہزار سترہ میں پوری تحصیل کی آبادی تقریباً چھ لاکھ چھپن ہزار تھی۔", "दो हज़ार सत्रह में पूरी तहसील की आबादी तक़रीबन छह लाख छप्पन हज़ार थी।", "villages among wheat fields, aerial", 0, {"stamp": "656,007"}),
 ]),
 ("منڈی کا شہر", "epic", [
  ("گوجرہ اٹھارہ سو چھیانوے میں انگریز دور میں بسایا گیا۔", "गोजरा अठारह सौ छियानवे में अंग्रेज़ दौर में बसाया गया।", "colonial era grain market with brick buildings, sepia look", 0, {"stamp": "1896", "hit": True}),
  ("یہ نہری کالونیوں کے زمانے میں فصلوں کی منڈی کے طور پر بنا، جہاں آس پاس کے کسان اپنی پیداوار بیچتے تھے۔", "यह नहरी कॉलोनियों के ज़माने में फ़सलों की मंडी के तौर पर बना, जहाँ आस पास के किसान अपनी पैदावार बेचते थे।", "bullock carts loaded with grain sacks at a market, sepia painting style", 0, {}),
  ("انیس سو سینتالیس کے بعد یہاں کے ہندو اور سکھ بھارت چلے گئے، اور بھارت سے آنے والے مسلمان یہاں آباد ہوئے۔", "उन्नीस सौ सैंतालीस के बाद यहाँ के हिंदू और सिख भारत चले गए, और भारत से आने वाले मुसलमान यहाँ आबाद हुए।", "refugees seen from far arriving by train, sepia", 1, {"stamp": "1947"}),
  ("انیس سو بیاسی میں ٹوبہ ٹیک سنگھ کو الگ ضلع بنایا گیا، اور گوجرہ اس کی ایک تحصیل بنا۔", "उन्नीस सौ बयासी में टोबा टेक सिंह को अलग ज़िला बनाया गया, और गोजरा इसकी एक तहसील बना।", "MAP", 0, {"stamp": "1982"}),
 ]),
 ("ہاکی کا شہر", "upbeat", [
  ("گوجرہ کو پاکستان ہاکی کی نرسری کہا جاتا ہے۔", "गोजरा को पाकिस्तान हॉकी की नर्सरी कहा जाता है।", "hockey players seen from far training on a green turf at dawn", 1, {"label": "ہاکی کی نرسری", "hit": True}),
  ("ڈان اخبار کے مطابق قومی ٹیموں کو سب سے زیادہ ہاکی کھلاڑی اسی شہر نے دیے ہیں۔", "डॉन अख़बार के मुताबिक़ क़ौमी टीमों को सबसे ज़्यादा हॉकी खिलाड़ी इसी शहर ने दिए हैं।", "old newspaper page with hockey photos, sepia close up", 0, {}),
  ("ایک ذریعے کے مطابق یہاں سے ایک سو بارہ کھلاڑی بین الاقوامی سطح تک پہنچے۔", "एक ज़रिये के मुताबिक़ यहाँ से एक सौ बारह खिलाड़ी बैन उल अक़वामी सतह तक पहुँचे।", "pakistan green hockey jersey hanging on a wall", 0, {"stamp": "112"}),
  ("یہ سب ایک سکول کے فزیکل ٹریننگ استاد سے شروع ہوا، جس نے بچوں کو ہاکی کھیلنا سکھایا۔", "यह सब एक स्कूल के फ़िज़िकल ट्रेनिंग उस्ताद से शुरू हुआ, जिसने बच्चों को हॉकी खेलना सिखाया।", "teacher seen from behind coaching children with hockey sticks, warm light", 1, {}),
  ("آج بھی یہاں کے بچے اسی خواب کے ساتھ میدان میں اترتے ہیں۔", "आज भी यहाँ के बच्चे इसी ख़्वाब के साथ मैदान में उतरते हैं।", "kids seen from far running with hockey sticks on a field", 1, {}),
 ]),
 ("خدا حافظ گوجرہ", "emotional", [
  ("ایک منڈی کا شہر، جو ہاکی کے کھلاڑیوں کی وجہ سے پورے ملک میں پہچانا جاتا ہے۔", "एक मंडी का शहर, जो हॉकी के खिलाड़ियों की वजह से पूरे मुल्क में पहचाना जाता है।", "empty hockey ground at sunset", 0, {}),
  ("یہ تھا گوجرہ۔", "यह था गोजरा।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gojra (1896; 2023: 214,349; 112 international players)", "https://en.wikipedia.org/wiki/Gojra"),
 ("Wikipedia, Gojra Tehsil (2017: 656,007)", "https://en.wikipedia.org/wiki/Gojra_Tehsil"),
 ("Dawn, Hockey: how Gojra became great", "https://www.dawn.com/news/1435509"),
 ("Dawn, Hockey: the 'ustad' of Gojra", "https://dawn.com/news/1746563"),
 ("Wikipedia, Toba Tek Singh District (1982)", "https://en.wikipedia.org/wiki/Toba_Tek_Singh_District"),
]

build({"title": "Gojra ki Sair: Hockey ki Nursery | گوجرہ کی سیر: ہاکی کی نرسری",
       "title_ur": "گوجرہ کی سیر: ہاکی کی نرسری", "thumb_ur": "گوجرہ: ہاکی", "place": "Gojra, Pakistan"},
      ['31.15,72.68', 'گوجرہ', 'PAK', 'ٹوبہ ٹیک سنگھ@30.97,72.48', 'فیصل آباد@31.42,73.08', 'جھنگ@31.27,72.32'],
      chapters, sources, 'gojra.json')
