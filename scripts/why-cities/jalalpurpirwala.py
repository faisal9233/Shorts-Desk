from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو دریاؤں کے بیچ", "mystery", [
  ("ستمبر دو ہزار پچیس۔ ایک پورا شہر خالی کرایا جا رہا ہے، کیونکہ دو دریا ایک ساتھ بپھرے ہوئے ہیں۔", "सितंबर दो हज़ार पच्चीस। एक पूरा शहर ख़ाली कराया जा रहा है, क्योंकि दो दरिया एक साथ बिफरे हुए हैं।", "families seen from far leaving a town with belongings on tractors, flood water nearby", 1, {**S, "stamp": "09.2025"}),
  ("ایک طرف چناب ہے، اور دوسری طرف ستلج۔", "एक तरफ़ चनाब है, और दूसरी तरफ़ सतलज।", "MAP", 0, {"hit": True}),
  ("یہ وہ شہر ہے جو ایک بزرگ کے نام پر بسا، اور جس کی پہچان اس کے مزار اور پرانا قلعہ ہیں۔", "यह वह शहर है जो एक बुज़ुर्ग के नाम पर बसा, और जिसकी पहचान इसके मज़ार और पुराना क़िला हैं।", "old shrine dome with blue tiles at sunset", 0, {}),
  ("آج ہم چلیں گے جلال پور پیر والا کی سیر پر۔", "आज हम चलेंगे जलालपुर पीरवाला की सैर पर।", "aerial view of a small town among fields and rivers, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جلال پور پیر والا پنجاب کے ضلع ملتان کی ایک تحصیل اور شہر ہے۔", "जलालपुर पीरवाला पंजाब के ज़िले मुल्तान की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ ملتان شہر سے تقریباً نوے کلومیٹر جنوب میں ہے۔", "यह मुल्तान शहर से तक़रीबन नब्बे किलोमीटर दक्षिण में है।", "MAP", 0, {"stamp": "~90 km"}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً نواسی ہزار سات سو تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन नवासी हज़ार सात सौ थी।", "town street with shops and rickshaws, people seen from far, morning", 1, {"stamp": "89,679"}),
  ("اور پوری تحصیل کی آبادی تقریباً چھ لاکھ آٹھ ہزار۔", "और पूरी तहसील की आबादी तक़रीबन छह लाख आठ हज़ार।", "villages and fields in a river plain, aerial", 0, {"stamp": "608,488", "hit": True}),
  ("یہاں سرائیکی زبان بولی جاتی ہے، اور زیادہ تر لوگ کھیتی باڑی سے جڑے ہیں۔", "यहाँ सराइकी ज़बान बोली जाती है, और ज़्यादा तर लोग खेती बाड़ी से जुड़े हैं।", "farmers seen from far in a cotton field, afternoon", 1, {}),
 ]),
 ("نام اور مزار", "warm", [
  ("کہا جاتا ہے کہ شہر کا نام صوفی بزرگ جلال الدین سرخ پوش بخاری کے نام پر رکھا گیا۔", "कहा जाता है कि शहर का नाम सूफ़ी बुज़ुर्ग जलालुद्दीन सुर्ख़ पोश बुख़ारी के नाम पर रखा गया।", "sufi shrine courtyard with pigeons and lamps, golden light", 0, {"label": "جلال پور"}),
  ("اور پیر والا، یعنی پیر کا شہر، اسی نسبت سے نام کا حصہ بنا۔", "और पीरवाला, यानी पीर का शहर, इसी निस्बत से नाम का हिस्सा बना।", "town signboard at the entrance of a town, close up", 0, {"hit": True}),
  ("شہر میں ان کا مزار ایک اہم زیارت گاہ ہے، جہاں دور دور سے لوگ آتے ہیں۔", "शहर में इनका मज़ार एक अहम ज़ियारत गाह है, जहाँ दूर दूर से लोग आते हैं।", "visitors seen from far at a shrine gate in the evening", 1, {}),
  ("یہاں ایک اور قدیم مزار بھی ہے، مگر دو ہزار تیرہ کی ایک رپورٹ کے مطابق اس کی حالت خراب ہو رہی تھی۔", "यहाँ एक और क़दीम मज़ार भी है, मगर दो हज़ार तेरह की एक रिपोर्ट के मुताबिक़ इसकी हालत ख़राब हो रही थी।", "old crumbling tomb with faded tiles, grey light", 0, {"stamp": "2013"}),
  ("ایک ذریعے کے مطابق یہاں سترہویں صدی کا ایک قلعہ بھی ہے، جو مغل بادشاہ اورنگزیب کے دور سے جوڑا جاتا ہے۔", "एक ज़रिये के मुताबिक़ यहाँ सत्रहवीं सदी का एक क़िला भी है, जो मुग़ल बादशाह औरंगज़ेब के दौर से जोड़ा जाता है।", "old brick fort walls with a bastion, afternoon", 0, {"label": "قلعہ"}),
 ]),
 ("پانی کا امتحان", "sad", [
  ("جلال پور پیر والا دو بڑے دریاؤں کے بیچ کی زمین پر ہے۔ یہی بات اسے زرخیز بھی بناتی ہے، اور خطرے میں بھی ڈالتی ہے۔", "जलालपुर पीरवाला दो बड़े दरियाओं के बीच की ज़मीन पर है। यही बात इसे ज़रख़ेज़ भी बनाती है, और ख़तरे में भी डालती है।", "MAP", 0, {}),
  ("دو ہزار پچیس کے سیلاب میں دریاؤں نے بند توڑ دیے، اور درجنوں گاؤں پانی میں ڈوب گئے۔", "दो हज़ार पच्चीस के सैलाब में दरियाओं ने बंद तोड़ दिए, और दर्जनों गाँव पानी में डूब गए।", "flooded villages with only rooftops visible, aerial, grey sky", 0, {"hit": True}),
  ("ایک رپورٹ کے مطابق گیارہ ستمبر تک تحصیل کا تقریباً نوے فیصد دیہی علاقہ زیر آب تھا۔", "एक रिपोर्ट के मुताबिक़ ग्यारह सितंबर तक तहसील का तक़रीबन नब्बे फ़ीसद देही इलाक़ा ज़ेर ए आब था।", "MAP", 0, {"stamp": "~90%"}),
  ("شہر کو مکمل طور پر خالی کرایا گیا، اور لوگ کشتیوں اور ٹرالیوں پر سامان لے کر نکلے۔", "शहर को मुकम्मल तौर पर ख़ाली कराया गया, और लोग कश्तियों और ट्रॉलियों पर सामान ले कर निकले।", "rescue boats carrying people through flood water", 1, {}),
  ("بڑے شہروں اور بیراجوں کو بچانے کے لیے کچھ جگہوں پر بند جان بوجھ کر بھی کاٹے گئے۔", "बड़े शहरों और बैराजों को बचाने के लिए कुछ जगहों पर बंद जान बूझ कर भी काटे गए।", "excavator cutting an earthen embankment beside a swollen river", 0, {}),
  ("کچھ ہفتوں بعد چناب کا پانی اترنے لگا، اور لوگ آہستہ آہستہ اپنے گاؤں واپس لوٹنے لگے۔", "कुछ हफ़्तों बाद चनाब का पानी उतरने लगा, और लोग आहिस्ता आहिस्ता अपने गाँव वापस लौटने लगे।", "families seen from far walking back to muddy villages, soft morning light", 1, {}),
 ]),
 ("کھیت اور کپاس", "upbeat", [
  ("دریاؤں کی لائی ہوئی مٹی اس علاقے کو بہت زرخیز بناتی ہے۔", "दरियाओं की लाई हुई मिट्टी इस इलाक़े को बहुत ज़रख़ेज़ बनाती है।", "rich dark soil being ploughed, close up", 0, {}),
  ("یہاں کپاس، گندم، گنا اور آم کے باغ عام ہیں۔", "यहाँ कपास, गेहूँ, गन्ना और आम के बाग़ आम हैं।", "mango orchard with hanging fruit, golden light", 0, {"hit": True}),
  ("ملتان کی طرح یہاں کی گرمیاں بھی بہت سخت ہوتی ہیں، مگر سردیوں کی صبحیں دھند میں لپٹی رہتی ہیں۔", "मुल्तान की तरह यहाँ की गर्मियाँ भी बहुत सख़्त होती हैं, मगर सर्दियों की सुबहें धुंध में लिपटी रहती हैं।", "foggy winter morning over fields with a lone tree", 0, {}),
 ]),
 ("خدا حافظ جلال پور پیر والا", "emotional", [
  ("ایک شہر جو ایک صوفی کے نام سے پہچانا جاتا ہے، اور جو ہر بار دریاؤں کے امتحان کے بعد پھر سے کھڑا ہوتا ہے۔", "एक शहर जो एक सूफ़ी के नाम से पहचाना जाता है, और जो हर बार दरियाओं के इम्तिहान के बाद फिर से खड़ा होता है।", "shrine dome at sunset with fields around", 0, {}),
  ("یہ تھا جلال پور پیر والا۔", "यह था जलालपुर पीरवाला।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jalalpur Pirwala (2023: 89,679; ~90 km from Multan)", "https://en.wikipedia.org/wiki/Jalalpur_Pirwala"),
 ("CityPopulation.de, Jalalpur Pirwala Tehsil (2023: 608,488)", "https://www.citypopulation.de/en/pakistan/punjab/admin/multan/72104__jalalpur_pirwala"),
 ("Graana, Jalalpur Pirwala: a historical city in Punjab", "https://graana.com/blog/jalalpur-pirwala-a-historical-city-in-punjab"),
 ("Dawn, Shrine in dilapidated condition (2013)", "https://www.dawn.com/news/666475"),
 ("Express Tribune, Town evacuated as south Punjab reels under floods (2025)", "https://tribune.com.pk/story/2565763/town-evacuated-as-south-punjab-reels-under-floods"),
 ("Dawn, Swollen rivers continue to threaten Multan", "https://www.dawn.com/news/1940648"),
 ("Dawn, Chenab floodwaters enter Jalalpur Pirwala", "https://www.dawn.com/news/1943383"),
 ("UrduPoint, Rescue operation as floodwaters surround Jalalpur Pirwala", "https://www.urdupoint.com/en/pakistan/rescue-operation-underway-as-floodwaters-surr-2042219.html"),
]

build({"title": "Jalalpur Pirwala ki Sair: Do Daryaon ke Beech | جلال پور پیر والا کی سیر: دو دریاؤں کے بیچ",
       "title_ur": "جلال پور پیر والا کی سیر: دو دریاؤں کے بیچ", "thumb_ur": "جلال پور پیر والا", "place": "Jalalpur Pirwala, Pakistan"},
      ['29.51,71.22', 'جلال پور پیر والا', 'PAK', 'ملتان@30.20,71.47', 'اوچ@29.24,71.05', 'لودھراں@29.53,71.63'],
      chapters, sources, 'jalalpurpirwala.json')
