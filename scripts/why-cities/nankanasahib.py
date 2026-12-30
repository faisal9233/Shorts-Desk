from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("تلونڈی", "mystery", [
  ("پانچ سو سال سے زیادہ پہلے، لاہور سے کچھ دور ایک چھوٹا سا گاؤں تھا، جس کا نام تھا رائے بھوئے دی تلونڈی۔", "पाँच सौ साल से ज़्यादा पहले, लाहौर से कुछ दूर एक छोटा सा गाँव था, जिसका नाम था राय भोए दी तलवंडी।", "small medieval punjab village with mud houses, painting style", 0, {**S, "label": "رائے بھوئے دی تلونڈی"}),
  ("اسی گاؤں میں ایک بچہ پیدا ہوا، جس نے بعد میں ایک نئے مذہب کی بنیاد رکھی۔", "इसी गाँव में एक बच्चा पैदा हुआ, जिसने बाद में एक नए मज़हब की बुनियाद रखी।", "white gurdwara with golden domes, soft morning light", 0, {"hit": True}),
  ("آج ہم چلیں گے ننکانہ صاحب کی سیر پر۔", "आज हम चलेंगे ननकाना साहिब की सैर पर।", "aerial view of a town with white gurdwara domes, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ننکانہ صاحب پنجاب میں، لاہور سے تقریباً پینسٹھ کلومیٹر دور، ضلع ننکانہ صاحب کا صدر مقام ہے۔", "ननकाना साहिब पंजाब में, लाहौर से तक़रीबन पैंसठ किलोमीटर दूर, ज़िला ननकाना साहिब का सदर मक़ाम है।", "MAP", 0, {"stamp": "~65 km"}),
  ("دو ہزار پانچ تک یہ ضلع شیخوپورہ کا حصہ تھا۔ پھر اسے الگ ضلع بنا دیا گیا۔", "दो हज़ार पाँच तक यह ज़िला शेख़ूपुरा का हिस्सा था। फिर इसे अलग ज़िला बना दिया गया।", "MAP", 0, {"stamp": "2005", "hit": True}),
  ("یاد رہے، اسی علاقے کے جڑانوالہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी इलाक़े के जड़ाँवाला की सैर हम पहले कर चुके हैं।", "canal with banyan tree", 0, {}),
 ]),
 ("گرو نانک کی جائے پیدائش", "warm", [
  ("سکھ روایت کے مطابق سکھ مذہب کے بانی گرو نانک چودہ سو انہتر میں یہیں پیدا ہوئے۔", "सिख रिवायत के मुताबिक़ सिख मज़हब के बानी गुरु नानक चौदह सौ उनहत्तर में यहीं पैदा हुए।", "old painting of a medieval village at dawn", 0, {"stamp": "1469", "hit": True}),
  ("گاؤں کے بانی کے پڑپوتے، رائے بلار بھٹی نے بعد میں اس کا نام ننکانہ صاحب رکھ دیا۔", "गाँव के बानी के पड़पोते, राय बुलार भट्टी ने बाद में इसका नाम ननकाना साहिब रख दिया।", "village chief seen from far in a courtyard, painting style", 0, {"label": "ننکانہ صاحب"}),
  ("جس جگہ وہ پیدا ہوئے، وہاں آج گوردوارہ جنم استھان ہے۔", "जिस जगह वह पैदा हुए, वहाँ आज गुरुद्वारा जनम अस्थान है।", "white gurdwara janam asthan with golden dome, afternoon", 0, {"label": "گوردوارہ جنم استھان"}),
  ("یہ شہر کے نو اہم گوردواروں میں سے ایک ہے۔", "यह शहर के नौ अहम गुरुद्वारों में से एक है।", "MAP", 0, {"stamp": "9"}),
 ]),
 ("یاتریوں کا شہر", "festive", [
  ("ہر سال گرو نانک کے جنم دن پر دنیا بھر سے ہزاروں سکھ یاتری یہاں آتے ہیں۔", "हर साल गुरु नानक के जनम दिन पर दुनिया भर से हज़ारों सिख यात्री यहाँ आते हैं।", "large crowd of pilgrims seen from far at a gurdwara with lights at night", 1, {"hit": True}),
  ("گوردوارے روشنیوں سے سجائے جاتے ہیں، اور لنگر میں سب کو کھانا ملتا ہے۔", "गुरुद्वारे रौशनियों से सजाए जाते हैं, और लंगर में सब को खाना मिलता है।", "rows of people seen from behind sitting on the floor for a community meal", 1, {"label": "لنگر"}),
  ("شہر کے باقی حصے آس پاس کے کھیتوں کی منڈی ہیں، جہاں چاول اور گندم اگتی ہے۔", "शहर के बाक़ी हिस्से आस पास के खेतों की मंडी हैं, जहाँ चावल और गेहूँ उगती है।", "rice paddy fields with farmers seen from far", 1, {}),
 ]),
 ("خدا حافظ ننکانہ صاحب", "emotional", [
  ("ایک چھوٹا سا شہر، جو دنیا بھر کے سکھوں کے دلوں میں بستا ہے۔", "एक छोटा सा शहर, जो दुनिया भर के सिखों के दिलों में बसता है।", "gurdwara at sunset", 0, {}),
  ("یہ تھا ننکانہ صاحب۔", "यह था ननकाना साहिब।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Nankana Sahib (Rai-Bhoi-Di-Talwandi; Rai Bular; 2005)", "https://en.wikipedia.org/wiki/Nankana_Sahib"),
 ("Wikipedia, Gurdwara Janam Asthan (~65 km from Lahore; nine gurdwaras)", "https://en.wikipedia.org/wiki/Gurdwara_Janam_Asthan"),
 ("Wikipedia, Guru Nanak (born 1469)", "https://en.wikipedia.org/wiki/Guru_Nanak"),
 ("Nankana Sahib District Government, Our History", "https://nankana.punjab.gov.pk/node/71"),
]

build({"title": "Nankana Sahib ki Sair: Talwandi se Nankana | ننکانہ صاحب کی سیر: تلونڈی سے ننکانہ",
       "title_ur": "ننکانہ صاحب کی سیر: تلونڈی سے ننکانہ", "thumb_ur": "ننکانہ صاحب", "place": "Nankana Sahib, Pakistan"},
      ['31.45,73.71', 'ننکانہ صاحب', 'PAK', 'لاہور@31.55,74.34', 'شیخوپورہ@31.71,73.99', 'جڑانوالہ@31.33,73.42'],
      chapters, sources, 'nankanasahib.json')
