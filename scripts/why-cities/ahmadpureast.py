from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سفید محل", "mystery", [
  ("ایک سو چھبیس ایکڑ میں پھیلا ایک سفید محل۔ گنبد، برج، اور لمبے برآمدے۔", "एक सौ छब्बीस एकड़ में फैला एक सफ़ेद महल। गुंबद, बुर्ज, और लंबे बरामदे।", "grand white palace with domes and towers, wide shot, soft morning light", 0, {**S, "stamp": "126 acres"}),
  ("یہ کبھی ایک ریاست کے نوابوں کا سردیوں کا ٹھکانہ تھا۔", "यह कभी एक रियासत के नवाबों का सर्दियों का ठिकाना था।", "royal hall with chandeliers and empty chairs, dusty light", 0, {"hit": True}),
  ("اور اس محل سے کچھ ہی فاصلے پر ایک شہر ہے، جو کبھی اسی ریاست کا دارالحکومت رہا۔", "और इस महल से कुछ ही फ़ासले पर एक शहर है, जो कभी इसी रियासत का दारुल हुकूमत रहा।", "old town with narrow streets near a palace, golden hour", 0, {}),
  ("آج ہم چلیں گے احمد پور شرقیہ کی سیر پر۔", "आज हम चलेंगे अहमदपुर शर्क़िया की सैर पर।", "aerial view of a city in flat land with a white palace nearby, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("احمد پور شرقیہ جنوبی پنجاب میں ضلع بہاولپور کی ایک تحصیل اور شہر ہے۔", "अहमदपुर शर्क़िया दक्षिणी पंजाब में ज़िला बहावलपुर की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ پنجند ہیڈ کے جنوب مشرق میں ہے، جہاں پنجاب کے پانچ دریا آپس میں ملتے ہیں۔", "यह पंजनद हेड के दक्षिण पूरब में है, जहाँ पंजाब के पाँच दरिया आपस में मिलते हैं।", "MAP", 0, {"label": "پنجند"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ ستانوے ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख सत्तानवे हज़ार थी।", "busy city bazaar with shops and rickshaws, people seen from far", 1, {"stamp": "196,618", "hit": True}),
  ("اور پوری تحصیل کی آبادی تیرہ لاکھ سے زیادہ، جن میں سے تقریباً تہتر فیصد دیہات میں رہتے ہیں۔", "और पूरी तहसील की आबादी तेरह लाख से ज़्यादा, जिनमें से तक़रीबन तिहत्तर फ़ीसद देहात में रहते हैं।", "villages among cotton fields, aerial", 0, {"stamp": "1,307,578"}),
 ]),
 ("ریاست کا دارالحکومت", "epic", [
  ("احمد پور شرقیہ کبھی ریاست بہاولپور کا دارالحکومت تھا۔", "अहमदपुर शर्क़िया कभी रियासत बहावलपुर का दारुल हुकूमत था।", "old royal procession with elephants and flags, painting style", 0, {"hit": True}),
  ("ایک ذریعے کے مطابق پرانے شہر کی جگہ چھوڑ کر، آدھا میل جنوب میں ایک ٹیلے پر نیا شہر بسایا گیا۔", "एक ज़रिये के मुताबिक़ पुराने शहर की जगह छोड़ कर, आधा मील दक्षिण में एक टीले पर नया शहर बसाया गया।", "town built on a raised mound with walls, painting style", 0, {}),
  ("قریب ہی ڈیرہ نواب صاحب میں صادق گڑھ محل ہے، جس کی تعمیر اٹھارہ سو بیاسی میں شروع ہوئی۔", "क़रीब ही डेरा नवाब साहब में सादिक़ गढ़ महल है, जिसकी तामीर अठारह सौ बयासी में शुरू हुई।", "white palace facade with arches and a central dome", 0, {"label": "صادق گڑھ محل", "stamp": "1882"}),
  ("کہا جاتا ہے کہ اس پر اس زمانے میں تقریباً پندرہ لاکھ روپے خرچ ہوئے۔", "कहा जाता है कि इस पर उस ज़माने में तक़रीबन पंद्रह लाख रुपये ख़र्च हुए।", "ornate painted ceiling of a palace, close up", 0, {"stamp": "Rs 15 lakh"}),
  ("یہ محل بہاولپور کے عباسی نوابوں کا سردیوں کا ٹھکانہ رہا۔ آج یہ زیادہ تر خالی اور ویران ہے۔", "यह महल बहावलपुर के अब्बासी नवाबों का सर्दियों का ठिकाना रहा। आज यह ज़्यादा तर ख़ाली और वीरान है।", "empty palace corridor with peeling paint, quiet", 0, {}),
 ]),
 ("اوچ شریف", "warm", [
  ("احمد پور شرقیہ کے قریب اوچ شریف ہے، برصغیر کے سب سے پرانے صوفی مراکز میں سے ایک۔", "अहमदपुर शर्क़िया के क़रीब ऊच शरीफ़ है, बर्रे सग़ीर के सबसे पुराने सूफ़ी मराकिज़ में से एक।", "blue tiled ancient tombs on a mound at sunset", 0, {"label": "اوچ شریف", "hit": True}),
  ("یہاں بی بی جیوندی کا مقبرہ ہے، جو پندرہویں صدی کا بتایا جاتا ہے۔ اس کی دیواروں پر نیلی اور سفید ٹائلیں ہیں۔", "यहाँ बीबी जीवंदी का मक़बरा है, जो पंद्रहवीं सदी का बताया जाता है। इसकी दीवारों पर नीली और सफ़ेद टाइलें हैं।", "half ruined octagonal tomb with blue and white tiles", 0, {}),
  ("یہ مقبرہ اوچ کی ان پانچ عمارتوں میں سے ہے جو یونیسکو کی عالمی ورثے کی عارضی فہرست میں ہیں۔", "यह मक़बरा ऊच की उन पाँच इमारतों में से है जो यूनेस्को की आलमी विरसे की आरज़ी फ़ेहरिस्त में हैं।", "close up of glazed blue tiles on an old wall", 0, {"label": "UNESCO tentative"}),
 ]),
 ("خدا حافظ احمد پور شرقیہ", "emotional", [
  ("ایک شہر جو کبھی ریاست کا دارالحکومت تھا، جس کے پاس ایک سفید محل ہے، اور جس کے قریب صدیوں پرانے صوفی مقبرے۔", "एक शहर जो कभी रियासत का दारुल हुकूमत था, जिसके पास एक सफ़ेद महल है, और जिसके क़रीब सदियों पुराने सूफ़ी मक़बरे।", "white palace at sunset", 0, {}),
  ("یہ تھا احمد پور شرقیہ۔", "यह था अहमदपुर शर्क़िया।", "city at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Ahmedpur East (former capital; Head Panjnad)", "https://en.wikipedia.org/wiki/Ahmedpur_East"),
 ("Wikipedia, Ahmadpur East Tehsil (2023: 1,307,578)", "https://en.wikipedia.org/wiki/Ahmadpur_East_Tehsil"),
 ("Pakistan Bureau of Statistics, 2023 census table 2, Punjab (196,618)", "https://www.pbs.gov.pk/sites/default/files/population/2023/tables/table_2_punjab_province.pdf"),
 ("Wikipedia, Sadiq Garh Palace (1882; 126 acres)", "https://en.wikipedia.org/wiki/Sadiq_Garh_Palace"),
 ("Express Tribune, Sadiq Garh Palace; abandoned but not forgotten", "https://tribune.com.pk/story/1874719/entertainment"),
 ("Wikipedia, Tomb of Bibi Jawindi (UNESCO tentative list)", "https://en.wikipedia.org/wiki/Tomb_of_Bibi_Jawindi"),
]

build({"title": "Ahmadpur East ki Sair: Nawabon ka Shehar | احمد پور شرقیہ کی سیر: نوابوں کا شہر",
       "title_ur": "احمد پور شرقیہ کی سیر: نوابوں کا شہر", "thumb_ur": "احمد پور شرقیہ: صادق گڑھ محل", "place": "Ahmadpur East, Pakistan"},
      ['29.14,71.26', 'احمد پور شرقیہ', 'PAK', 'بہاولپور@29.39,71.68', 'اوچ شریف@29.24,71.06', 'پنجند@29.35,71.02'],
      chapters, sources, 'ahmadpureast.json')
