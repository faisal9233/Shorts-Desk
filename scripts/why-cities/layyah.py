from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ریت اور دریا", "mystery", [
  ("ایک طرف دریائے سندھ کا چوڑا پانی، اور دوسری طرف دور تک پھیلے ریت کے ٹیلے۔", "एक तरफ़ दरियाए सिंध का चौड़ा पानी, और दूसरी तरफ़ दूर तक फैले रेत के टीले।", "wide river on one side and sand dunes on the other, aerial, morning", 0, S),
  ("ان دونوں کے بیچ ایک شہر ہے، جو تقریباً پونے پانچ سو سال پہلے بسا۔", "इन दोनों के बीच एक शहर है, जो तक़रीबन पौने पाँच सौ साल पहले बसा।", "old town among palm trees between river and desert, golden light", 0, {"hit": True}),
  ("آج ہم چلیں گے لیہ کی سیر پر۔", "आज हम चलेंगे लैया की सैर पर।", "aerial view of a town between a river and a desert, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("لیہ پنجاب میں ضلع لیہ کا صدر مقام ہے، دریائے سندھ کے مشرقی کنارے کے قریب۔", "लैया पंजाब में ज़िला लैया का सदर मक़ाम है, दरियाए सिंध के मशरिक़ी किनारे के क़रीब।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ اکاون ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख इक्यावन हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "151,274", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً اکیس لاکھ دو ہزار۔", "और पूरे ज़िले की आबादी तक़रीबन इक्कीस लाख दो हज़ार।", "villages in sandy land with green patches, aerial", 0, {"stamp": "2,102,386"}),
  ("ضلع کا مغربی حصہ دریا کا سیلابی میدان ہے، اور مشرقی حصہ بارانی ریگستان، یعنی تھل۔", "ज़िले का मग़रिबी हिस्सा दरिया का सैलाबी मैदान है, और मशरिक़ी हिस्सा बारानी रेगिस्तान, यानी थल।", "MAP", 0, {"label": "تھل"}),
 ]),
 ("کمال خان کا شہر", "epic", [
  ("ایک ذریعے کے مطابق لیہ تقریباً پندرہ سو پچاس میں کمال خان میرانی نے بسایا، جو ایک بلوچ سردار تھا۔", "एक ज़रिये के मुताबिक़ लैया तक़रीबन पंद्रह सौ पचास में कमाल ख़ान मीरानी ने बसाया, जो एक बलूच सरदार था।", "baloch chieftain seen from far on horseback near a river, painting style", 0, {"stamp": "~1550", "hit": True}),
  ("وہ اسی خاندان سے تھا جس نے ڈیرہ غازی خان کی بنیاد رکھی۔", "वह उसी ख़ानदान से था जिसने डेरा ग़ाज़ी ख़ान की बुनियाद रखी।", "MAP", 0, {}),
  ("تقریباً سولہ سو دس میں جسکانی بلوچوں نے میرانیوں سے یہ علاقہ لے لیا، اور سترہ سو ستاسی تک یہاں حکومت کی۔", "तक़रीबन सोलह सौ दस में जसकानी बलूचों ने मीरानियों से यह इलाक़ा ले लिया, और सत्रह सौ सत्तासी तक यहाँ हुकूमत की।", "old fort walls in sandy land, painting style", 0, {"stamp": "1610–1787"}),
 ]),
 ("تھل کا ریگستان", "upbeat", [
  ("لیہ تھل کے ریگستان کا حصہ ہے، جو تقریباً دس ہزار مربع کلومیٹر پر پھیلا ہے۔", "लैया थल के रेगिस्तान का हिस्सा है, जो तक़रीबन दस हज़ार मुरब्बा किलोमीटर पर फैला है।", "rolling sand dunes with sparse bushes, golden hour", 0, {"stamp": "~10,000 km²", "hit": True}),
  ("یہ ریگستان سندھ ساگر دوآب میں ہے، یعنی دریائے سندھ اور دریائے جہلم و چناب کے بیچ کی زمین۔", "यह रेगिस्तान सिंध सागर दोआब में है, यानी दरियाए सिंध और दरियाए जेहलम व चनाब के बीच की ज़मीन।", "MAP", 0, {"label": "سندھ ساگر دوآب"}),
  ("تھل کینال کے آنے کے بعد ریت کے بیچ بھی کھیت لہلہانے لگے۔", "थल कैनाल के आने के बाद रेत के बीच भी खेत लहलहाने लगे।", "canal cutting through sandy land with green fields beside it", 0, {"label": "تھل کینال"}),
  ("یہاں کے لوگ سخت گرمی اور ریت کے باوجود محنت سے کھیتی باڑی کرتے ہیں۔", "यहाँ के लोग सख़्त गर्मी और रेत के बावजूद मेहनत से खेती बाड़ी करते हैं।", "farmer seen from far plowing sandy land with a tractor", 1, {}),
 ]),
 ("خدا حافظ لیہ", "emotional", [
  ("ایک شہر جو دریا اور ریگستان کے بیچ بسا ہے، اور جس نے ریت کو بھی ہرا کر دکھایا۔", "एक शहर जो दरिया और रेगिस्तान के बीच बसा है, और जिसने रेत को भी हरा कर दिखाया।", "sand dunes at sunset with a green field", 0, {}),
  ("یہ تھا لیہ۔", "यह था लैया।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Punjab Police Layyah, History (Kamal Khan ~1550; Jaskani 1610–1787)", "https://dpolayyah.punjabpolice.gov.pk/history"),
 ("Wikipedia, Layyah District (2023: 2,102,386; Sindh Sagar Doab)", "https://en.wikipedia.org/wiki/Layyah_District"),
 ("Wikipedia, Layyah Tehsil (2023 city: 151,274)", "https://en.wikipedia.org/wiki/Layyah_Tehsil"),
 ("Wikipedia, Thal Desert (~10,000 km²)", "https://en.wikipedia.org/wiki/Thal_Desert"),
 ("UVAS Layyah campus, A brief history of Layyah", "https://uvas.edu.pk/other_campuses/Layyah/history.htm"),
]

build({"title": "Layyah ki Sair: Thal ka Shehar | لیہ کی سیر: تھل کا شہر",
       "title_ur": "لیہ کی سیر: تھل کا شہر", "thumb_ur": "لیہ: تھل", "place": "Layyah, Pakistan"},
      ['30.96,70.94', 'لیہ', 'PAK', 'ڈیرہ غازی خان@30.05,70.63', 'بھکر@31.63,71.06', 'مظفرگڑھ@30.07,71.19'],
      chapters, sources, 'layyah.json')
