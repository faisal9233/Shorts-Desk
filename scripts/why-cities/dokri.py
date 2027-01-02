from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پرانے شہر کا پڑوسی", "mystery", [
  ("پکی اینٹوں کی گلیاں، کنویں اور ایک بڑا تالاب۔ یہ سب تقریباً ساڑھے چار ہزار سال پرانا ہے۔", "पक्की ईंटों की गलियाँ, कुएँ और एक बड़ा तालाब। यह सब तक़रीबन साढ़े चार हज़ार साल पुराना है।", "ancient brick ruins of an indus valley city with a great bath, morning light", 0, {**S, "stamp": "~4,500 سال"}),
  ("یہ موئن جو دڑو ہے۔ اور اس کے قریب ایک چھوٹا سا آج کا قصبہ ہے۔", "यह मोएन जो दड़ो है। और इसके क़रीब एक छोटा सा आज का क़स्बा है।", "small modern sindh town near ancient ruins, aerial", 0, {"label": "موئن جو دڑو", "hit": True}),
  ("آج ہم چلیں گے دوکری کی سیر پر۔", "आज हम चलेंगे दोकरी की सैर पर।", "aerial view of a small town among rice fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("دوکری سندھ کے ضلع لاڑکانہ کا ایک قصبہ اور تعلقے کا صدر مقام ہے۔", "दोकरी सिंध के ज़िले लाड़काना का एक क़स्बा और तअल्लुक़े का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں قصبے کی آبادی تقریباً ستائیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में क़स्बे की आबादी तक़रीबन सत्ताईस हज़ार थी।", "small town street with shops, people seen from far", 1, {"stamp": "27,125", "hit": True}),
  ("اور پورے دوکری تعلقے کی آبادی تقریباً دو لاکھ ستاون ہزار۔", "और पूरे दोकरी तअल्लुक़े की आबादी तक़रीबन दो लाख सत्तावन हज़ार।", "villages among rice fields, aerial", 0, {"stamp": "257,394"}),
  ("موئن جو دڑو کا ہوائی اڈہ لاڑکانہ سے تقریباً اٹھائیس کلومیٹر جنوب میں، اور دوکری سے صرف تقریباً پانچ کلومیٹر دور ہے۔", "मोएन जो दड़ो का हवाई अड्डा लाड़काना से तक़रीबन अट्ठाईस किलोमीटर दक्षिण में, और दोकरी से सिर्फ़ तक़रीबन पाँच किलोमीटर दूर है।", "MAP", 0, {"stamp": "~5 km"}),
 ]),
 ("ہزاروں سال پرانا پڑوس", "epic", [
  ("موئن جو دڑو وادی سندھ کی تہذیب کے سب سے بڑے شہروں میں سے ایک تھا۔", "मोएन जो दड़ो वादी ए सिंध की तहज़ीब के सबसे बड़े शहरों में से एक था।", "ancient city reconstruction with brick houses and streets, painting style", 0, {"hit": True}),
  ("اس کی گلیاں سیدھی تھیں، گھروں میں نالیاں تھیں، اور شہر میں ایک بڑا غسل خانہ تھا۔", "इसकी गलियाँ सीधी थीं, घरों में नालियाँ थीं, और शहर में एक बड़ा ग़ुस्ल ख़ाना था।", "ancient brick drain along a street, close up", 0, {"label": "Great Bath"}),
  ("آج یہ یونیسکو کا عالمی ورثہ ہے، اور اس کے کھنڈر دیکھنے لوگ دور دور سے آتے ہیں۔", "आज यह यूनेस्को का आलमी विरसा है, और इसके खंडर देखने लोग दूर दूर से आते हैं।", "visitors seen from far walking among ancient ruins", 1, {"label": "UNESCO"}),
  ("یاد رہے، کوٹ ڈیجی کی پرانی تہذیب کا ذکر ہم خیرپور کی سیر میں کر چکے ہیں۔", "याद रहे, कोट डीजी की पुरानी तहज़ीब का ज़िक्र हम ख़ैरपुर की सैर में कर चुके हैं।", "old fort on a hill in sindh", 0, {}),
 ]),
 ("چاول کے کھیت", "upbeat", [
  ("آج کا دوکری کھیتی باڑی کا علاقہ ہے، اور لاڑکانہ کا یہ حصہ چاول کے لیے جانا جاتا ہے۔", "आज का दोकरी खेती बाड़ी का इलाक़ा है, और लाड़काना का यह हिस्सा चावल के लिए जाना जाता है।", "flooded rice paddies with farmers seen from far", 1, {"hit": True}),
  ("دریائے سندھ کا پانی آج بھی اس زمین کو زندگی دیتا ہے، جیسے ہزاروں سال پہلے دیتا تھا۔", "दरियाए सिंध का पानी आज भी इस ज़मीन को ज़िंदगी देता है, जैसे हज़ारों साल पहले देता था।", "river indus with green banks, aerial", 0, {}),
 ]),
 ("خدا حافظ دوکری", "emotional", [
  ("ایک چھوٹا سا قصبہ، جس کا پڑوسی دنیا کے سب سے پرانے شہروں میں سے ایک ہے۔", "एक छोटा सा क़स्बा, जिसका पड़ोसी दुनिया के सबसे पुराने शहरों में से एक है।", "ancient ruins at sunset", 0, {}),
  ("یہ تھا دوکری۔", "यह था दोकरी।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("CityPopulation.de, Dokri town (2023: 27,125)", "https://citypopulation.de/en/pakistan/sindh/larkana/8110204__dokri"),
 ("CityPopulation.de, Dokri taluka (2023: 257,394)", "https://www.citypopulation.de/en/pakistan/sindh/admin/larkana/81102__dokri"),
 ("Wikipedia, Larkana District (Moenjodaro airport ~5 km from Dokri)", "https://en.wikipedia.org/wiki/Larkana_District"),
 ("Wikipedia, Dokri", "https://en.wikipedia.org/wiki/Dokri"),
 ("UNESCO, Archaeological Ruins at Moenjodaro", "https://whc.unesco.org/en/list/138/"),
]

build({"title": "Dokri ki Sair: Mohenjo-daro ka Parosi | دوکری کی سیر: موئن جو دڑو کا پڑوسی",
       "title_ur": "دوکری کی سیر: موئن جو دڑو کا پڑوسی", "thumb_ur": "دوکری", "place": "Dokri, Pakistan"},
      ['27.37,68.10', 'دوکری', 'PAK', 'لاڑکانہ@27.56,68.21', 'موئن جو دڑو@27.33,68.14', 'دادو@26.73,67.78'],
      chapters, sources, 'dokri.json')
