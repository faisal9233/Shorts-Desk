from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پٹریوں کا کراس", "mystery", [
  ("نقشے پر دو ریلوے لائنیں ایک دوسرے کو کاٹتی ہیں۔ ایک جنوب سے شمال جاتی ہے، اور دوسری مشرق سے مغرب۔", "नक़्शे पर दो रेलवे लाइनें एक दूसरे को काटती हैं। एक दक्षिण से उत्तर जाती है, और दूसरी पूरब से पच्छिम।", "MAP", 0, S),
  ("جہاں یہ ملتی ہیں، وہاں ایک سو تیس سال پرانا سٹیشن ہے۔", "जहाँ यह मिलती हैं, वहाँ एक सौ तीस साल पुराना स्टेशन है।", "old brick railway station with a platform and signal, morning", 0, {"hit": True}),
  ("اس سٹیشن کے ساتھ ایک قصبہ بسا، جو کبھی کپاس اور اناج کی منڈی تھا۔", "इस स्टेशन के साथ एक क़स्बा बसा, जो कभी कपास और अनाज की मंडी था।", "grain market with sacks near a railway track, sepia look", 0, {}),
  ("آج ہم چلیں گے چک جھمرہ کی سیر پر۔", "आज हम चलेंगे चक झुमरा की सैर पर।", "aerial view of a small town with railway lines among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چک جھمرہ پنجاب کے ضلع فیصل آباد کی ایک تحصیل اور شہر ہے۔", "चक झुमरा पंजाब के ज़िले फ़ैसलाबाद की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ فیصل آباد سے تقریباً اکیس کلومیٹر شمال مشرق میں، فیصل آباد سانگلہ ہل روڈ پر ہے۔", "यह फ़ैसलाबाद से तक़रीबन इक्कीस किलोमीटर उत्तर पूरब में, फ़ैसलाबाद साँगला हिल रोड पर है।", "MAP", 0, {"stamp": "~21 km"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ساٹھ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन साठ हज़ार थी।", "town bazaar with shops and carts, people seen from far", 1, {"stamp": "60,131"}),
  ("اور پوری تحصیل کی آبادی تقریباً تین لاکھ پچاسی ہزار۔", "और पूरी तहसील की आबादी तक़रीबन तीन लाख पचासी हज़ार।", "villages and wheat fields, aerial", 0, {"stamp": "385,169", "hit": True}),
  ("کہا جاتا ہے کہ یہ فیصل آباد کی سب سے پرانی تحصیلوں میں سے ایک ہے۔", "कहा जाता है कि यह फ़ैसलाबाद की सबसे पुरानी तहसीलों में से एक है।", "old government building with arches, afternoon", 0, {}),
 ]),
 ("جنکشن", "epic", [
  ("چک جھمرہ جنکشن کا سٹیشن اٹھارہ سو چھیانوے میں کھلا۔", "चक झुमरा जंक्शन का स्टेशन अठारह सौ छियानवे में खुला।", "steam train at an old junction station, sepia photograph look", 0, {"stamp": "1896", "hit": True}),
  ("یہاں خانیوال وزیرآباد لائن اور سانگلہ ہل کندیاں لائن آپس میں ملتی ہیں۔", "यहाँ ख़ानेवाल वज़ीराबाद लाइन और साँगला हिल कुंदियाँ लाइन आपस में मिलती हैं।", "MAP", 0, {}),
  ("ایک لائن اسے فیصل آباد سے جوڑتی ہے، اور دوسری سرگودھا سے۔", "एक लाइन इसे फ़ैसलाबाद से जोड़ती है, और दूसरी सरगोधा से।", "two railway tracks crossing in flat farmland, aerial", 0, {}),
  ("یاد رہے، کندیاں جنکشن کی سیر ہم پہلے کر چکے ہیں۔ یہ دونوں سٹیشن ایک ہی پرانے ریلوے نظام کا حصہ ہیں۔", "याद रहे, कुंदियाँ जंक्शन की सैर हम पहले कर चुके हैं। यह दोनों स्टेशन एक ही पुराने रेलवे निज़ाम का हिस्सा हैं।", "old railway map with routes drawn, parchment", 0, {}),
  ("پاکستان بننے سے پہلے یہاں اناج اور کپاس کی منڈی تھی، اور ریل سے یہ مال دور دور تک جاتا تھا۔", "पाकिस्तान बनने से पहले यहाँ अनाज और कपास की मंडी थी, और रेल से यह माल दूर दूर तक जाता था।", "goods wagons being loaded with cotton bales, sepia", 1, {}),
 ]),
 ("صنعتی شہر", "upbeat", [
  ("آج فیصل آباد کے اس علاقے میں بڑے بڑے صنعتی منصوبے بن رہے ہیں۔", "आज फ़ैसलाबाद के इस इलाक़े में बड़े बड़े सनअती मंसूबे बन रहे हैं।", "new industrial estate with wide roads and factory sheds, aerial", 0, {"hit": True}),
  ("موٹروے کے پاس ایم تھری انڈسٹریل سٹی اور علامہ اقبال انڈسٹریل سٹی بنائے گئے ہیں۔", "मोटरवे के पास एम थ्री इंडस्ट्रियल सिटी और अल्लामा इक़बाल इंडस्ट्रियल सिटी बनाए गए हैं।", "factory buildings under construction near a motorway", 0, {"label": "Allama Iqbal Industrial City"}),
  ("علامہ اقبال انڈسٹریل سٹی سی پیک کے تحت ایک خصوصی اقتصادی زون ہے۔", "अल्लामा इक़बाल इंडस्ट्रियल सिटी सी पैक के तहत एक ख़ुसूसी इक़्तिसादी ज़ोन है।", "MAP", 0, {"label": "CPEC SEZ"}),
  ("ایم تھری انڈسٹریل سٹی کا رقبہ تقریباً چار ہزار تین سو چھپن ایکڑ ہے۔", "एम थ्री इंडस्ट्रियल सिटी का रक़बा तक़रीबन चार हज़ार तीन सौ छप्पन एकड़ है।", "MAP", 0, {"stamp": "4,356 acres"}),
  ("فیصل آباد ٹیکسٹائل کا شہر ہے، اور یہ نئے کارخانے اسی صنعت کو مزید آگے لے جانے کے لیے ہیں۔", "फ़ैसलाबाद टेक्सटाइल का शहर है, और यह नए कारख़ाने इसी सनअत को मज़ीद आगे ले जाने के लिए हैं।", "textile looms working in a factory, close up", 0, {}),
 ]),
 ("خدا حافظ چک جھمرہ", "emotional", [
  ("ایک قصبہ جہاں پٹریاں ملتی ہیں، جو کبھی کپاس کی منڈی تھا، اور آج صنعت کے نئے دور کی طرف دیکھ رہا ہے۔", "एक क़स्बा जहाँ पटरियाँ मिलती हैं, जो कभी कपास की मंडी था, और आज सनअत के नए दौर की तरफ़ देख रहा है।", "railway junction at sunset", 0, {}),
  ("یہ تھا چک جھمرہ۔", "यह था चक झुमरा।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "railway track at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chak Jhumra (2023: 60,131; ~21 km NE of Faisalabad)", "https://en.wikipedia.org/wiki/Chak_Jhumra"),
 ("Wikipedia, Chak Jhumra Junction railway station (1896)", "https://en.wikipedia.org/wiki/Chak_Jhumra_Junction_railway_station"),
 ("CityPopulation.de, Chak Jhumra Tehsil (2023: 385,169)", "https://citypopulation.de/en/pakistan/punjab/admin/faisalabad/70703__chak_jhumra"),
 ("Board of Investment, M3 Industrial City (4,356 acres)", "https://www.invest.gov.pk/sites/default/files/2020-09/M3 Industrial.pdf"),
 ("Government of Punjab, Special Economic Zones", "https://punjab.gov.pk/node/6247"),
 ("Express Tribune, Allama Iqbal Industrial City", "https://tribune.com.pk/allama-iqbal-industrial-city"),
]

build({"title": "Chak Jhumra ki Sair: Patriyon ka Sangam | چک جھمرہ کی سیر: پٹریوں کا سنگم",
       "title_ur": "چک جھمرہ کی سیر: پٹریوں کا سنگم", "thumb_ur": "چک جھمرہ جنکشن", "place": "Chak Jhumra, Pakistan"},
      ['31.57,73.18', 'چک جھمرہ', 'PAK', 'فیصل آباد@31.42,73.08', 'سانگلہ ہل@31.71,73.38', 'سرگودھا@32.08,72.67'],
      chapters, sources, 'chakjhumra.json')
