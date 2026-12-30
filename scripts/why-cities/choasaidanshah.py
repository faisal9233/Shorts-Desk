from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("نمک کے پہاڑوں میں مندر", "mystery", [
  ("نمک کے پہاڑوں کی چٹانیں، ایک سبز تالاب، اور اس کے گرد صدیوں پرانے پتھر کے مندر۔", "नमक के पहाड़ों की चट्टानें, एक सब्ज़ तालाब, और उसके गिर्द सदियों पुराने पत्थर के मंदिर।", "ancient stone temples around a green pond in rocky hills, morning", 0, S),
  ("یہ کٹاس راج ہے۔ اور اس کے پاس ایک قصبہ۔", "यह कटास राज है। और उसके पास एक क़स्बा।", "temple towers against hills", 0, {"label": "Katas Raj", "hit": True}),
  ("آج ہم چلیں گے چوآ سیدن شاہ کی سیر پر۔", "आज हम चलेंगे चोआ सैदन शाह की सैर पर।", "aerial view of a town in green hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چوآ سیدن شاہ پنجاب کے ضلع چکوال کا ایک قصبہ اور تحصیل کا صدر مقام ہے۔ انیس سو ترانوے میں اسے سب ڈویژن کا درجہ ملا۔", "चोआ सैदन शाह पंजाब के ज़िले चकवाल का एक क़स्बा और तहसील का सदर मक़ाम है। उन्नीस सौ तिरानवे में इसे सब डिवीज़न का दर्जा मिला।", "MAP", 0, {"stamp": "1993"}),
  ("دو ہزار تئیس کی مردم شماری میں تحصیل کی آبادی تقریباً ایک لاکھ ساڑھے سڑسٹھ ہزار تھی۔ اس میں سے تقریباً اکتالیس ہزار شہری ہیں۔", "दो हज़ार तेईस की मर्दुम शुमारी में तहसील की आबादी तक़रीबन एक लाख साढ़े सड़सठ हज़ार थी। इसमें से तक़रीबन इकतालीस हज़ार शहरी हैं।", "small hill town bazaar, people seen from far", 1, {"stamp": "167,537 · urban 41,074", "hit": True}),
  ("یاد رہے، چکوال، کھیوڑہ اور تلہ گنگ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, चकवाल, खेवड़ा और तला गंग की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("کٹاس راج", "epic", [
  ("کٹاس راج کے مندر ایم ٹو موٹروے کے کلر کہار انٹرچینج کے پاس ہیں۔", "कटास राज के मंदिर एम टू मोटरवे के कलर कहार इंटरचेंज के पास हैं।", "MAP", 0, {"hit": True}),
  ("ایک ذریعے کے مطابق یہاں کے مندر ساتویں سے دسویں صدی کے بیچ ہندو شاہی حکمرانوں نے بنوائے۔", "एक ज़रिये के मुताबिक़ यहाँ के मंदिर सातवीं से दसवीं सदी के बीच हिंदू शाही हुक्मरानों ने बनवाए।", "carved stone temple wall close up", 0, {"stamp": "7th–10th century"}),
  ("یہ ہندو عقیدے کا ایک اہم مقام ہے، اور آج بھی یہاں زائرین آتے ہیں۔", "यह हिंदू अक़ीदे का एक अहम मक़ाम है, और आज भी यहाँ ज़ाइरीन आते हैं।", "pilgrims seen from behind near a temple pond", 1, {}),
 ]),
 ("پوٹھوہار کی پہاڑیاں", "upbeat", [
  ("چوآ سیدن شاہ نمک کے پہاڑوں کی پہاڑیوں کے بیچ بسا ہے۔", "चोआ सैदन शाह नमक के पहाड़ों की पहाड़ियों के बीच बसा है।", "green hills with terraced fields", 0, {"hit": True}),
  ("اور پوری تحصیل کے پچھتر فیصد سے زیادہ لوگ گاؤں میں رہتے ہیں۔", "और पूरी तहसील के पचहत्तर फ़ीसद से ज़्यादा लोग गाँव में रहते हैं।", "village houses on a hillside", 0, {}),
 ]),
 ("خدا حافظ چوآ سیدن شاہ", "emotional", [
  ("ایک قصبہ، جس کے پڑوس میں صدیوں پرانی عبادت گاہیں ہیں۔", "एक क़स्बा, जिसके पड़ोस में सदियों पुरानी इबादतगाहें हैं।", "temples silhouetted at sunset", 0, {}),
  ("یہ تھا چوآ سیدن شاہ۔", "यह था चोआ सैदन शाह।", "hill town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "hill road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Choa Saidan Shah Tehsil (1993; 2023: 167,537)", "https://en.wikipedia.org/wiki/Choa_Saidan_Shah_Tehsil"),
 ("CityPopulation.de, Choa Saidan Shah", "https://www.citypopulation.de/en/pakistan/punjab/admin/chakwal/70502__choa_saidan_shah"),
 ("Wikipedia, Katas Raj Temples (M-2 Kallar Kahar; 7th–10th c.)", "https://en.wikipedia.org/wiki/Katas_Raj_Temples"),
 ("World History Encyclopedia, Katas Raj", "https://www.worldhistory.org/Katas_Raj/"),
]

build({"title": "Choa Saidan Shah ki Sair: Namak ke Paharon mein Mandir | چوآ سیدن شاہ کی سیر: نمک کے پہاڑوں میں مندر",
       "title_ur": "چوآ سیدن شاہ کی سیر: نمک کے پہاڑوں میں مندر", "thumb_ur": "چوآ سیدن شاہ", "place": "Choa Saidan Shah, Pakistan"},
      ['32.72,72.99', 'چوآ سیدن شاہ', 'PAK', 'کٹاس راج@32.72,72.95', 'چکوال@32.93,72.86', 'کھیوڑہ@32.65,73.01'],
      chapters, sources, 'choasaidanshah.json')
