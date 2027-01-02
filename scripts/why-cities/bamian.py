from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("خالی طاق", "mystery", [
  ("سرخی مائل چٹان میں دو بہت بڑے خالی طاق۔", "सुर्ख़ी माइल चट्टान में दो बहुत बड़े ख़ाली ताक़।", "two enormous empty niches carved in a tall sandstone cliff", 0, S),
  ("کبھی ان میں دنیا کے سب سے بڑے کھڑے بدھ مجسمے تھے۔", "कभी इनमें दुनिया के सबसे बड़े खड़े बुद्ध मुजस्समे थे।", "cliff face with caves, morning light", 0, {"hit": True}),
  ("آج ہم چلیں گے بامیان کی سیر پر۔", "आज हम चलेंगे बामियान की सैर पर।", "aerial view of a green valley below red cliffs and snowy peaks, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بامیان افغانستان کے بیچ، ہندوکش کے پہاڑوں میں، صوبہ بامیان کا صدر مقام ہے۔", "बामियान अफ़ग़ानिस्तान के बीच, हिंदूकुश के पहाड़ों में, सूबा बामियान का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ سمندر سے تقریباً ڈھائی ہزار میٹر اونچا ہے۔", "यह समंदर से तक़रीबन ढाई हज़ार मीटर ऊँचा है।", "high valley with snow on distant peaks", 0, {"stamp": "~2,500 m", "hit": True}),
 ]),
 ("بدھ کے مجسمے", "epic", [
  ("یہ مجسمے تقریباً چھٹی صدی میں چٹان کاٹ کر بنائے گئے تھے۔", "यह मुजस्समे तक़रीबन छठी सदी में चट्टान काट कर बनाए गए थे।", "carved cliff with surrounding monk caves", 0, {"stamp": "6th century", "hit": True}),
  ("دو ہزار ایک میں یہ مجسمے تباہ کر دیے گئے، اور آج صرف طاق باقی ہیں۔", "दो हज़ार एक में यह मुजस्समे तबाह कर दिए गए, और आज सिर्फ़ ताक़ बाक़ी हैं।", "empty giant niche, dust in the air", 0, {"stamp": "2001"}),
  ("دو ہزار تین میں بامیان کی وادی کو یونیسکو کا عالمی ورثہ قرار دیا گیا۔", "दो हज़ार तीन में बामियान की वादी को यूनेस्को का आलमी विरसा क़रार दिया गया।", "valley with cliffs, wide shot", 0, {"stamp": "UNESCO 2003"}),
 ]),
 ("بند امیر", "upbeat", [
  ("بامیان کے مغرب میں بند امیر کی گہری نیلی جھیلیں ہیں۔", "बामियान के मग़रिब में बंद-ए-अमीर की गहरी नीली झीलें हैं।", "chain of deep blue lakes separated by white natural dams", 0, {"label": "Band-e Amir", "hit": True}),
  ("دو ہزار نو میں یہ افغانستان کا پہلا نیشنل پارک بنا۔", "दो हज़ार नौ में यह अफ़ग़ानिस्तान का पहला नेशनल पार्क बना।", "turquoise lake under cliffs, visitors seen far behind", 1, {"stamp": "2009"}),
 ]),
 ("شہرِ غلغلہ", "suspense", [
  ("وادی میں ایک پہاڑی پر پرانے شہر غلغلہ کے کھنڈر ہیں۔", "वादी में एक पहाड़ी पर पुराने शहर ग़ुलग़ुला के खंडहर हैं।", "ruined mud brick city on a hilltop", 0, {"label": "Shahr-e Gholghola", "hit": True}),
  ("بارہ سو اکیس میں چنگیز خان کی فوج نے اسے تباہ کیا تھا۔", "बारह सौ इक्कीस में चंगेज़ ख़ान की फ़ौज ने इसे तबाह किया था।", "ruins at dusk, wind and dust", 0, {"stamp": "1221"}),
 ]),
 ("خدا حافظ بامیان", "emotional", [
  ("خالی طاق، نیلی جھیلیں، اور سرخ چٹانیں۔", "ख़ाली ताक़, नीली झीलें, और सुर्ख़ चट्टानें।", "red cliffs at sunset", 0, {}),
  ("یہ تھا بامیان۔", "यह था बामियान।", "valley at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Bamyan (province capital; elevation; Shahr-e Gholghola)", "https://en.wikipedia.org/wiki/Bamyan"),
 ("Wikipedia, Buddhas of Bamiyan (6th century; destroyed 2001)", "https://en.wikipedia.org/wiki/Buddhas_of_Bamiyan"),
 ("UNESCO, Cultural Landscape and Archaeological Remains of the Bamiyan Valley (2003)", "https://whc.unesco.org/en/list/208"),
 ("Wikipedia, Band-e Amir National Park (2009)", "https://en.wikipedia.org/wiki/Band-e_Amir_National_Park"),
]

build({"title": "Bamyan ki Sair: Khaali Taaq | بامیان کی سیر: خالی طاق",
       "title_ur": "بامیان کی سیر: خالی طاق", "thumb_ur": "بامیان", "place": "Bamian, Afghanistan"},
      ['34.82,67.82', 'بامیان', 'AFG', 'کابل@34.53,69.17', 'بند امیر@34.84,67.23', 'چغچران@34.52,65.25'],
      chapters, sources, 'bamian.json')
