from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("نمک کا پہاڑ", "mystery", [
  ("ایک پہاڑ کے اندر سرنگ۔ دیواریں گلابی، سرخ اور سفید۔ اور ہر دیوار نمک کی بنی ہوئی۔", "एक पहाड़ के अंदर सुरंग। दीवारें गुलाबी, सुर्ख़ और सफ़ेद। और हर दीवार नमक की बनी हुई।", "tunnel inside a pink salt mine with glowing walls", 0, S),
  ("یہ دنیا کی پرانی اور بڑی نمک کی کانوں میں سے ایک ہے۔", "यह दुनिया की पुरानी और बड़ी नमक की खानों में से एक है।", "huge chamber inside a salt mine with pillars", 0, {"hit": True}),
  ("آج ہم چلیں گے کھیوڑہ کی سیر پر۔", "आज हम चलेंगे खेवड़ा की सैर पर।", "aerial view of a town at the foot of brown salt range hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کھیوڑہ پنجاب کے ضلع جہلم میں، نمک کے پہاڑوں کے دامن میں ایک قصبہ ہے۔", "खेवड़ा पंजाब के ज़िले जेहलम में, नमक के पहाड़ों के दामन में एक क़स्बा है।", "MAP", 0, {}),
  ("ایک ذریعے کے مطابق اس قصبے کی آبادی تقریباً اسی ہزار ہے۔", "एक ज़रिये के मुताबिक़ इस क़स्बे की आबादी तक़रीबन अस्सी हज़ार है।", "small town street, people seen from far", 1, {"stamp": "~80,000", "hit": True}),
  ("یاد رہے، اسی نمک کے پہاڑی سلسلے کے چکوال کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी नमक के पहाड़ी सिलसिले के चकवाल की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("گھوڑوں کی کہانی", "epic", [
  ("ایک مشہور کہانی ہے کہ تقریباً تئیس سو سال پہلے سکندر کی فوج یہاں رکی، اور اس کے گھوڑے پتھر چاٹنے لگے۔", "एक मशहूर कहानी है कि तक़रीबन तेईस सौ साल पहले सिकंदर की फ़ौज यहाँ रुकी, और उसके घोड़े पत्थर चाटने लगे।", "horses licking pink rocks, painting style", 0, {"stamp": "~2,300 سال", "hit": True}),
  ("تب پتہ چلا کہ یہ پتھر نہیں، نمک ہے۔", "तब पता चला कि यह पत्थर नहीं, नमक है।", "pink salt rock close up", 0, {}),
  ("لیکن یہ ایک روایت ہے۔ لکھی ہوئی تاریخ میں یہاں نمک نکالنے کا ذکر تیرہویں صدی سے ملتا ہے۔", "लेकिन यह एक रिवायत है। लिखी हुई तारीख़ में यहाँ नमक निकालने का ज़िक्र तेरहवीं सदी से मिलता है।", "old miners with picks, painting style", 0, {"stamp": "1200s"}),
 ]),
 ("وارتھ کی سرنگ", "epic", [
  ("اٹھارہ سو بہتر میں ایک مائننگ انجینئر، ایچ وارتھ، نے یہاں زمین کی سطح پر بڑی سرنگ بنائی۔", "अठारह सौ बहत्तर में एक माइनिंग इंजीनियर, एच वार्थ, ने यहाँ ज़मीन की सतह पर बड़ी सुरंग बनाई।", "old mine entrance with rail tracks, sepia", 0, {"stamp": "1872", "hit": True}),
  ("اس کا اصول تھا: آدھا نمک نکالو، اور آدھا ستونوں کی شکل میں چھوڑ دو، تاکہ پہاڑ کھڑا رہے۔", "उसका उसूल था: आधा नमक निकालो, और आधा सुतूनों की शक्ल में छोड़ दो, ताकि पहाड़ खड़ा रहे।", "salt pillars holding up a mine ceiling", 0, {"label": "50% · 50%"}),
  ("یہ طریقہ آج تک استعمال ہوتا ہے۔", "यह तरीक़ा आज तक इस्तेमाल होता है।", "small mine train carrying visitors seen from far", 1, {}),
 ]),
 ("سیاحوں کی جگہ", "upbeat", [
  ("آج کھیوڑہ کی کان پاکستان کی بڑی سیاحتی جگہوں میں سے ہے۔ ایک ذریعے کے مطابق ہر سال تقریباً ڈھائی لاکھ لوگ یہاں آتے ہیں۔", "आज खेवड़ा की खान पाकिस्तान की बड़ी सियाहती जगहों में से है। एक ज़रिये के मुताबिक़ हर साल तक़रीबन ढाई लाख लोग यहाँ आते हैं।", "visitors seen from far walking in a lit salt tunnel", 1, {"stamp": "~250,000", "hit": True}),
  ("اندر نمک کی اینٹوں سے بنی ایک چھوٹی مسجد، اور روشنیوں سے چمکتے کمرے ہیں۔", "अंदर नमक की ईंटों से बनी एक छोटी मस्जिद, और रौशनियों से चमकते कमरे हैं।", "small mosque made of glowing salt bricks inside a mine", 0, {}),
 ]),
 ("خدا حافظ کھیوڑہ", "emotional", [
  ("ایک پہاڑ جو اندر سے نمک کا بنا ہے، اور ایک قصبہ جو اسی کے ساتھ جیتا ہے۔", "एक पहाड़ जो अंदर से नमक का बना है, और एक क़स्बा जो उसी के साथ जीता है।", "salt range hills at sunset", 0, {}),
  ("یہ تھا کھیوڑہ۔", "यह था खेवड़ा।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "hill road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Khewra Salt Mine (legend; 1872 Warth; 50% pillars; 250,000 visitors)", "https://en.wikipedia.org/wiki/Khewra_Salt_Mine"),
 ("Atlas Obscura, Khewra Salt Mines (mining recorded from the 1200s)", "https://atlasobscura.com/places/khewra-salt-mines"),
 ("Jhelum District Government, Khewra Salt Mines", "https://jhelum.punjab.gov.pk/node/54"),
 ("Dawn, Khewra: above the salt", "https://www.dawn.com/news/590455/khewra-above-the-salt"),
 ("Wikipedia, Khewra (town)", "https://en.wikipedia.org/wiki/Khewra"),
]

build({"title": "Khewra ki Sair: Namak ka Pahar | کھیوڑہ کی سیر: نمک کا پہاڑ",
       "title_ur": "کھیوڑہ کی سیر: نمک کا پہاڑ", "thumb_ur": "کھیوڑہ", "place": "Khewra, Pakistan"},
      ['32.65,73.01', 'کھیوڑہ', 'PAK', 'جہلم@32.94,73.73', 'چکوال@32.93,72.86', 'پنڈ دادن خان@32.59,73.05'],
      chapters, sources, 'khewra.json')
