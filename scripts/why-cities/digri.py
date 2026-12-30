from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("میٹھا دھواں", "mystery", [
  ("سردیوں میں جب گنے کی کٹائی ہوتی ہے، تو اس قصبے کی ایک پرانی مل کی چمنی سے دھواں اٹھنے لگتا ہے۔", "सर्दियों में जब गन्ने की कटाई होती है, तो इस क़स्बे की एक पुरानी मिल की चिमनी से धुआँ उठने लगता है।", "old sugar mill chimney with smoke at dawn, fields around", 0, S),
  ("یہ سندھ کی سب سے پرانی شوگر ملوں میں سے ایک ہے۔", "यह सिंध की सबसे पुरानी शुगर मिलों में से एक है।", "tractor trolleys loaded with sugarcane waiting at a mill gate", 0, {"hit": True}),
  ("آج ہم چلیں گے ڈگری کی سیر پر۔", "आज हम चलेंगे डिगरी की सैर पर।", "aerial view of a small sindhi town among sugarcane fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ڈگری سندھ کے ضلع میرپور خاص کا ایک قصبہ اور تعلقہ ہے۔", "डिगरी सिंध के ज़िले मीरपुर ख़ास का एक क़स्बा और तअल्लुक़ा है।", "MAP", 0, {}),
  ("یہ میرپور خاص ضلع کا دوسرا بڑا قصبہ ہے۔", "यह मीरपुर ख़ास ज़िले का दूसरा बड़ा क़स्बा है।", "small town main road with shops, people seen from far", 1, {"hit": True}),
  ("دو ہزار سترہ کی مردم شماری میں قصبے کی آبادی تقریباً چھتیس ہزار سات سو تھی، اور تازہ اعداد کے مطابق تقریباً بیالیس ہزار۔", "दो हज़ार सत्रह की मर्दुम शुमारी में क़स्बे की आबादी तक़रीबन छत्तीस हज़ार सात सौ थी, और ताज़ा आदाद के मुताबिक़ तक़रीबन बयालीस हज़ार।", "MAP", 0, {"stamp": "~41,774"}),
  ("دو ہزار تئیس میں پورے تعلقے کی آبادی تقریباً دو لاکھ پینتیس ہزار تھی۔", "दो हज़ार तेईस में पूरे तअल्लुक़े की आबादी तक़रीबन दो लाख पैंतीस हज़ार थी।", "villages among green fields and canals, aerial", 0, {"stamp": "234,578"}),
  ("یہاں سندھی سب سے زیادہ بولی جاتی ہے۔", "यहाँ सिंधी सबसे ज़्यादा बोली जाती है।", "men seen from far in sindhi caps and ajrak at a tea stall", 1, {}),
 ]),
 ("میرپور خاص کا علاقہ", "epic", [
  ("ڈگری جس ضلع میں ہے، اس کا نام میرپور خاص شہر سے ہے، جسے تالپور حکمرانوں نے اٹھارہ سو چھ میں بسایا۔", "डिगरी जिस ज़िले में है, उसका नाम मीरपुर ख़ास शहर से है, जिसे तालपुर हुक्मरानों ने अठारह सौ छह में बसाया।", "old talpur era building with domes, painting style", 0, {"stamp": "1806"}),
  ("میرپور خاص آموں کے لیے مشہور ہے، اور وہاں انیس سو پچپن سے ہر سال آموں کا میلہ لگتا ہے۔", "मीरपुर ख़ास आमों के लिए मशहूर है, और वहाँ उन्नीस सौ पचपन से हर साल आमों का मेला लगता है।", "mango festival stall with many mango varieties displayed", 0, {"stamp": "1955", "hit": True}),
  ("اور مشہور سندھڑی آم کا نام بھی اسی ضلع کے ایک تعلقے، سندھڑی، سے جڑا ہے۔", "और मशहूर सिंधड़ी आम का नाम भी इसी ज़िले के एक तअल्लुक़े, सिंधड़ी, से जुड़ा है।", "large sindhri mango cut open, close up", 0, {"label": "سندھڑی"}),
 ]),
 ("گنا اور شکر", "upbeat", [
  ("ڈگری کی سب سے مشہور جگہ ڈگری شوگر ملز ہے۔", "डिगरी की सबसे मशहूर जगह डिगरी शुगर मिल्स है।", "sugar mill machinery crushing sugarcane, close up", 0, {"label": "Digri Sugar Mills", "hit": True}),
  ("یہ سندھ کی سب سے پرانی شوگر ملوں میں سے ایک مانی جاتی ہے۔", "यह सिंध की सबसे पुरानी शुगर मिलों में से एक मानी जाती है।", "old industrial building with brick walls, sepia look", 0, {}),
  ("کٹائی کے موسم میں آس پاس کے گاؤں سے کسان اپنا گنا ٹرالیوں میں بھر کر یہاں لاتے ہیں۔", "कटाई के मौसम में आस पास के गाँव से किसान अपना गन्ना ट्रॉलियों में भर कर यहाँ लाते हैं।", "farmers seen from far loading sugarcane onto a trolley", 1, {}),
  ("کھیتوں کو پانی نہروں سے ملتا ہے، اور زمین پر گنے کے ساتھ دوسری فصلیں بھی اگتی ہیں۔", "खेतों को पानी नहरों से मिलता है, और ज़मीन पर गन्ने के साथ दूसरी फ़सलें भी उगती हैं।", "canal flowing beside tall sugarcane fields", 0, {}),
 ]),
 ("خدا حافظ ڈگری", "emotional", [
  ("ایک چھوٹا سا قصبہ، جس کی پہچان ایک پرانی شوگر مل اور گنے کے ہرے کھیت ہیں۔", "एक छोटा सा क़स्बा, जिसकी पहचान एक पुरानी शुगर मिल और गन्ने के हरे खेत हैं।", "sugarcane fields at sunset with a mill chimney", 0, {}),
  ("یہ تھا ڈگری۔", "यह था डिगरी।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Digri Tehsil (second largest town; Digri Sugar Mills)", "https://en.wikipedia.org/wiki/Digri_Tehsil"),
 ("CityPopulation.de, Digri town (2017: 36,745; latest 41,774)", "https://citypopulation.de/en/pakistan/sindh/mirpur_khas/8130102__digri"),
 ("CityPopulation.de, Digri Taluka (2023: 234,578)", "https://citypopulation.de/en/pakistan/sindh/admin/mirpur_khas/81301__digri"),
 ("Wikipedia, Mirpur Khas (1806; mango festival since 1955)", "https://en.wikipedia.org/wiki/Mirpur_Khas"),
 ("Wikipedia, Sindhri Tehsil", "https://en.wikipedia.org/wiki/Sindhri_Tehsil"),
]

build({"title": "Digri ki Sair: Ganne ka Shehar | ڈگری کی سیر: گنے کا شہر",
       "title_ur": "ڈگری کی سیر: گنے کا شہر", "thumb_ur": "ڈگری", "place": "Digri, Pakistan"},
      ['25.16,69.11', 'ڈگری', 'PAK', 'میرپور خاص@25.53,69.01', 'ٹنڈو باگو@24.79,68.97', 'حیدرآباد@25.40,68.37'],
      chapters, sources, 'digri.json')
