from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کھیت اور مویشی", "mystery", [
  ("صبح سویرے کھیتوں کے بیچ بھینسوں کا ایک ریوڑ گزرتا ہے، اور ایک چھوٹے سے قصبے کی گلیاں جاگنے لگتی ہیں۔", "सुबह सवेरे खेतों के बीच भैंसों का एक रेवड़ गुज़रता है, और एक छोटे से क़स्बे की गलियाँ जागने लगती हैं।", "herd of water buffaloes walking past green fields at sunrise", 0, S),
  ("یہ قصبہ کھیتی باڑی اور مویشیوں کا مرکز ہے۔", "यह क़स्बा खेती बाड़ी और मवेशियों का मरकज़ है।", "farm with cattle sheds and green fields, aerial", 0, {"hit": True}),
  ("آج ہم چلیں گے دوڑ کی سیر پر۔", "आज हम चलेंगे दौड़ की सैर पर।", "aerial view of a small sindh town among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("دوڑ سندھ کے ضلع شہید بینظیر آباد کا ایک قصبہ اور تعلقے کا صدر مقام ہے۔", "दौड़ सिंध के ज़िले शहीद बेनज़ीराबाद का एक क़स्बा और तअल्लुक़े का सदर मक़ाम है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں قصبے کی آبادی تقریباً پینتیس ہزار سات سو تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में क़स्बे की आबादी तक़रीबन पैंतीस हज़ार सात सौ थी।", "small town street, people seen from far", 1, {"stamp": "35,662", "hit": True}),
  ("انیس سو بہتر میں یہ صرف تقریباً نو ہزار چھ سو تھی۔", "उन्नीस सौ बहत्तर में यह सिर्फ़ तक़रीबन नौ हज़ार छह सौ थी।", "MAP", 0, {"stamp": "1972: 9,651"}),
  ("اور پورے دوڑ تعلقے کی آبادی تقریباً پانچ لاکھ تینتیس ہزار ہے۔", "और पूरे दौड़ तअल्लुक़े की आबादी तक़रीबन पाँच लाख तैंतीस हज़ार है।", "villages among fields and canals, aerial", 0, {"stamp": "532,621"}),
  ("یاد رہے، قریب کے مورو کی سیر ہم پہلے کر چکے ہیں۔ دونوں سڑک کے ذریعے جڑے ہیں۔", "याद रहे, क़रीब के मोरो की सैर हम पहले कर चुके हैं। दोनों सड़क के ज़रिये जुड़े हैं।", "MAP", 0, {}),
 ]),
 ("نیا تعلقہ", "epic", [
  ("دوڑ کو دو ہزار چار میں الگ تعلقہ بنایا گیا۔", "दौड़ को दो हज़ार चार में अलग तअल्लुक़ा बनाया गया।", "MAP", 0, {"stamp": "2004", "hit": True}),
  ("دو ہزار دس کے بڑے سیلاب میں اس علاقے کو بہت نقصان پہنچا۔", "दो हज़ार दस के बड़े सैलाब में इस इलाक़े को बहुत नुक़सान पहुँचा।", "flooded fields with houses partly under water, aerial, no people", 0, {"stamp": "2010"}),
  ("لیکن یہاں کے لوگوں نے پھر سے کھیت آباد کیے، اور زندگی آگے بڑھی۔", "लेकिन यहाँ के लोगों ने फिर से खेत आबाद किए, और ज़िंदगी आगे बढ़ी।", "farmers seen from far replanting a field", 1, {}),
 ]),
 ("زمین کی روزی", "upbeat", [
  ("دوڑ کی معیشت کھیتی باڑی اور مویشیوں کے فارموں پر چلتی ہے۔", "दौड़ की मईशत खेती बाड़ी और मवेशियों के फ़ार्मों पर चलती है।", "cattle farm with buffaloes, morning", 0, {"hit": True}),
  ("نہروں کا پانی یہاں کپاس، گنا اور گندم اگاتا ہے۔", "नहरों का पानी यहाँ कपास, गन्ना और गेहूँ उगाता है।", "canal between sugarcane fields", 0, {}),
  ("قصبہ آس پاس کے گاؤں کا بازار ہے، جہاں لوگ ضرورت کی چیزیں خریدتے ہیں۔", "क़स्बा आस पास के गाँव का बाज़ार है, जहाँ लोग ज़रूरत की चीज़ें ख़रीदते हैं।", "village bazaar with shops, people seen from far", 1, {}),
 ]),
 ("خدا حافظ دوڑ", "emotional", [
  ("ایک چھوٹا سا قصبہ، جو سیلاب کے بعد بھی کھیتوں کے ساتھ کھڑا رہا۔", "एक छोटा सा क़स्बा, जो सैलाब के बाद भी खेतों के साथ खड़ा रहा।", "fields at sunset with buffaloes", 0, {}),
  ("یہ تھا دوڑ۔", "यह था दौड़।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "canal road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("CityPopulation.de, Daur town (1972–2023)", "https://citypopulation.de/en/pakistan/sindh/shaheed_benazir_abad/8150104__daur"),
 ("CityPopulation.de, Daur taluka (2023: 532,621)", "https://www.citypopulation.de/en/pakistan/sindh/admin/shaheed_benazir_abad/81501__daur"),
 ("Wikipedia, Shaheed Benazirabad Division (Daur Tehsil 2004)", "https://en.wikipedia.org/wiki/Shaheed_Benazirabad_Division"),
 ("Wikipedia, Daur Taluka (agriculture; 2010 floods)", "https://en.wikipedia.org/wiki/Daur,_Sindh"),
]

build({"title": "Daur ki Sair: Khet aur Maweshi | دوڑ کی سیر: کھیت اور مویشی",
       "title_ur": "دوڑ کی سیر: کھیت اور مویشی", "thumb_ur": "دوڑ", "place": "Daur, Pakistan"},
      ['26.46,68.32', 'دوڑ', 'PAK', 'نواب شاہ@26.25,68.41', 'مورو@26.66,68.00', 'سکرنڈ@26.12,68.27'],
      chapters, sources, 'daur.json')
