from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لسبیلہ کا علمی قصبہ", "mystery", [
  ("بلوچستان کا ایک ہموار میدان، جس کے نام کا مطلب ہی میدان اور جنگل بتایا جاتا ہے۔", "बलूचिस्तान का एक हमवार मैदान, जिसके नाम का मतलब ही मैदान और जंगल बताया जाता है।", "flat plain with scrub forest, mountains in distance, morning", 0, S),
  ("اس میدان میں ایک قصبہ ہے، جہاں ایک یونیورسٹی بھی ہے۔", "इस मैदान में एक क़स्बा है, जहाँ एक यूनिवर्सिटी भी है।", "university buildings in a small town", 0, {"hit": True}),
  ("آج ہم چلیں گے اوتھل کی سیر پر۔", "आज हम चलेंगे ओथल की सैर पर।", "aerial view of a town on a plain, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("اوتھل بلوچستان کے ضلع لسبیلہ کا ایک قصبہ، اور اوتھل تحصیل کا صدر مقام ہے۔", "ओथल बलूचिस्तान के ज़िले लसबेला का एक क़स्बा, और ओथल तहसील का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں اس کی آبادی تقریباً سینتیس ہزار تھی۔ انیس سو بہتر میں یہ صرف تقریباً سوا دو ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में इसकी आबादी तक़रीबन सैंतीस हज़ार थी। उन्नीस सौ बहत्तर में यह सिर्फ़ तक़रीबन सवा दो हज़ार थी।", "town bazaar, people seen from far", 1, {"stamp": "2,296 → 29,423 → 37,071", "hit": True}),
  ("یعنی پچاس سال میں یہ قصبہ تقریباً سولہ گنا بڑا ہو گیا۔", "यानी पचास साल में यह क़स्बा तक़रीबन सोलह गुना बड़ा हो गया।", "new houses on the edge of town", 0, {}),
 ]),
 ("نام اور تاریخ", "epic", [
  ("لسبیلہ کا نام دو سندھی لفظوں سے بنا بتایا جاتا ہے۔ لس یعنی میدان، اور بیلہ یعنی جنگل۔", "लसबेला का नाम दो सिंधी लफ़्ज़ों से बना बताया जाता है। लस यानी मैदान, और बेला यानी जंगल।", "MAP", 0, {"label": "Las = plain · Bela = jungle", "hit": True}),
  ("کہا جاتا ہے کہ سکندر اعظم اپنی واپسی کے سفر میں لسبیلہ کے علاقے سے گزرا تھا۔", "कहा जाता है कि सिकंदरे आज़म अपनी वापसी के सफ़र में लसबेला के इलाक़े से गुज़रा था।", "ancient army marching across a desert plain, painting style", 0, {}),
  ("یاد رہے، بیلہ، حب اور گڈانی کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, बेला, हब और गडानी की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("یونیورسٹی کا قصبہ", "upbeat", [
  ("دو ہزار پانچ میں یہاں لسبیلہ یونیورسٹی آف ایگریکلچر، واٹر اینڈ میرین سائنسز بنی۔", "दो हज़ार पाँच में यहाँ लसबेला यूनिवर्सिटी ऑफ़ एग्रीकल्चर, वॉटर एंड मरीन साइंसेज़ बनी।", "students seen from behind walking on a campus", 1, {"stamp": "2005", "hit": True}),
  ("اس کے علاوہ یہاں کالج اور ایک پولی ٹیکنک کالج بھی ہے۔", "इसके अलावा यहाँ कॉलेज और एक पॉलीटेक्निक कॉलेज भी है।", "college building", 0, {}),
 ]),
 ("خدا حافظ اوتھل", "emotional", [
  ("میدان اور جنگل کی زمین پر، علم کا ایک قصبہ۔", "मैदान और जंगल की ज़मीन पर, इल्म का एक क़स्बा।", "plain at sunset", 0, {}),
  ("یہ تھا اوتھل۔", "यह था ओथल।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("CityPopulation.de, Uthal (1972–2023)", "https://citypopulation.de/en/pakistan/balochistan/lasbela/2150202__uthal/"),
 ("Wikipedia, Uthal", "https://en.wikipedia.org/wiki/Uthal"),
 ("Wikipedia, Lasbela District (name; Alexander)", "https://en.wikipedia.org/wiki/Lasbela_District"),
 ("Wikipedia, Lasbela University of Agriculture, Water and Marine Sciences (2005)", "https://en.wikipedia.org/wiki/Lasbela_University_of_Agriculture,_Water_and_Marine_Sciences"),
]

build({"title": "Uthal ki Sair: Lasbela ka Ilmi Qasba | اوتھل کی سیر: لسبیلہ کا علمی قصبہ",
       "title_ur": "اوتھل کی سیر: لسبیلہ کا علمی قصبہ", "thumb_ur": "اوتھل", "place": "Uthal, Pakistan"},
      ['25.81,66.62', 'اوتھل', 'PAK', 'بیلہ@26.23,66.31', 'حب@25.05,66.91', 'گڈانی@25.12,66.73'],
      chapters, sources, 'uthal.json')
