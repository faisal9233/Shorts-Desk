from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("جڑوں والی جگہ", "mystery", [
  ("ایک بہت بڑا برگد کا درخت، جس کی جڑیں شاخوں سے لٹک کر زمین تک پہنچتی ہیں۔", "एक बहुत बड़ा बरगद का दरख़्त, जिसकी जड़ें शाख़ों से लटक कर ज़मीन तक पहुँचती हैं।", "huge banyan tree with hanging aerial roots, soft morning light", 0, S),
  ("کہا جاتا ہے کہ ایک شہر کا نام انہی جڑوں سے نکلا۔", "कहा जाता है कि एक शहर का नाम इन्हीं जड़ों से निकला।", "close up of banyan roots touching the ground", 0, {"hit": True}),
  ("آج ہم چلیں گے جڑانوالہ کی سیر پر۔", "आज हम चलेंगे जड़ाँवाला की सैर पर।", "aerial view of a punjab town among green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جڑانوالہ پنجاب کے ضلع فیصل آباد کی ایک تحصیل اور شہر ہے۔", "जड़ाँवाला पंजाब के ज़िले फ़ैसलाबाद की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ اکہتر ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख इकहत्तर हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "170,872", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً ایک لاکھ اکیاون ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन एक लाख इक्यावन हज़ार थी।", "MAP", 0, {"stamp": "2017: 150,699"}),
  ("اور دو ہزار سترہ میں پوری تحصیل کی آبادی تقریباً چودہ لاکھ بانوے ہزار تھی۔", "और दो हज़ार सत्रह में पूरी तहसील की आबादी तक़रीबन चौदह लाख बानवे हज़ार थी।", "villages among sugarcane and wheat fields, aerial", 0, {"stamp": "1,492,276"}),
 ]),
 ("نہری کالونی", "epic", [
  ("انیسویں صدی کے آخر میں انگریزوں نے دریائے چناب سے لوئر چناب نہر نکالی۔", "उन्नीसवीं सदी के आख़िर में अंग्रेज़ों ने दरियाए चनाब से लोअर चनाब नहर निकाली।", "colonial era canal with brick headworks, sepia photograph look", 0, {"label": "Lower Chenab Canal", "hit": True}),
  ("اٹھارہ سو بانوے سے انیس سو پانچ کے بیچ بنجر ساندل بار کو آباد کیا گیا، اور یوں چناب کالونی بنی۔", "अठारह सौ बानवे से उन्नीस सौ पाँच के बीच बंजर सांदल बार को आबाद किया गया, और यूँ चनाब कॉलोनी बनी।", "settlers seen from far plowing new land beside a canal, sepia", 1, {"stamp": "1892–1905"}),
  ("اسی منصوبے میں لائلپور بسا، جسے آج فیصل آباد کہتے ہیں۔", "इसी मंसूबे में लायलपुर बसा, जिसे आज फ़ैसलाबाद कहते हैं।", "old clock tower in the middle of a market, sepia", 0, {}),
  ("جڑانوالہ بھی اسی دور میں نہر کے کنارے ایک منڈی کے طور پر بنا۔ ذرائع اس کا سال اٹھارہ سو اٹھانوے یا انیس سو آٹھ بتاتے ہیں۔", "जड़ाँवाला भी इसी दौर में नहर के किनारे एक मंडी के तौर पर बना। ज़राए इसका साल अठारह सौ अट्ठानवे या उन्नीस सौ आठ बताते हैं।", "MAP", 0, {"stamp": "1898 / 1908"}),
 ]),
 ("کھیتوں کا مرکز", "upbeat", [
  ("آج جڑانوالہ آس پاس کے سینکڑوں گاؤں کی منڈی ہے۔", "आज जड़ाँवाला आस पास के सैंकड़ों गाँव की मंडी है।", "grain market with trolleys and sacks, people seen from far", 1, {"hit": True}),
  ("نہری پانی کی وجہ سے یہاں کی زمین بہت زرخیز ہے، اور گنا، گندم اور کپاس اگتی ہے۔", "नहरी पानी की वजह से यहाँ की ज़मीन बहुत ज़रख़ेज़ है, और गन्ना, गेहूँ और कपास उगती है।", "sugarcane field beside a canal, golden light", 0, {}),
  ("فیصل آباد کے قریب ہونے کی وجہ سے یہاں کے بہت سے لوگ ٹیکسٹائل کی صنعت سے بھی جڑے ہیں۔", "फ़ैसलाबाद के क़रीब होने की वजह से यहाँ के बहुत से लोग टेक्सटाइल की सनअत से भी जुड़े हैं।", "textile looms in a factory, close up", 0, {}),
 ]),
 ("خدا حافظ جڑانوالہ", "emotional", [
  ("ایک شہر جو نہر کے کنارے بسا، اور جس کا نام ایک پرانے درخت کی جڑوں سے جڑا ہے۔", "एक शहर जो नहर के किनारे बसा, और जिसका नाम एक पुराने दरख़्त की जड़ों से जुड़ा है।", "banyan tree at sunset beside a canal", 0, {}),
  ("یہ تھا جڑانوالہ۔", "यह था जड़ाँवाला।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jaranwala", "https://en.wikipedia.org/wiki/Jaranwala"),
 ("CityPopulation.de, Jaranwala (2017: 150,699; 2023: 170,872)", "https://citypopulation.de/en/pakistan/punjab/faisalabad/7070606__jarānwāla"),
 ("Wikipedia, Jaranwala Tehsil (2017: 1,492,276)", "https://en.wikipedia.org/wiki/Jaranwala_Tehsil"),
 ("Wikipedia, Faisalabad District (Lower Chenab Colony 1892–1905)", "https://en.wikipedia.org/wiki/Faisalabad_District"),
 ("Jaranwala community page (name; 1898/1908)", "https://jaranwala.pages.dev/"),
]

build({"title": "Jaranwala ki Sair: Nehar ka Shehar | جڑانوالہ کی سیر: نہر کا شہر",
       "title_ur": "جڑانوالہ کی سیر: نہر کا شہر", "thumb_ur": "جڑانوالہ", "place": "Jaranwala, Pakistan"},
      ['31.33,73.42', 'جڑانوالہ', 'PAK', 'فیصل آباد@31.42,73.08', 'ننکانہ صاحب@31.45,73.71', 'سمندری@31.06,72.95'],
      chapters, sources, 'jaranwala.json')
