from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ایک قبر، دو نام", "emotional", [
  ("ایک پرانا مقبرہ ہے۔ اندر ایک ہی قبر ہے، مگر اس پر دو نام لکھے ہیں۔", "एक पुराना मक़बरा है। अंदर एक ही क़ब्र है, मगर उस पर दो नाम लिखे हैं।", "small old tomb with a simple dome under a cloudy sky, soft light", 0, S),
  ("ہیر اور رانجھا۔ پنجاب کی سب سے مشہور محبت کی کہانی۔", "हीर और रांझा। पंजाब की सबसे मशहूर मोहब्बत की कहानी।", "flute resting on a riverbank with buffaloes in the distance at sunset", 0, {"label": "ہیر رانجھا", "hit": True}),
  ("یہ کہانی جس دریا کے کنارے پر پلی، وہ آج بھی اس شہر کے پاس بہتا ہے۔ چناب۔", "यह कहानी जिस दरिया के किनारे पर पली, वह आज भी इस शहर के पास बहता है। चनाब।", "wide calm river with sandy banks and boats at golden hour", 0, {}),
  ("آج ہم چلیں گے جھنگ کی سیر پر۔", "आज हम चलेंगे झंग की सैर पर।", "aerial view of a punjabi city beside a river with fields around, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جھنگ پنجاب کے بیچ میں، دریائے چناب کے مشرقی کنارے کے پاس ہے۔", "झंग पंजाब के बीच में, दरियाए चनाब के मशरिक़ी किनारे के पास है।", "MAP", 0, {}),
  ("یہ فیصل آباد کے مغرب میں ہے، اور سرگودھا اور ملتان کے درمیان۔", "यह फ़ैसलाबाद के मग़रिब में है, और सरगोधा और मुल्तान के दरमियान।", "MAP", 0, {}),
  ("ضلع میں شورکوٹ، اٹھارہ ہزاری اور احمد پور سیال جیسے قصبے بھی ہیں۔", "ज़िले में शोरकोट, अठारह हज़ारी और अहमदपुर सियाल जैसे क़स्बे भी हैं।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً چھ لاکھ سات ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन छह लाख सात हज़ार थी।", "busy city road with rickshaws and motorbikes, people seen from far, afternoon", 1, {"stamp": "606,533"}),
  ("اور پورے ضلع میں تقریباً تیس لاکھ لوگ رہتے ہیں۔", "और पूरे ज़िले में तक़रीबन तीस लाख लोग रहते हैं।", "village with mud houses, buffaloes and wheat fields, morning", 0, {"stamp": "~3,070,000"}),
  ("دو ہزار سترہ میں شہر کی آبادی تقریباً چار لاکھ چودہ ہزار تھی، یعنی چھ سال میں شہر کافی بڑھا۔", "दो हज़ार सत्रह में शहर की आबादी तक़रीबन चार लाख चौदह हज़ार थी, यानी छह साल में शहर काफ़ी बढ़ा।", "new houses being built at the edge of a city with fields beyond, aerial", 0, {"stamp": "414,131 → 606,533"}),
  ("یہاں کی زیادہ تر زمین کھیتی کے لیے استعمال ہوتی ہے، اور یہ پنجاب کی دیہی ثقافت کا گڑھ ہے۔", "यहाँ की ज़्यादा तर ज़मीन खेती के लिए इस्तेमाल होती है, और यह पंजाब की देही सक़ाफ़त का गढ़ है।", "farmer seen from behind ploughing a field with a tractor, dust, sunrise", 1, {}),
 ]),
 ("سیالوں کی دھرتی", "epic", [
  ("اس شہر کا پرانا نام تھا جھنگ سیال، یعنی سیالوں کی زمین۔", "इस शहर का पुराना नाम था झंग सियाल, यानी सियालों की ज़मीन।", "old painted map of a riverside region with a small town marked, parchment", 0, {"label": "جھنگ سیال", "hit": True}),
  ("ایک روایت کے مطابق رائے سیال نے بارہ سو اٹھاسی کے قریب یہاں ایک بستی بسائی۔", "एक रिवायत के मुताबिक़ राय सियाल ने बारह सौ अट्ठासी के क़रीब यहाँ एक बस्ती बसाई।", "people seen from far building mud houses near a river, painting style", 1, {"stamp": "1288"}),
  ("پھر چودہ سو باسٹھ میں مل خان سیال یہاں کے حکمران بنے، اور انہوں نے چناب کے کنارے شہر کو دوبارہ بسایا۔", "फिर चौदह सौ बासठ में मल ख़ान सियाल यहाँ के हुक्मरान बने, और उन्होंने चनाब के किनारे शहर को दोबारा बसाया।", "chieftain seen from far on horseback by a river with followers, painting style", 1, {"stamp": "1462"}),
  ("سیال خاندان نے یہاں تقریباً ساڑھے تین سو سال حکومت کی۔", "सियाल ख़ानदान ने यहाँ तक़रीबन साढ़े तीन सौ साल हुकूमत की।", "old mud brick fort walls at sunset, painting style", 0, {}),
  ("ان کا علاقہ دریا کے کنارے کی چراگاہوں اور کھیتوں پر پھیلا تھا، اور ان کی دولت ان کے مویشی تھے۔", "उनका इलाक़ा दरिया के किनारे की चरागाहों और खेतों पर फैला था, और उनकी दौलत उनके मवेशी थे।", "large herd of cattle and buffaloes on a riverside pasture, painting style", 0, {}),
  ("اٹھارہ سو سات میں مہاراجہ رنجیت سنگھ نے جھنگ پر قبضہ کیا، مگر اگلے ہی سال سیالوں نے شہر واپس لے لیا۔", "अठारह सौ सात में महाराजा रंजीत सिंह ने झंग पर क़ब्ज़ा किया, मगर अगले ही साल सियालों ने शहर वापस ले लिया।", "painting style of horsemen charging across a dusty plain, dramatic", 1, {"stamp": "1807"}),
  ("کہا جاتا ہے کہ ایک سیال سردار نے پٹھانوں کی مدد سے یہ شہر واپس لیا تھا۔", "कहा जाता है कि एक सियाल सरदार ने पठानों की मदद से यह शहर वापस लिया था।", "horsemen with banners riding toward a mud fort at dawn, painting style", 1, {"stamp": "1808"}),
  ("آخر اٹھارہ سو اٹھارہ میں سیالوں کی حکومت ختم ہو گئی۔", "आख़िर अठारह सौ अठारह में सियालों की हुकूमत ख़त्म हो गई।", "empty courtyard of an old fort with dust in light beams, sad", 0, {"stamp": "1818"}),
  ("انگریز دور میں جھنگ اور تقریباً دو میل دور کا قصبہ مگھیانہ مل کر ایک بلدیہ بنے، جھنگ مگھیانہ۔", "अंग्रेज़ दौर में झंग और तक़रीबन दो मील दूर का क़स्बा मघियाना मिल कर एक बलदिया बने, झंग मघियाना।", "MAP", 0, {"label": "جھنگ مگھیانہ"}),
  ("آج دونوں ایک ہی شہر کا حصہ ہیں، مگر لوگ اب بھی پرانے محلوں کو انہی ناموں سے پکارتے ہیں۔", "आज दोनों एक ही शहर का हिस्सा हैं, मगर लोग अब भी पुराने मोहल्लों को इन्हीं नामों से पुकारते हैं।", "old narrow bazaar with wooden balconies and shops, people seen from far", 1, {}),
 ]),
 ("ہیر رانجھا کا مقبرہ", "emotional", [
  ("ہیر، جھنگ کے سیال قبیلے کی ایک لڑکی تھی، اور رانجھا تخت ہزارہ سے آیا ایک بانسری بجانے والا نوجوان۔", "हीर, झंग के सियाल क़बीले की एक लड़की थी, और रांझा तख़्त हज़ारा से आया एक बाँसुरी बजाने वाला नौजवान।", "young man seen from behind playing a flute while buffaloes graze by a river", 1, {}),
  ("رانجھا ہیر کے باپ کے مویشی چرانے لگا، اور دونوں میں محبت ہو گئی۔", "रांझा हीर के बाप के मवेशी चराने लगा, और दोनों में मोहब्बत हो गई।", "herder seen from far walking with buffaloes along a riverbank at sunset", 1, {}),
  ("مگر گھر والوں نے ہیر کی شادی کسی اور سے کر دی، اور کہانی کا انجام دکھ بھرا ہوا۔", "मगर घर वालों ने हीर की शादी किसी और से कर दी, और कहानी का अंजाम दुख भरा हुआ।", "red wedding dupatta lying on an empty charpai, sad mood, soft light", 0, {}),
  ("یہ ایک لوک کہانی ہے، اور خیال ہے کہ یہ دونوں پندرہویں صدی میں رہتے تھے۔", "यह एक लोक कहानी है, और ख़्याल है कि यह दोनों पंद्रहवीं सदी में रहते थे।", "old punjabi village scene painting with women at a well, warm light", 0, {}),
  ("جھنگ شہر میں فیصل آباد روڈ اور ریلوے لائن کے پاس ان کا مقبرہ ہے۔", "झंग शहर में फ़ैसलाबाद रोड और रेलवे लाइन के पास उनका मक़बरा है।", "small domed tomb near a railway line with trees, afternoon", 0, {"label": "مقبرہ ہیر رانجھا"}),
  ("اندر دونوں ایک ہی قبر میں دفن ہیں۔", "अंदर दोनों एक ही क़ब्र में दफ़्न हैं।", "simple grave covered with a green cloth and flower petals, soft light", 0, {"hit": True}),
  ("مقبرے پر لگی تختی کے مطابق ان کا انتقال چودہ سو اکہتر کے قریب ہوا، مگر مقبرہ کب بنا، یہ معلوم نہیں۔", "मक़बरे पर लगी तख़्ती के मुताबिक़ उनका इंतक़ाल चौदह सौ इकहत्तर के क़रीब हुआ, मगर मक़बरा कब बना, यह मालूम नहीं।", "close up of an old marble plaque with faded writing", 0, {"stamp": "~1471"}),
  ("بعد میں شاعر وارث شاہ نے یہ کہانی پنجابی شاعری میں لکھی، اور یہ ہمیشہ کے لیے امر ہو گئی۔", "बाद में शायर वारिस शाह ने यह कहानी पंजाबी शायरी में लिखी, और यह हमेशा के लिए अमर हो गई।", "old handwritten punjabi manuscript with a quill, candle light", 0, {}),
  ("ہیر کی کہانی پر بعد میں بہت سی فلمیں اور گیت بھی بنے، پاکستان اور ہندوستان دونوں میں۔", "हीर की कहानी पर बाद में बहुत सी फ़िल्में और गीत भी बने, पाकिस्तान और हिंदुस्तान दोनों में।", "old film reel and a vintage movie poster on a wall, nostalgic", 0, {}),
  ("آج بھی لوگ یہاں آتے ہیں، اور سچی محبت کی دعا مانگتے ہیں۔", "आज भी लोग यहाँ आते हैं, और सच्ची मोहब्बत की दुआ माँगते हैं।", "visitors seen from far at a small shrine with lamps at dusk", 1, {}),
 ]),
 ("سلطان باہو", "warm", [
  ("جھنگ کی مٹی نے ایک اور بڑے صوفی شاعر کو جنم دیا۔ سلطان باہو۔", "झंग की मिट्टी ने एक और बड़े सूफ़ी शायर को जन्म दिया। सुल्तान बाहू।", "white shrine with a green dome reflecting in water, morning", 0, {"label": "سلطان باہو"}),
  ("وہ تقریباً سولہ سو تیس میں شورکوٹ میں پیدا ہوئے، اور سولہ سو اکانوے کے قریب ان کا انتقال ہوا۔", "वह तक़रीबन सोलह सौ तीस में शोरकोट में पैदा हुए, और सोलह सौ इक्यानवे के क़रीब उनका इंतक़ाल हुआ।", "MAP", 0, {"stamp": "1630–1691"}),
  ("ان کے پنجابی ابیات آج بھی گائے جاتے ہیں، جن کے ہر مصرعے کے آخر میں 'ہو' آتا ہے۔", "उनके पंजाबी अबियात आज भी गाए जाते हैं, जिनके हर मिसरे के आख़िर में 'हू' आता है।", "qawwali musicians seen from far singing at a shrine courtyard at night", 1, {"hit": True}),
  ("ان کا مزار گڑھ مہاراجہ میں ہے، جہاں ہر سال عرس ہوتا ہے۔", "उनका मज़ार गढ़ महाराजा में है, जहाँ हर साल उर्स होता है।", "crowd seen from far at a shrine festival with lights and flags", 1, {}),
  ("عرس کے دنوں میں دور دور سے لوگ آتے ہیں، ڈھول بجتے ہیں اور لنگر بٹتا ہے۔", "उर्स के दिनों में दूर दूर से लोग आते हैं, ढोल बजते हैं और लंगर बटता है।", "big cooking pots over fire with food being served, people seen from far", 1, {}),
  ("کہا جاتا ہے کہ زائرین پہلے شورکوٹ میں ان کے والدین کی قبروں پر جاتے ہیں۔", "कहा जाता है कि ज़ायरीन पहले शोरकोट में उनके वालिदैन की क़ब्रों पर जाते हैं।", "two small old tombs under a big tree, quiet morning", 0, {}),
 ]),
 ("نوبل انعام کا شہر", "upbeat", [
  ("جھنگ ایک اور وجہ سے بھی دنیا میں جانا جاتا ہے۔", "झंग एक और वजह से भी दुनिया में जाना जाता है।", "old classroom with wooden desks and a blackboard full of equations", 0, {}),
  ("پاکستان کے سائنسدان ڈاکٹر عبدالسلام کا گھر یہیں ہے، اور ان کی ابتدائی زندگی اسی علاقے میں گزری۔", "पाकिस्तान के साइंसदान डॉक्टर अब्दुस्सलाम का घर यहीं है, और उनकी इब्तिदाई ज़िंदगी इसी इलाक़े में गुज़री।", "old brick house in a narrow street, afternoon light, no people", 0, {}),
  ("انیس سو اناسی میں انہیں فزکس کا نوبل انعام ملا۔ وہ یہ انعام پانے والے پہلے پاکستانی تھے۔", "उन्नीस सौ उनासी में उन्हें फ़िज़िक्स का नोबेल इनआम मिला। वह यह इनआम पाने वाले पहले पाकिस्तानी थे।", "gold medal on a dark velvet cloth, close up, dramatic light", 0, {"stamp": "1979", "hit": True}),
  ("انہوں نے بعد میں اٹلی میں ایک بین الاقوامی مرکز قائم کرنے میں بھی اہم کردار ادا کیا، جہاں غریب ملکوں کے سائنسدان پڑھنے آتے ہیں۔", "उन्होंने बाद में इटली में एक बैनुल अक़वामी मरकज़ क़ायम करने में भी अहम किरदार अदा किया, जहाँ ग़रीब मुल्कों के साइंसदान पढ़ने आते हैं।", "modern research center by the sea with trees, sunny", 0, {}),
  ("انہوں نے قدرت کی دو بنیادی قوتوں کو ایک نظریے میں جوڑنے پر کام کیا تھا۔", "उन्होंने क़ुदरत की दो बुनियादी क़ुव्वतों को एक नज़रिये में जोड़ने पर काम किया था।", "abstract glowing particles merging in space, scientific visual", 0, {}),
 ]),
 ("دریاؤں کا سنگم", "warm", [
  ("جھنگ ضلع میں دو بڑے دریا، چناب اور جہلم، آپس میں ملتے ہیں۔", "झंग ज़िले में दो बड़े दरिया, चनाब और जेहलम, आपस में मिलते हैं।", "MAP", 0, {"label": "چناب + جہلم"}),
  ("اسی پانی سے یہاں کے کھیت سیراب ہوتے ہیں، جہاں گندم، کپاس اور گنا اگتا ہے۔", "इसी पानी से यहाँ के खेत सैराब होते हैं, जहाँ गेहूँ, कपास और गन्ना उगता है।", "canal water flowing into green wheat fields, sunrise", 0, {}),
  ("سردیوں میں دریا کے کنارے پرندے آتے ہیں، اور مچھیرے کشتیوں میں جال ڈالتے ہیں۔", "सर्दियों में दरिया के किनारे परिंदे आते हैं, और मछेरे कश्तियों में जाल डालते हैं।", "fisherman seen from far casting a net from a small boat in morning fog", 1, {}),
  ("دریا کے کنارے کی چراگاہوں میں بھینسیں اور گائیں چرتی ہیں، بالکل ویسے جیسے ہیر کی کہانی میں۔", "दरिया के किनारे की चरागाहों में भैंसें और गाएँ चरती हैं, बिल्कुल वैसे जैसे हीर की कहानी में।", "buffaloes wading in a river at sunset with a herder seen from far", 1, {}),
 ]),
 ("خدا حافظ جھنگ", "emotional", [
  ("ایک شہر جو سیالوں نے بسایا، جہاں ہیر رانجھا سوتے ہیں، اور جہاں سلطان باہو کی صدا گونجتی ہے۔", "एक शहर जो सियालों ने बसाया, जहाँ हीर रांझा सोते हैं, और जहाँ सुल्तान बाहू की सदा गूँजती है।", "river at dusk with a shrine dome far on the bank", 0, {}),
  ("یہ تھا جھنگ۔", "यह था झंग।", "lamps glowing at a small tomb at night, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road along a river at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Abdus Salam (Nobel Prize 1979; ICTP)", "https://en.wikipedia.org/wiki/Abdus_Salam"),
 ("Wikipedia, Jhang (2023: 606,533; Jhang Sial; Maghiana)", "https://en.wikipedia.org/wiki/Jhang"),
 ("Wikipedia, Jhang District", "https://en.wikipedia.org/wiki/Jhang_District"),
 ("CityPopulation.de, Jhang District", "https://www.citypopulation.de/en/pakistan/punjab/admin/711__jhang"),
 ("District Government Jhang, Our history (Mal Khan Sial 1462–1503)", "https://jhang.punjab.gov.pk/our-history"),
 ("Punjab Police Jhang, History (Rai Sial 1288)", "https://dpojng.punjabpolice.gov.pk/node/182"),
 ("Wikipedia, Sial dynasty (1807, 1808, 1818)", "https://en.wikipedia.org/wiki/Sial_dynasty"),
 ("Wikipedia, Tomb of Heer Ranjha (single grave; plaque ~1471)", "https://en.wikipedia.org/wiki/Tomb_of_Heer_Ranjha"),
 ("Dawn, The Jhang of Sultan", "https://www.dawn.com/news/1020449/the-jhang-of-sultan"),
 ("Daily Times, A visit to the shrine of Sultan Bahu", "https://dailytimes.com.pk/122924/a-visit-to-the-shrine-of-sultan-bahu-in-jhang/"),
 ("District Government Jhang, Important personalities", "https://jhang.punjab.gov.pk/node/84"),
 ("Wikipedia, House of Abdus Salam", "https://en.wikipedia.org/wiki/House_of_Abdus_Salam"),
 ("The News (TNS), The city of Jhang", "https://thenews.com.pk/tns/detail/560100-city-of-jhang"),
 ("Dawn, In search of Jhang, circa 1970", "https://www.dawn.com/news/1417579"),
]

build({"title": "Jhang ki Sair: Heer Ranjha ka Shehar | جھنگ کی سیر: ہیر رانجھا کا شہر",
       "title_ur": "جھنگ کی سیر: ہیر رانجھا کا شہر", "thumb_ur": "جھنگ: ایک قبر، دو نام", "place": "Jhang, Pakistan"},
      ['31.27,72.32', 'جھنگ', 'PAK', 'فیصل آباد@31.42,73.08', 'سرگودھا@32.08,72.67', 'شورکوٹ@30.83,72.07'],
      chapters, sources, 'jhang.json')
