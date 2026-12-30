from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پانی کے نیچے شہر", "mystery", [
  ("جب جھیل کا پانی کم ہوتا ہے، تو اس کی تہہ سے پرانی گلیاں اور ٹوٹی دیواریں نکل آتی ہیں۔", "जब झील का पानी कम होता है, तो उसकी तह से पुरानी गलियाँ और टूटी दीवारें निकल आती हैं।", "ruins of old walls emerging from a lake bed at low water, morning mist", 0, S),
  ("یہ ایک پورا شہر تھا، جو ایک ڈیم کی جھیل میں ڈوب گیا۔", "यह एक पूरा शहर था, जो एक डैम की झील में डूब गया।", "huge reservoir lake with hills around, aerial", 0, {"hit": True}),
  ("آج ہم چلیں گے میرپور کی سیر پر، آزاد کشمیر میں۔", "आज हम चलेंगे मीरपुर की सैर पर, आज़ाद कश्मीर में।", "aerial view of a modern city beside a large lake, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("میرپور آزاد کشمیر کا دوسرا بڑا شہر ہے، منگلا جھیل کے کنارے۔", "मीरपुर आज़ाद कश्मीर का दूसरा बड़ा शहर है, मंगला झील के किनारे।", "MAP", 0, {"hit": True}),
  ("یاد رہے، آزاد کشمیر کے مظفرآباد کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, आज़ाद कश्मीर के मुज़फ़्फ़राबाद की सैर हम पहले कर चुके हैं।", "mountain city with rivers meeting", 0, {}),
  ("آج کا میرپور ایک نیا شہر ہے، جسے سرکاری طور پر نیو میرپور سٹی کہا جاتا ہے۔", "आज का मीरपुर एक नया शहर है, जिसे सरकारी तौर पर न्यू मीरपुर सिटी कहा जाता है।", "wide roads and modern houses, aerial", 0, {"label": "New Mirpur City"}),
 ]),
 ("منگلا ڈیم", "sad", [
  ("منگلا ڈیم دریائے جہلم پر انیس سو اکسٹھ سے انیس سو پینسٹھ کے بیچ بنا۔", "मंगला डैम दरियाए जेहलम पर उन्नीस सौ इकसठ से उन्नीस सौ पैंसठ के बीच बना।", "huge earth dam with spillway, aerial", 0, {"stamp": "1961–1965", "hit": True}),
  ("جب جھیل بھری، تو پرانا میرپور شہر اور سینکڑوں گاؤں پانی میں ڈوب گئے۔", "जब झील भरी, तो पुराना मीरपुर शहर और सैंकड़ों गाँव पानी में डूब गए।", "water slowly covering empty village houses, no people", 0, {}),
  ("ایک ذریعے کے مطابق ایک لاکھ دس ہزار سے زیادہ لوگوں کو اپنے گھر چھوڑنے پڑے۔", "एक ज़रिये के मुताबिक़ एक लाख दस हज़ार से ज़्यादा लोगों को अपने घर छोड़ने पड़े।", "families seen from far leaving a village with belongings, sepia", 1, {"stamp": "110,000+"}),
  ("ان کے لیے جھیل کے کنارے نیا میرپور بسایا گیا۔", "उनके लिए झील के किनारे नया मीरपुर बसाया गया।", "new town being built on a hillside near a lake, sepia", 0, {}),
 ]),
 ("لٹل انگلینڈ", "upbeat", [
  ("اسی دور میں میرپور کے بہت سے لوگ برطانیہ جا کر بس گئے۔", "इसी दौर में मीरपुर के बहुत से लोग बरतानिया जा कर बस गए।", "airplane taking off at dusk", 0, {"hit": True}),
  ("آج برطانیہ میں بسنے والے پاکستانیوں میں ایک بڑی تعداد میرپوری ہے۔", "आज बरतानिया में बसने वाले पाकिस्तानियों में एक बड़ी तादाद मीरपुरी है।", "street in an english town with south asian shops, people seen from far", 1, {}),
  ("اسی لیے میرپور کو کبھی کبھی لٹل انگلینڈ بھی کہا جاتا ہے۔", "इसी लिए मीरपुर को कभी कभी लिटिल इंग्लैंड भी कहा जाता है।", "big modern houses on a hillside", 0, {"label": "Little England"}),
  ("یہاں کی دکانوں میں برطانوی چیزیں ملتی ہیں، اور کئی دکانیں پاؤنڈ بھی قبول کرتی ہیں۔", "यहाँ की दुकानों में बरतानवी चीज़ें मिलती हैं, और कई दुकानें पाउंड भी क़बूल करती हैं।", "shop shelves with imported goods", 0, {"stamp": "£"}),
 ]),
 ("خدا حافظ میرپور", "emotional", [
  ("ایک شہر جو ایک بار ڈوبا، پھر جھیل کے کنارے نئے سرے سے کھڑا ہوا۔", "एक शहर जो एक बार डूबा, फिर झील के किनारे नए सिरे से खड़ा हुआ।", "mangla lake at sunset", 0, {}),
  ("یہ تھا میرپور۔", "यह था मीरपुर।", "city at dusk by a lake, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "lakeside road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Mirpur, Azad Kashmir (New Mirpur City; Little England; pound sterling)", "https://en.wikipedia.org/wiki/Mirpur,_Azad_Kashmir"),
 ("Wikipedia, Mangla Dam (1961–1965)", "https://en.wikipedia.org/wiki/Mangla_Dam"),
 ("The Friday Times, A city under water", "https://thefridaytimes.com/26-Jan-2018/a-city-under-water"),
 ("Wikipedia, Mirpuri diaspora", "https://en.wikipedia.org/wiki/Mirpuri_diaspora"),
]

build({"title": "Mirpur ki Sair: Doobay Shehar ki Kahani | میرپور کی سیر: ڈوبے شہر کی کہانی",
       "title_ur": "میرپور کی سیر: ڈوبے شہر کی کہانی", "thumb_ur": "میرپور: لٹل انگلینڈ", "place": "Mirpur (AJK), Pakistan"},
      ['33.15,73.75', 'میرپور', 'PAK', 'منگلا@33.14,73.64', 'جہلم@32.94,73.73', 'مظفرآباد@34.37,73.47'],
      chapters, sources, 'mirpurajk.json')
