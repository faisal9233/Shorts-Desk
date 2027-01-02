from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("جہاں تین پہاڑ ملتے ہیں", "mystery", [
  ("دنیا کے تین بڑے پہاڑی سلسلے، قراقرم، ہندوکش اور ہمالیہ، ایک جگہ آ کر ملتے ہیں۔", "दुनिया के तीन बड़े पहाड़ी सिलसिले, क़राक़ुरम, हिंदूकुश और हिमालय, एक जगह आ कर मिलते हैं।", "towering barren mountains meeting at a river junction, morning", 0, S),
  ("اس سنگم کے پاس ایک چھوٹا سا قصبہ ہے۔", "इस संगम के पास एक छोटा सा क़स्बा है।", "small town beside a highway in mountains", 0, {"hit": True}),
  ("آج ہم چلیں گے جگلوٹ کی سیر پر۔", "आज हम चलेंगे जगलोट की सैर पर।", "aerial view of a mountain town by a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جگلوٹ گلگت بلتستان کے ضلع گلگت کا ایک قصبہ ہے، شاہراہ قراقرم پر، گلگت شہر سے تقریباً چالیس سے پینتالیس کلومیٹر دور۔", "जगलोट गिलगित बल्तिस्तान के ज़िले गिलगित का एक क़स्बा है, शाहराहे क़राक़ुरम पर, गिलगित शहर से तक़रीबन चालीस से पैंतालीस किलोमीटर दूर।", "MAP", 0, {"stamp": "40–45 km"}),
  ("یہ سئی نالے کے منہ پر ہے، جہاں وہ دریائے سندھ سے ملتا ہے۔", "यह सई नाले के मुँह पर है, जहाँ वह दरियाए सिंध से मिलता है।", "mountain stream joining a big river", 0, {"hit": True}),
  ("یہیں سے گلگت اور سکردو کی سڑکیں الگ الگ سمتوں میں جاتی ہیں۔", "यहीं से गिलगित और स्कर्दू की सड़कें अलग अलग सम्तों में जाती हैं।", "MAP", 0, {}),
 ]),
 ("تین سلسلوں کا سنگم", "epic", [
  ("جگلوٹ کے قریب، دریائے سندھ اور دریائے گلگت کے ملاپ کے پاس، ایک جگہ کو تین پہاڑی سلسلوں کا سنگم کہا جاتا ہے۔", "जगलोट के क़रीब, दरियाए सिंध और दरियाए गिलगित के मिलाप के पास, एक जगह को तीन पहाड़ी सिलसिलों का संगम कहा जाता है।", "two rivers meeting among huge mountains, aerial", 0, {"label": "Karakoram · Hindu Kush · Himalaya", "hit": True}),
  ("گلگت بلتستان کی حکومت کے سیاحتی صفحے پر بھی اس جگہ کا ذکر ہے۔", "गिलगित बल्तिस्तान की हुकूमत के सय्याहती सफ़हे पर भी इस जगह का ज़िक्र है।", "viewpoint sign by a mountain road", 0, {}),
  ("ایک ذریعہ یہ بھی بتاتا ہے کہ سائنسی طور پر یہ سلسلے ایک بڑے پہاڑی نظام کے حصے ہیں۔", "एक ज़रिया यह भी बताता है कि साइंसी तौर पर यह सिलसिले एक बड़े पहाड़ी निज़ाम के हिस्से हैं।", "satellite-style relief map of mountains", 0, {}),
 ]),
 ("سفر کا پڑاؤ", "upbeat", [
  ("شاہراہ قراقرم پر سفر کرنے والے اکثر یہاں رک کر اس منظر کو دیکھتے ہیں۔", "शाहराहे क़राक़ुरम पर सफ़र करने वाले अक्सर यहाँ रुक कर इस मंज़र को देखते हैं।", "travelers seen from behind at a mountain viewpoint", 1, {"hit": True}),
  ("یاد رہے، گلگت اور سکردو کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, गिलगित और स्कर्दू की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ جگلوٹ", "emotional", [
  ("جہاں دنیا کے تین بڑے پہاڑی سلسلے ملتے ہیں، وہاں ایک چھوٹا سا قصبہ۔", "जहाँ दुनिया के तीन बड़े पहाड़ी सिलसिले मिलते हैं, वहाँ एक छोटा सा क़स्बा।", "mountains at sunset", 0, {}),
  ("یہ تھا جگلوٹ۔", "यह था जगलोट।", "mountain town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Juglot (45 km from Gilgit; Sai Nala; roads split)", "https://en.wikipedia.org/wiki/Juglot"),
 ("Gilgit-Baltistan e-Tourism, Junction of the three mountain ranges", "https://e-tourism.gbit.gov.pk/tourist-destinations/three-mountain-ranges"),
 ("Express Tribune, Jaglote: where three empires meet", "https://tribune.com.pk/story/1194817/entertainment"),
]

build({"title": "Jaglot ki Sair: Jahan Teen Pahar Milte Hain | جگلوٹ کی سیر: جہاں تین پہاڑ ملتے ہیں",
       "title_ur": "جگلوٹ کی سیر: جہاں تین پہاڑ ملتے ہیں", "thumb_ur": "جگلوٹ", "place": "Jaglot, Pakistan"},
      ['35.69,74.62', 'جگلوٹ', 'PAK', 'گلگت@35.92,74.31', 'سکردو@35.30,75.63', 'چلاس@35.42,74.10'],
      chapters, sources, 'jaglot.json')
