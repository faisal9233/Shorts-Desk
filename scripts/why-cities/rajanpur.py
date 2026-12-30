from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دریا اور پہاڑ کے بیچ", "mystery", [
  ("مشرق میں دریائے سندھ۔ مغرب میں بھورے پہاڑ۔ اور بیچ میں ایک لمبی زرخیز پٹی۔", "मशरिक़ में दरियाए सिंध। मग़रिब में भूरे पहाड़। और बीच में एक लंबी ज़रख़ेज़ पट्टी।", "wide river on one side and brown mountains on the other, aerial, morning", 0, S),
  ("پنجاب کا سب سے جنوبی ضلع۔", "पंजाब का सबसे जुनूबी ज़िला।", "MAP", 0, {"hit": True}),
  ("آج ہم چلیں گے راجن پور کی سیر پر۔", "आज हम चलेंगे राजनपुर की सैर पर।", "aerial view of a town among fields near mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("راجن پور پنجاب کے ضلع راجن پور کا صدر مقام ہے۔ یہ پورا ضلع دریائے سندھ کے مغرب میں ہے۔", "राजनपुर पंजाब के ज़िले राजनपुर का सदर मक़ाम है। यह पूरा ज़िला दरियाए सिंध के मग़रिब में है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ ساڑھے سینتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख साढ़े सैंतीस हज़ार थी।", "busy city bazaar, people seen from far", 1, {"stamp": "137,553", "hit": True}),
  ("اور پورے ضلع کی آبادی تقریباً تئیس لاکھ سے زیادہ۔", "और पूरे ज़िले की आबादी तक़रीबन तेईस लाख से ज़्यादा।", "villages along a river, aerial", 0, {"stamp": "~2.3 million"}),
 ]),
 ("شیخ راجن", "epic", [
  ("ضلع کی سرکاری ویب سائٹ کے مطابق اس شہر کو شیخ راجن شاہ نے سترہ سو بتیس تینتیس میں بسایا۔ ایک اور ذریعہ سترہ سو ستر بتاتا ہے۔", "ज़िले की सरकारी वेबसाइट के मुताबिक़ इस शहर को शेख़ राजन शाह ने सत्रह सौ बत्तीस तैंतीस में बसाया। एक और ज़रिया सत्रह सौ सत्तर बताता है।", "old town founded on a plain, painting style", 0, {"stamp": "1732–33 · 1770?", "hit": True}),
  ("یکم جولائی انیس سو بیاسی کو یہ ڈیرہ غازی خان ضلع سے الگ ہو کر نیا ضلع بنا۔", "यकुम जुलाई उन्नीस सौ बयासी को यह डेरा ग़ाज़ी ख़ान ज़िले से अलग हो कर नया ज़िला बना।", "MAP", 0, {"stamp": "1 July 1982"}),
  ("یاد رہے، ڈیرہ غازی خان اور جام پور کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, डेरा ग़ाज़ी ख़ान और जाम पुर की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("ہڑند کا قلعہ", "upbeat", [
  ("پہاڑوں کے دامن میں ہڑند کا پرانا قلعہ ہے۔", "पहाड़ों के दामन में हड़ंद का पुराना क़िला है।", "old ruined fort at the foot of dry mountains", 0, {"label": "Harand Fort", "hit": True}),
  ("اس کی تاریخ پر مختلف رائے ہیں۔ ایک ذریعہ کہتا ہے کہ سکھوں نے اسے دوبارہ بنایا، اور ایک ماہرین کی ٹیم اسے ڈھائی ہزار سال پرانی ایرانی سلطنت کی ایک آخری چوکی سمجھتی ہے۔", "इसकी तारीख़ पर मुख़्तलिफ़ राय हैं। एक ज़रिया कहता है कि सिखों ने इसे दोबारा बनाया, और एक माहिरीन की टीम इसे ढाई हज़ार साल पुरानी ईरानी सल्तनत की एक आख़िरी चौकी समझती है।", "crumbling fort walls, close up", 0, {}),
  ("دو ہزار تئیس چوبیس کے ایک سروے نے اسے فوری مرمت کے قابل قرار دیا۔", "दो हज़ार तेईस चौबीस के एक सर्वे ने इसे फ़ौरी मरम्मत के क़ाबिल क़रार दिया।", "fort wall with cracks and scaffolding", 0, {}),
 ]),
 ("خدا حافظ راجن پور", "emotional", [
  ("دریا اور پہاڑ کے بیچ، پنجاب کا آخری کنارہ۔", "दरिया और पहाड़ के बीच, पंजाब का आख़िरी किनारा।", "mountains at sunset over fields", 0, {}),
  ("یہ تھا راجن پور۔", "यह था राजनपुर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road to mountains at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Rajanpur District Government, Our History (founding 1732–33)", "https://rajanpur.punjab.gov.pk/our_history"),
 ("Wikipedia, Rajanpur District (1 July 1982; west of Indus; 2023)", "https://en.wikipedia.org/wiki/Rajanpur_District"),
 ("Wikipedia, Rajanpur (2023: 137,553)", "https://en.wikipedia.org/wiki/Rajanpur"),
 ("Dawn, Harand fort report", "https://www.dawn.com/news/1878939"),
 ("Urban Unit, Archaeology & Heritage Regional Development Report DG Khan", "https://urbanunit.gov.pk/Download/publications/Files/22/2024/Archaeology%20%26%20Heritage%20Regional%20Development%20Report%20DG%20Khan%20Revised.pdf"),
]

build({"title": "Rajanpur ki Sair: Darya aur Pahar ke Beech | راجن پور کی سیر: دریا اور پہاڑ کے بیچ",
       "title_ur": "راجن پور کی سیر: دریا اور پہاڑ کے بیچ", "thumb_ur": "راجن پور", "place": "Rajanpur, Pakistan"},
      ['29.10,70.33', 'راجن پور', 'PAK', 'جام پور@29.64,70.60', 'ڈیرہ غازی خان@30.05,70.63', 'ہڑند@29.46,70.12'],
      chapters, sources, 'rajanpur.json')
