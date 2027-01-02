from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("جام کا مینار", "mystery", [
  ("ایک تنگ گھاٹی، دریا کا شور، اور اس کے بیچ اینٹوں کا ایک تنہا اونچا مینار۔", "एक तंग घाटी, दरिया का शोर, और उसके बीच ईंटों का एक तन्हा ऊँचा मीनार।", "tall lonely brick minaret in a narrow river gorge, morning", 0, S),
  ("آج ہم چلیں گے چغچران کی سیر پر۔", "आज हम चलेंगे चग़चरान की सैर पर।", "aerial view of a highland town on a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چغچران افغانستان کے بیچ میں صوبہ غور کا صدر مقام ہے، دریائے ہری رود کے کنارے۔", "चग़चरान अफ़ग़ानिस्तान के बीच में सूबा ग़ोर का सदर मक़ाम है, दरिया-ए-हरी रूद के किनारे।", "MAP", 0, {}),
  ("یہ اونچے پہاڑوں میں ہے، اور سردیوں میں یہاں بہت برف پڑتی ہے۔", "यह ऊँचे पहाड़ों में है, और सर्दियों में यहाँ बहुत बर्फ़ पड़ती है।", "snowy highland valley with a frozen river", 0, {"hit": True}),
 ]),
 ("غوری مینار", "epic", [
  ("اسی صوبے میں جام کا مینار ہے، جو بارہویں صدی میں غوری سلطانوں نے بنوایا۔", "इसी सूबे में जाम का मीनार है, जो बारहवीं सदी में ग़ोरी सुल्तानों ने बनवाया।", "intricate brick patterns on a minaret, close-up", 0, {"label": "Minaret of Jam", "stamp": "12th century", "hit": True}),
  ("یہ تقریباً پینسٹھ میٹر اونچا ہے، اور دو ہزار دو میں یونیسکو کا عالمی ورثہ بنا۔", "यह तक़रीबन पैंसठ मीटर ऊँचा है, और दो हज़ार दो में यूनेस्को का आलमी विरसा बना।", "minaret rising above a river gorge, wide shot", 0, {"stamp": "UNESCO 2002"}),
  ("یہی دریائے ہری رود آگے بہہ کر ہرات کی وادی کو سیراب کرتا ہے۔", "यही दरिया-ए-हरी रूद आगे बह कर हेरात की वादी को सैराब करता है।", "MAP", 0, {}),
 ]),
 ("خدا حافظ چغچران", "emotional", [
  ("اونچے پہاڑ، اور گھاٹی میں تنہا مینار۔", "ऊँचे पहाड़, और घाटी में तन्हा मीनार।", "mountains at sunset", 0, {}),
  ("یہ تھا چغچران۔", "यह था चग़चरान।", "highland town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Chaghcharan (Ghor capital; Hari River)", "https://en.wikipedia.org/wiki/Chaghcharan"),
 ("UNESCO, Minaret and Archaeological Remains of Jam (2002)", "https://whc.unesco.org/en/list/211"),
 ("Wikipedia, Minaret of Jam (12th century; about 65 m)", "https://en.wikipedia.org/wiki/Minaret_of_Jam"),
]

build({"title": "Chaghcharan ki Sair: Jam ka Meenar | چغچران کی سیر: جام کا مینار",
       "title_ur": "چغچران کی سیر: جام کا مینار", "thumb_ur": "چغچران", "place": "Chaghcharan, Afghanistan"},
      ['34.52,65.25', 'چغچران', 'AFG', 'جام@34.40,64.52', 'ہرات@34.35,62.20', 'بامیان@34.82,67.82'],
      chapters, sources, 'chaghcharan.json')
