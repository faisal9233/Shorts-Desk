from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ریگستان کے کنارے", "mystery", [
  ("سندھ کے ضلع سانگھڑ میں ایک طرف ہرے بھرے کپاس کے کھیت ہیں، اور دوسری طرف ریت کے ٹیلوں والا اچھڑو تھر۔", "सिंध के ज़िले साँघड़ में एक तरफ़ हरे भरे कपास के खेत हैं, और दूसरी तरफ़ रेत के टीलों वाला अछड़ो थर।", "green cotton fields meeting white sand dunes, aerial, morning", 0, S),
  ("اسی ضلع میں ایک چھوٹا سا قصبہ ہے، جس کی تحصیل کی آبادی پچیس سال میں تقریباً دوگنی ہو گئی۔", "इसी ज़िले में एक छोटा सा क़स्बा है, जिसकी तहसील की आबादी पच्चीस साल में तक़रीबन दोगुनी हो गई।", "small sindhi town with low houses and palm trees, afternoon", 0, {"hit": True}),
  ("آج ہم چلیں گے سنجھورو کی سیر پر۔", "आज हम चलेंगे संझोरो की सैर पर।", "aerial view of a small town among cotton fields and canals, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("سنجھورو سندھ کے ضلع سانگھڑ کا ایک قصبہ اور تعلقہ ہے۔", "संझोरो सिंध के ज़िले साँघड़ का एक क़स्बा और तअल्लुक़ा है।", "MAP", 0, {}),
  ("یہ سانگھڑ شہر سے تقریباً بارہ کلومیٹر مغرب میں ہے۔", "यह साँघड़ शहर से तक़रीबन बारह किलोमीटर मग़रिब में है।", "MAP", 0, {"stamp": "~12 km"}),
  ("دو ہزار تئیس کی مردم شماری میں تعلقے کی آبادی تقریباً تین لاکھ پچپن ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में तअल्लुक़े की आबादी तक़रीबन तीन लाख पचपन हज़ार थी।", "villages among fields and canals, aerial", 0, {"stamp": "354,709", "hit": True}),
  ("انیس سو اٹھانوے میں یہ تقریباً دو لاکھ تھی، اور دو ہزار سترہ میں تین لاکھ سترہ ہزار۔", "उन्नीस सौ अट्ठानवे में यह तक़रीबन दो लाख थी, और दो हज़ार सत्रह में तीन लाख सत्रह हज़ार।", "MAP", 0, {"stamp": "1998: 199,474"}),
  ("ان میں سے تقریباً ساٹھ ہزار لوگ شہری علاقوں میں رہتے ہیں، اور باقی دیہات میں۔", "इनमें से तक़रीबन साठ हज़ार लोग शहरी इलाक़ों में रहते हैं, और बाक़ी देहात में।", "village courtyard with women seen from far working, warm light", 1, {"stamp": "59,834"}),
  ("تعلقے کا رقبہ تقریباً نو سو سات مربع کلومیٹر ہے، اور یہ آٹھ یونین کونسلوں میں بٹا ہے۔", "तअल्लुक़े का रक़बा तक़रीबन नौ सौ सात मुरब्बा किलोमीटर है, और यह आठ यूनियन कौंसिलों में बटा है।", "MAP", 0, {"stamp": "907 km² · 8 UC"}),
  ("انیس سو اکتالیس میں سنجھورو تعلقہ نواب شاہ ضلع کا حصہ تھا۔", "उन्नीस सौ इकतालीस में संझोरो तअल्लुक़ा नवाबशाह ज़िले का हिस्सा था।", "old census register page, sepia close up", 0, {"stamp": "1941"}),
 ]),
 ("کپاس کا ضلع", "upbeat", [
  ("سانگھڑ ضلع سندھ میں کپاس کے بڑے علاقوں میں سے ایک ہے۔", "साँघड़ ज़िला सिंध में कपास के बड़े इलाक़ों में से एक है।", "cotton pickers seen from far in colorful clothes, golden light", 1, {"label": "کپاس", "hit": True}),
  ("ایک رپورٹ کے مطابق دو ہزار اٹھارہ انیس میں ضلع میں تقریباً پانچ لاکھ ستائیس ہزار گانٹھیں کپاس پیدا ہوئی۔", "एक रिपोर्ट के मुताबिक़ दो हज़ार अठारह उन्नीस में ज़िले में तक़रीबन पाँच लाख सत्ताईस हज़ार गाँठें कपास पैदा हुई।", "cotton bales stacked high in a yard", 0, {"stamp": "526,886 bales"}),
  ("کبھی سانگھڑ سندھ کا سب سے زیادہ کپاس پیدا کرنے والا ضلع تھا۔", "कभी साँघड़ सिंध का सबसे ज़्यादा कपास पैदा करने वाला ज़िला था।", "MAP", 0, {}),
  ("کھیتوں کو پانی نارا نہر اور اس کی شاخوں سے ملتا ہے۔", "खेतों को पानी नारा नहर और इसकी शाख़ों से मिलता है।", "wide canal with water flowing through flat land, aerial", 0, {"label": "نارا نہر"}),
 ]),
 ("چوٹیاری کی کہانی", "sad", [
  ("ضلع میں چوٹیاری کا آبی ذخیرہ ہے، جو اچھڑو تھر کے کنارے پر بنایا گیا۔", "ज़िले में चोटियारी का आबी ज़ख़ीरा है, जो अछड़ो थर के किनारे पर बनाया गया।", "large reservoir at the edge of a sandy desert, aerial", 0, {"label": "چوٹیاری", "hit": True}),
  ("یہ دو ہزار دو تین کے آس پاس مکمل ہوا، اور اسے نارا نہر کی شاخ رانٹو نہر سے بھرا جاتا ہے۔", "यह दो हज़ार दो तीन के आस पास मुकम्मल हुआ, और इसे नारा नहर की शाख़ रांटो नहर से भरा जाता है।", "canal gates releasing water into a reservoir", 0, {"stamp": "2002–03"}),
  ("یہ ذخیرہ مکھی اور باقر جیسی قدرتی جھیلوں اور مکھی کے جنگل کی جگہ پر بنا، جہاں پرندے، رینگنے والے جانور اور ہرن رہتے تھے۔", "यह ज़ख़ीरा मक्खी और बाक़र जैसी क़ुदरती झीलों और मक्खी के जंगल की जगह पर बना, जहाँ परिंदे, रेंगने वाले जानवर और हिरन रहते थे।", "natural wetland with reeds, birds and trees, morning mist", 0, {}),
  ("رپورٹوں کے مطابق ذخیرے سے رسنے والے پانی نے آس پاس کی کپاس کی زمین کو سیم اور تھور سے نقصان پہنچایا۔", "रिपोर्टों के मुताबिक़ ज़ख़ीरे से रिसने वाले पानी ने आस पास की कपास की ज़मीन को सेम और थूर से नुक़सान पहुँचाया।", "salt crusted waterlogged field with dead plants, grey light", 0, {}),
  ("یہ کہانی دکھاتی ہے کہ پانی کے بڑے منصوبے سوچ سمجھ کر نہ بنیں تو فائدے کے ساتھ نقصان بھی لاتے ہیں۔", "यह कहानी दिखाती है कि पानी के बड़े मंसूबे सोच समझ कर न बनें तो फ़ायदे के साथ नुक़सान भी लाते हैं।", "farmer seen from behind looking at damaged land at dusk", 1, {}),
 ]),
 ("خدا حافظ سنجھورو", "emotional", [
  ("ایک چھوٹا قصبہ، جو ریگستان اور کپاس کے کھیتوں کے بیچ بسا ہے، اور پانی کے سہارے جیتا ہے۔", "एक छोटा क़स्बा, जो रेगिस्तान और कपास के खेतों के बीच बसा है, और पानी के सहारे जीता है।", "sunset over cotton fields with dunes in the distance", 0, {}),
  ("یہ تھا سنجھورو۔", "यह था संझोरो।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Sinjhoro (~12 km west of Sanghar)", "https://en.wikipedia.org/wiki/Sinjhoro"),
 ("Wikipedia, Sinjhoro Tehsil (907 km²; 8 UCs)", "https://en.wikipedia.org/wiki/Sinjhoro_Tehsil"),
 ("CityPopulation.de, Sinjhoro Taluka (1998–2023)", "https://citypopulation.de/en/pakistan/sindh/admin/sanghar/81605__sinjhoro"),
 ("Wikipedia, Sanghar District (1941 taluks)", "https://en.wikipedia.org/wiki/Sanghar_District"),
 ("Dawn, Sanghar's white lint losing its stronghold", "https://www.dawn.com/news/1616459"),
 ("Dawn, Sindh's man-made Chotiari reservoir turns into environmental disaster", "https://www.dawn.com/news/1521319"),
 ("Wikipedia, Chotiari Dam", "https://en.wikipedia.org/wiki/Chotiari_Dam"),
 ("Dawn, Chotiari Dam: a rare ecosystem that must be protected", "https://dawn.com/news/1139407"),
]

build({"title": "Sinjhoro ki Sair: Registan ke Kinare | سنجھورو کی سیر: ریگستان کے کنارے",
       "title_ur": "سنجھورو کی سیر: ریگستان کے کنارے", "thumb_ur": "سنجھورو", "place": "Sinjhoro, Pakistan"},
      ['26.03,68.81', 'سنجھورو', 'PAK', 'سانگھڑ@26.05,68.95', 'نواب شاہ@26.24,68.41', 'میرپور خاص@25.53,69.01'],
      chapters, sources, 'sinjhoro.json')
