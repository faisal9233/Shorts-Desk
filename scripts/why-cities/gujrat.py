from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کچا گھڑا", "emotional", [
  ("رات کا اندھیرا ہے، اور دریائے چناب کی لہریں تیز ہیں۔", "रात का अंधेरा है, और दरियाए चनाब की लहरें तेज़ हैं।", "dark river at night with moonlight on fast waves, mysterious", 0, S),
  ("ایک لڑکی مٹی کا گھڑا لے کر دریا میں اترتی ہے، دوسرے کنارے تک جانے کے لیے۔", "एक लड़की मिट्टी का घड़ा ले कर दरिया में उतरती है, दूसरे किनारे तक जाने के लिए।", "silhouette of a woman seen from far behind holding a clay pot at a riverbank at night", 1, {"hit": True}),
  ("یہ سوہنی کی کہانی ہے، اور اس کی جڑیں جس شہر سے جڑی ہیں، وہ آج پنکھوں اور فرنیچر کا شہر ہے۔", "यह सोहनी की कहानी है, और इसकी जड़ें जिस शहर से जुड़ी हैं, वह आज पंखों और फ़र्नीचर का शहर है।", "rows of ceiling fans being assembled in a workshop, warm light", 0, {}),
  ("آج ہم چلیں گے گجرات کی سیر پر۔", "आज हम चलेंगे गुजरात की सैर पर।", "aerial view of a punjabi city with fields and a river nearby, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("یہ گجرات پاکستان کے پنجاب میں ہے، بھارت کی ریاست گجرات نہیں۔ دونوں کے نام ملتے جلتے ہیں، مگر یہ الگ جگہیں ہیں۔", "यह गुजरात पाकिस्तान के पंजाब में है, भारत की रियासत गुजरात नहीं। दोनों के नाम मिलते जुलते हैं, मगर यह अलग जगहें हैं।", "MAP", 0, {"label": "گجرات، پنجاب"}),
  ("یہ شہر دو بڑے دریاؤں، جہلم اور چناب کے بیچ کی زمین پر ہے۔", "यह शहर दो बड़े दरियाओं, जेहलम और चनाब के बीच की ज़मीन पर है।", "MAP", 0, {}),
  ("لاہور سے پشاور جانے والی جی ٹی روڈ بھی اسی شہر سے گزرتی ہے۔", "लाहौर से पेशावर जाने वाली जी टी रोड भी इसी शहर से गुज़रती है।", "busy grand trunk road with colorful trucks and buses, aerial, afternoon", 0, {"label": "G.T. Road"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً پانچ لاکھ چوہتر ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन पाँच लाख चौहत्तर हज़ार थी।", "busy city chowk with traffic and shops, people seen from far, afternoon", 1, {"stamp": "574,240"}),
  ("اور پورے ضلع میں تقریباً بتیس لاکھ لوگ رہتے ہیں۔", "और पूरे ज़िले में तक़रीबन बत्तीस लाख लोग रहते हैं।", "green wheat fields with village houses and a canal, morning", 0, {"stamp": "3,219,375"}),
  ("ضلع میں کھاریاں اور سرائے عالمگیر جیسے قصبے بھی ہیں۔", "ज़िले में खारियाँ और सराय आलमगीर जैसे क़स्बे भी हैं।", "MAP", 0, {}),
  ("اس علاقے کے بہت سے لوگ یورپ اور دوسرے ملکوں میں کام کرتے ہیں، اور گاؤں میں ان کے بنائے بڑے بڑے گھر نظر آتے ہیں۔", "इस इलाक़े के बहुत से लोग यूरोप और दूसरे मुल्कों में काम करते हैं, और गाँव में उनके बनाए बड़े बड़े घर नज़र आते हैं।", "large modern houses in a village among green fields, aerial, morning", 0, {}),
  ("آج گجرات ایک ڈویژن کا صدر مقام بھی ہے۔", "आज गुजरात एक डिवीज़न का सदर मक़ाम भी है।", "government building with a clock tower and trees, daylight", 0, {}),
 ]),
 ("اکبر کا قلعہ", "epic", [
  ("ایک روایت کے مطابق یہ علاقہ بہت پرانا ہے، اور اسے صدیوں پہلے آباد کیا گیا۔", "एक रिवायत के मुताबिक़ यह इलाक़ा बहुत पुराना है, और इसे सदियों पहले आबाद किया गया।", "ancient mound with pottery shards in a field, soft light", 0, {}),
  ("مگر شہر کی موجودہ شکل مغل بادشاہ اکبر کے دور میں بنی۔", "मगर शहर की मौजूदा शक्ल मुग़ल बादशाह अकबर के दौर में बनी।", "mughal emperor's procession seen from far with elephants, painting style", 1, {}),
  ("اکبر نے یہاں ایک قلعہ بنوایا، اور گوجر لوگوں کو یہاں بسایا۔ اسی سے نام پڑا، گجرات۔", "अकबर ने यहाँ एक क़िला बनवाया, और गूजर लोगों को यहाँ बसाया। इसी से नाम पड़ा, गुजरात।", "old brick fort gate with arches in an old city, afternoon light", 0, {"label": "گجرات", "hit": True}),
  ("گوجر پرانے زمانے سے مویشی پالنے والے لوگ تھے، اور ان کے نام پر اس خطے میں کئی جگہیں ہیں۔", "गूजर पुराने ज़माने से मवेशी पालने वाले लोग थे, और उनके नाम पर इस ख़ित्ते में कई जगहें हैं।", "herders seen from far with cattle on a dusty plain at sunset, painting style", 1, {}),
  ("قلعے کی تعمیر کی تاریخ ایک فارسی مصرعے میں چھپی ہے۔ 'گجرات بسائی اکبر آباد'۔", "क़िले की तामीर की तारीख़ एक फ़ारसी मिसरे में छुपी है। 'गुजरात बसाई अकबराबाद'।", "persian calligraphy verse on an old stone, close up, side light", 0, {}),
  ("اس مصرعے کے حروف کے عدد جوڑنے سے پندرہ سو اسی کا سال نکلتا ہے، اگرچہ کچھ ذرائع اور تاریخیں بھی بتاتے ہیں۔", "इस मिसरे के हुरूफ़ के अदद जोड़ने से पंद्रह सौ अस्सी का साल निकलता है, अगरचे कुछ ज़राए और तारीख़ें भी बताते हैं।", "MAP", 0, {"stamp": "1580"}),
  ("آج قلعے کا بہت کم حصہ بچا ہے، مگر پرانے شہر کی گلیاں اب بھی اسی کے گرد بنی ہیں۔", "आज क़िले का बहुत कम हिस्सा बचा है, मगर पुराने शहर की गलियाँ अब भी इसी के गिर्द बनी हैं।", "narrow old city lanes around old brick walls, people seen from far", 1, {}),
 ]),
 ("بادشاہ کا راز", "mystery", [
  ("سولہ سو ستائیس میں مغل بادشاہ جہانگیر کشمیر سے واپس آ رہا تھا۔", "सोलह सौ सत्ताईस में मुग़ल बादशाह जहांगीर कश्मीर से वापस आ रहा था।", "royal caravan seen from far descending from green mountains, painting style", 1, {"stamp": "1627"}),
  ("راستے میں اس کا انتقال ہو گیا۔", "रास्ते में उसका इंतक़ाल हो गया।", "empty royal tent at dusk with lamps, sad mood", 0, {}),
  ("پنجاب حکومت کی ویب سائٹ کے مطابق یہ خبر کچھ دیر کے لیے چھپائی گئی، تاکہ کوئی بغاوت نہ ہو۔", "पंजाब हुकूमत की वेबसाइट के मुताबिक़ यह ख़बर कुछ देर के लिए छुपाई गई, ताकि कोई बग़ावत न हो।", "guards seen from far standing silently outside a tent at night", 1, {"hit": True}),
  ("اور کہا جاتا ہے کہ اس کے جسم کے کچھ اندرونی حصے گجرات میں دفن کیے گئے، اور باقی جسم لاہور لے جایا گیا۔", "और कहा जाता है कि उसके जिस्म के कुछ अंदरूनी हिस्से गुजरात में दफ़्न किए गए, और बाक़ी जिस्म लाहौर ले जाया गया।", "MAP", 0, {}),
  ("جہانگیر کا مقبرہ آج لاہور کے پاس شاہدرہ میں ہے، جس کی سیر ہم لاہور کی قسط میں کر چکے ہیں۔", "जहांगीर का मक़बरा आज लाहौर के पास शाहदरा में है, जिसकी सैर हम लाहौर की क़िस्त में कर चुके हैं।", "grand red sandstone mughal tomb with minarets in a garden, morning", 0, {}),
  ("آج بھی اس یاد میں یہاں ہر سال ایک میلہ لگتا ہے، جسے میلہ شاہ جہانگیر کہتے ہیں۔", "आज भी इस याद में यहाँ हर साल एक मेला लगता है, जिसे मेला शाह जहांगीर कहते हैं।", "village fair with stalls, swings and people seen from far, afternoon", 1, {"label": "میلہ شاہ جہانگیر"}),
  ("میلے میں کشتی، جھولے، مٹھائیاں اور لوک گیت ہوتے ہیں، اور آس پاس کے گاؤں سے لوگ آتے ہیں۔", "मेले में कुश्ती, झूले, मिठाइयाँ और लोक गीत होते हैं, और आस पास के गाँव से लोग आते हैं।", "colorful sweets stall at a village fair, close up, warm light", 0, {}),
 ]),
 ("سوہنی مہینوال", "emotional", [
  ("کہانی کے مطابق سوہنی گجرات کے ایک کمہار کی بیٹی تھی۔", "कहानी के मुताबिक़ सोहनी गुजरात के एक कुम्हार की बेटी थी।", "potter's wheel spinning with wet clay, hands of an old man, close up", 1, {}),
  ("وہ خود بھی برتنوں پر خوبصورت نقش بناتی تھی، اور اس کے باپ کے برتن دور دور تک مشہور تھے۔", "वह ख़ुद भी बर्तनों पर ख़ूबसूरत नक़्श बनाती थी, और उसके बाप के बर्तन दूर दूर तक मशहूर थे।", "painted clay pots with floral designs drying in the sun, close up", 0, {}),
  ("بخارا سے ایک تاجر آیا، جو اس کی محبت میں یہیں رہ گیا، اور بھینسیں چرانے لگا۔ لوگ اسے مہینوال کہنے لگے۔", "बुख़ारा से एक ताजिर आया, जो उसकी मोहब्बत में यहीं रह गया, और भैंसें चराने लगा। लोग उसे महीनवाल कहने लगे।", "young man seen from far behind herding buffaloes along a river, sunset", 1, {"label": "مہینوال"}),
  ("مگر سوہنی کی شادی کسی اور سے کر دی گئی۔", "मगर सोहनी की शादी किसी और से कर दी गई।", "red bridal dupatta hanging in a dim room, sad", 0, {}),
  ("پھر بھی وہ ہر رات ایک پکے ہوئے گھڑے کے سہارے چناب تیر کر مہینوال سے ملنے جاتی۔", "फिर भी वह हर रात एक पके हुए घड़े के सहारे चनाब तैर कर महीनवाल से मिलने जाती।", "clay pot floating on dark river water under moonlight", 0, {}),
  ("ایک رات کسی نے اس کا پکا گھڑا بدل کر کچا گھڑا رکھ دیا۔", "एक रात किसी ने उसका पक्का घड़ा बदल कर कच्चा घड़ा रख दिया।", "unbaked clay pot dissolving in water, close up, dramatic", 0, {"hit": True}),
  ("گھڑا پانی میں گھل گیا، اور سوہنی دریا میں ڈوب گئی۔", "घड़ा पानी में घुल गया, और सोहनी दरिया में डूब गई।", "dark river surface with ripples fading, moonlight, sad", 0, {}),
  ("یہ ایک لوک کہانی ہے، اور اس کے کئی روپ ہیں۔ مگر آج بھی پنجاب میں یہ گیتوں میں زندہ ہے۔", "यह एक लोक कहानी है, और इसके कई रूप हैं। मगर आज भी पंजाब में यह गीतों में ज़िंदा है।", "folk singer seen from behind with a tumbi instrument under a tree, evening", 1, {}),
 ]),
 ("دو لڑائیاں", "epic", [
  ("اٹھارہ سو انچاس میں گجرات کے علاقے میں دو بڑی لڑائیاں ہوئیں، انگریزوں اور سکھوں کے بیچ۔", "अठारह सौ उनचास में गुजरात के इलाक़े में दो बड़ी लड़ाइयाँ हुईं, अंग्रेज़ों और सिखों के बीच।", "painting style of two armies on a plain with smoke and banners, dramatic", 1, {"stamp": "1849"}),
  ("پہلی، تیرہ جنوری کو چلیانوالہ میں۔ یہ بہت خونریز تھی، مگر اس میں کوئی واضح فاتح نہ بنا۔", "पहली, तेरह जनवरी को चिलियांवाला में। यह बहुत ख़ूनरेज़ थी, मगर इसमें कोई वाज़ेह फ़ातेह न बना।", "MAP", 0, {"label": "چلیانوالہ"}),
  ("چلیانوالہ میں آج بھی ایک یادگار کھڑی ہے، جو اس دن مارے گئے فوجیوں کی یاد دلاتی ہے۔", "चिलियांवाला में आज भी एक यादगार खड़ी है, जो उस दिन मारे गए फ़ौजियों की याद दिलाती है।", "tall old stone obelisk memorial in an open field, cloudy sky", 0, {}),
  ("دوسری، اکیس فروری کو گجرات کے پاس۔ اس میں انگریزوں کو فیصلہ کن فتح ملی۔", "दूसरी, इक्कीस फ़रवरी को गुजरात के पास। इसमें अंग्रेज़ों को फ़ैसला कुन फ़तह मिली।", "cannons firing on an open field with smoke clouds, painting style", 0, {"hit": True}),
  ("اسی سال انگریزوں نے پورا پنجاب اپنی سلطنت میں شامل کر لیا۔", "इसी साल अंग्रेज़ों ने पूरा पंजाब अपनी सल्तनत में शामिल कर लिया।", "old colonial map of punjab with new borders, parchment", 0, {}),
  ("یوں گجرات کے میدان پنجاب کی تاریخ کا ایک بڑا موڑ بن گئے۔", "यूँ गुजरात के मैदान पंजाब की तारीख़ का एक बड़ा मोड़ बन गए।", "empty wide field at sunset with long grass moving in wind", 0, {}),
 ]),
 ("پنکھوں کا شہر", "upbeat", [
  ("آج گجرات کو پنکھوں کا شہر کہا جاتا ہے۔", "आज गुजरात को पंखों का शहर कहा जाता है।", "rows of shiny new ceiling fans hanging in a showroom", 0, {"label": "City of Fans", "hit": True}),
  ("پاکستان میں بننے والے زیادہ تر پنکھے یہیں بنتے ہیں، اور یہاں ساڑھے تین سو سے زیادہ کارخانے ہیں۔", "पाकिस्तान में बनने वाले ज़्यादा तर पंखे यहीं बनते हैं, और यहाँ साढ़े तीन सौ से ज़्यादा कारख़ाने हैं।", "workers seen from behind assembling fan motors on a production line", 1, {"stamp": "350+"}),
  ("یہاں چھت کے پنکھے، پیڈسٹل پنکھے اور ایگزاسٹ پنکھے سب بنتے ہیں، اور یہ کئی ملکوں کو بھی بھیجے جاتے ہیں۔", "यहाँ छत के पंखे, पेडेस्टल पंखे और एग्ज़ॉस्ट पंखे सब बनते हैं, और यह कई मुल्कों को भी भेजे जाते हैं।", "stacked boxes of fans in a warehouse ready for shipping", 0, {}),
  ("یہاں کا لکڑی کا فرنیچر بھی مشہور ہے۔ اس کے بھی ساڑھے تین سو سے زیادہ یونٹ ہیں۔", "यहाँ का लकड़ी का फ़र्नीचर भी मशहूर है। इसके भी साढ़े तीन सौ से ज़्यादा यूनिट हैं।", "carpenter's hands carving a wooden chair leg, sawdust, warm light", 1, {}),
  ("یہاں کے کاریگر ٹھوس لکڑی پر ہاتھ سے نقش و نگار بناتے ہیں، اور یہ ہنر نسلوں سے چلا آ رہا ہے۔", "यहाँ के कारीगर ठोस लकड़ी पर हाथ से नक़्श ओ निगार बनाते हैं, और यह हुनर नस्लों से चला आ रहा है।", "intricately carved wooden bed headboard, close up, warm light", 0, {}),
  ("کبھی یہاں کے مٹی کے برتن بھی بہت مشہور تھے، مگر ایک رپورٹ کے مطابق اب ان کے زیادہ تر کارخانے بند ہو چکے ہیں۔", "कभी यहाँ के मिट्टी के बर्तन भी बहुत मशहूर थे, मगर एक रिपोर्ट के मुताबिक़ अब इनके ज़्यादा तर कारख़ाने बंद हो चुके हैं।", "abandoned pottery kiln with broken pots, dusty light, sad mood", 0, {}),
  ("یوں سوہنی کے کمہار باپ کی کہانی سے لے کر آج تک، یہ شہر ہاتھ کے ہنر کا شہر رہا ہے۔", "यूँ सोहनी के कुम्हार बाप की कहानी से ले कर आज तक, यह शहर हाथ के हुनर का शहर रहा है।", "close up of hands shaping clay on a wheel, warm light", 1, {}),
 ]),
 ("خدا حافظ گجرات", "emotional", [
  ("ایک شہر جو اکبر نے بسایا، جہاں جہانگیر کا راز دفن ہے، اور جس کے پاس چناب سوہنی کی کہانی سناتا ہے۔", "एक शहर जो अकबर ने बसाया, जहाँ जहांगीर का राज़ दफ़्न है, और जिसके पास चनाब सोहनी की कहानी सुनाता है।", "river chenab at sunset with a clay pot on the bank", 0, {}),
  ("یہ تھا گجرات۔", "यह था गुजरात।", "fan factory lights at night, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road between green fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gujrat, Pakistan (2023: 574,240)", "https://en.wikipedia.org/wiki/Gujrat,_Pakistan"),
 ("Wikipedia, Gujrat District (2023: 3,219,375)", "https://en.wikipedia.org/wiki/Gujrat_District"),
 ("CityPopulation.de, Gujrat District", "https://www.citypopulation.de/en/pakistan/punjab/admin/709__gujrat"),
 ("Wikipedia, Gujrat Fort (chronogram; dates vary)", "https://en.wikipedia.org/wiki/Gujrat_Fort"),
 ("PakHeritage, Gujrat Fort", "https://pakheritage.org/gujrat-fort/"),
 ("District Government Gujrat, Our history (Jahangir; Mela Shah Jahangir)", "https://gujrat.punjab.gov.pk/node/107"),
 ("Wikipedia, Sohni Mahiwal", "https://en.wikipedia.org/wiki/Sohni_Mahiwal"),
 ("World History Encyclopedia, Battle of Chillianwala (13 Jan 1849)", "https://www.worldhistory.org/article/2140/battle-of-chillianwala"),
 ("Wikipedia, Battle of Gujrat (21 Feb 1849)", "https://en.wikipedia.org/wiki/Battle_of_Gujrat"),
 ("National Army Museum, Second Sikh War", "https://www.nam.ac.uk/explore/second-sikh-war"),
 ("Dawn, Fan manufacturing hub", "https://www.dawn.com/news/1199495/fan-manufacturing-hub"),
 ("State Bank of Pakistan, Fan industry report", "https://www.sbp.org.pk/departments/ihfd/Sub-Segment%20Booklets/Fan%20Industry%20Report.pdf"),
 ("TDAP, Report on wooden furniture (2023)", "https://tdap.gov.pk/wp-content/uploads/2023/10/Report-on-Wooden-Furniture-Updated-on-17-Oct-2023.pdf"),
 ("The News, Pottery industry on brink of collapse", "https://www.thenews.com.pk/print/1215640-pottery-industry-on-brink-of-collapse"),
]

build({"title": "Gujrat ki Sair: Sohni aur Pankhon ka Shehar | گجرات کی سیر: سوہنی اور پنکھوں کا شہر",
       "title_ur": "گجرات کی سیر: سوہنی اور پنکھوں کا شہر", "thumb_ur": "گجرات: کچا گھڑا", "place": "Gujrat, Pakistan"},
      ['32.57,74.08', 'گجرات', 'PAK', 'لاہور@31.55,74.34', 'جہلم@32.93,73.73', 'چلیانوالہ@32.66,73.60'],
      chapters, sources, 'gujrat.json')
