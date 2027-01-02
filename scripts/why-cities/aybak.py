from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("چٹان میں کھدی خانقاہ", "mystery", [
  ("ایک پہاڑی کی چوٹی کاٹ کر بنایا گیا گول ستوپا، اور اس کے گرد غار۔", "एक पहाड़ी की चोटी काट कर बनाया गया गोल स्तूप, और उसके गिर्द ग़ार।", "round stupa carved down into solid rock on a hilltop, morning", 0, S),
  ("آج ہم چلیں گے ایبک کی سیر پر۔", "आज हम चलेंगे ऐबक की सैर पर।", "aerial view of a small town among dry hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("ایبک افغانستان کے شمال میں صوبہ سمنگان کا صدر مقام ہے، کابل اور مزار شریف کی سڑک پر۔", "ऐबक अफ़ग़ानिस्तान के उत्तर में सूबा समनगान का सदर मक़ाम है, काबुल और मज़ार-ए-शरीफ़ की सड़क पर।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("تختِ رستم", "epic", [
  ("شہر کے پاس تختِ رستم ہے، ایک بدھ خانقاہ جو پوری کی پوری چٹان کاٹ کر بنائی گئی۔", "शहर के पास तख़्त-ए-रुस्तम है, एक बुद्ध ख़ानक़ाह जो पूरी की पूरी चट्टान काट कर बनाई गई।", "rock cut monastery caves with domed ceilings", 0, {"label": "Takht-e Rostam", "hit": True}),
  ("یہ تقریباً چوتھی یا پانچویں صدی کی بتائی جاتی ہے۔", "यह तक़रीबन चौथी या पाँचवीं सदी की बताई जाती है।", "carved rock passage with light from above", 0, {"stamp": "4th–5th century"}),
  ("اس کا نام شاہنامہ کے ہیرو رستم کے نام پر رکھا گیا، اور شاہنامہ میں سمنگان کا ذکر بھی آتا ہے۔", "इसका नाम शाहनामा के हीरो रुस्तम के नाम पर रखा गया, और शाहनामा में समनगान का ज़िक्र भी आता है।", "old persian manuscript with a painted warrior, close-up", 0, {}),
 ]),
 ("خدا حافظ ایبک", "emotional", [
  ("چٹان میں کھدا ستوپا، اور ایک پرانی کہانی۔", "चट्टान में खुदा स्तूप, और एक पुरानी कहानी।", "hills at sunset", 0, {}),
  ("یہ تھا ایبک۔", "यह था ऐबक।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Aybak (Samangan capital)", "https://en.wikipedia.org/wiki/Aybak"),
 ("Wikipedia, Takht-e Rostam (rock-cut stupa monastery, 4th–5th century)", "https://en.wikipedia.org/wiki/Takht-e_Rostam"),
 ("Wikipedia, Samangan Province (Shahnameh)", "https://en.wikipedia.org/wiki/Samangan_Province"),
]

build({"title": "Aybak ki Sair: Chattan mein Khudi Khanqah | ایبک کی سیر: چٹان میں کھدی خانقاہ",
       "title_ur": "ایبک کی سیر: چٹان میں کھدی خانقاہ", "thumb_ur": "ایبک", "place": "Aybak, Afghanistan"},
      ['36.26,68.02', 'ایبک', 'AFG', 'مزار شریف@36.70,67.11', 'پل خمری@35.95,68.70', 'کابل@34.53,69.17'],
      chapters, sources, 'aybak.json')
