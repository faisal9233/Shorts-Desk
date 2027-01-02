from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سونے کا ٹیلا", "mystery", [
  ("انیس سو اٹھہتر میں ایک ٹیلے کے نیچے سے سونے کے ہزاروں زیور نکلے۔", "उन्नीस सौ अठहत्तर में एक टीले के नीचे से सोने के हज़ारों ज़ेवर निकले।", "ancient gold jewelry with turquoise on dark cloth, close-up", 0, S),
  ("یہ خزانہ اس شہر کے قریب ملا۔", "यह ख़ज़ाना इस शहर के क़रीब मिला।", "low dusty mound in a flat plain, morning", 0, {"hit": True}),
  ("آج ہم چلیں گے شبرغان کی سیر پر۔", "आज हम चलेंगे शबरग़ान की सैर पर।", "aerial view of a flat town on a plain, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("شبرغان افغانستان کے شمال میں صوبہ جوزجان کا صدر مقام ہے۔", "शबरग़ान अफ़ग़ानिस्तान के उत्तर में सूबा जौज़जान का सदर मक़ाम है।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "town street, people seen from behind", 1, {}),
 ]),
 ("طلا تپہ", "epic", [
  ("اس جگہ کا نام طلا تپہ ہے، یعنی سونے کا ٹیلا۔", "इस जगह का नाम तिल्ला तपा है, यानी सोने का टीला।", "archaeological dig on a mound, tools and brushes", 0, {"label": "Tillya Tepe", "hit": True}),
  ("قبروں سے بیس ہزار کے قریب سونے کی چیزیں ملیں، جو تقریباً دو ہزار سال پرانی ہیں۔", "क़ब्रों से बीस हज़ार के क़रीब सोने की चीज़ें मिलीं, जो तक़रीबन दो हज़ार साल पुरानी हैं।", "golden crown made of thin gold leaves, close-up", 0, {"stamp": "~20,000"}),
  ("جنگ کے سالوں میں یہ خزانہ چھپا دیا گیا، اور دو ہزار تین میں دوبارہ سامنے آیا۔", "जंग के सालों में यह ख़ज़ाना छुपा दिया गया, और दो हज़ार तीन में दोबारा सामने आया।", "old bank vault door opening, dim light", 0, {"stamp": "2003"}),
 ]),
 ("گیس کا شہر", "upbeat", [
  ("شبرغان کے آس پاس قدرتی گیس کے ذخیرے ہیں، جن پر انیس سو ساٹھ کی دہائی میں کام شروع ہوا۔", "शबरग़ान के आस पास क़ुदरती गैस के ज़ख़ीरे हैं, जिन पर उन्नीस सौ साठ की दहाई में काम शुरू हुआ।", "gas pipelines across a flat plain", 0, {"stamp": "1960s", "hit": True}),
 ]),
 ("خدا حافظ شبرغان", "emotional", [
  ("ایک ٹیلا، اور اس کے نیچے چھپا سونا۔", "एक टीला, और उसके नीचे छुपा सोना।", "plain at sunset", 0, {}),
  ("یہ تھا شبرغان۔", "यह था शबरग़ान।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Sheberghan (Jowzjan capital; gas fields)", "https://en.wikipedia.org/wiki/Sheberghan"),
 ("Wikipedia, Tillya Tepe (1978 excavation; about 20,000 gold objects; recovered 2003)", "https://en.wikipedia.org/wiki/Tillya_Tepe"),
]

build({"title": "Sheberghan ki Sair: Sone ka Teela | شبرغان کی سیر: سونے کا ٹیلا",
       "title_ur": "شبرغان کی سیر: سونے کا ٹیلا", "thumb_ur": "شبرغان", "place": "Sheberghan, Afghanistan"},
      ['36.66,65.74', 'شبرغان', 'AFG', 'مزار شریف@36.70,67.11', 'میمنہ@35.93,64.77', 'اندخوئی@36.93,65.10'],
      chapters, sources, 'sheberghan.json')
