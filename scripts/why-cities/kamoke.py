from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("غلہ منڈی", "mystery", [
  ("صبح سویرے جی ٹی روڈ پر ٹرالیوں کی لمبی قطار لگی ہے۔ ہر ٹرالی میں دھان کی بوریاں ہیں۔", "सुबह सवेरे जी टी रोड पर ट्रॉलियों की लंबी क़तार लगी है। हर ट्रॉली में धान की बोरियाँ हैं।", "line of tractor trolleys loaded with paddy sacks on a highway at dawn", 0, S),
  ("یہ سب ایک ہی جگہ جا رہی ہیں، ایک ایسی غلہ منڈی جسے برصغیر کی بڑی منڈیوں میں گنا جاتا ہے۔", "यह सब एक ही जगह जा रही हैं, एक ऐसी ग़ल्ला मंडी जिसे बर्रे सग़ीर की बड़ी मंडियों में गिना जाता है।", "huge grain market yard with heaps of paddy and traders seen from far", 1, {"hit": True}),
  ("آج ہم چلیں گے کاموکی کی سیر پر۔", "आज हम चलेंगे कामोकी की सैर पर।", "aerial view of a town on a highway surrounded by rice fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کاموکی پنجاب کے ضلع گوجرانوالہ کی ایک تحصیل اور شہر ہے۔", "कामोकी पंजाब के ज़िले गुजराँवाला की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ جی ٹی روڈ پر ہے، گوجرانوالہ سے تقریباً اکیس کلومیٹر اور لاہور سے تقریباً چوالیس کلومیٹر۔", "यह जी टी रोड पर है, गुजराँवाला से तक़रीबन इक्कीस किलोमीटर और लाहौर से तक़रीबन चवालीस किलोमीटर।", "MAP", 0, {"stamp": "44 km → لاہور"}),
  ("لاہور راولپنڈی ریلوے لائن بھی یہیں سے گزرتی ہے۔", "लाहौर रावलपिंडी रेलवे लाइन भी यहीं से गुज़रती है।", "train passing a small town station beside a highway", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ بانوے ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख बानवे हज़ार थी।", "busy town bazaar with shops and traffic, people seen from far", 1, {"stamp": "292,023", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً دو لاکھ انچاس ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन दो लाख उनचास हज़ार थी।", "new houses at the edge of a town", 0, {"stamp": "248,814"}),
  ("اور پوری تحصیل کی آبادی تقریباً چھ لاکھ اکاسی ہزار ہے۔", "और पूरी तहसील की आबादी तक़रीबन छह लाख इक्यासी हज़ार है।", "villages among rice fields, aerial", 0, {"stamp": "681,339"}),
 ]),
 ("پرانی بستی", "epic", [
  ("کاموکی کی بنیاد مغل دور میں پڑی۔ ایک ذریعے کے مطابق یہ بادشاہ اکبر کے زمانے میں آباد ہوا۔", "कामोकी की बुनियाद मुग़ल दौर में पड़ी। एक ज़रिये के मुताबिक़ यह बादशाह अकबर के ज़माने में आबाद हुआ।", "mughal era village with mud walls, painting style", 0, {}),
  ("ایک روایت کے مطابق اسے ورک قبیلے کے ایک سردار نے بسایا، اور شہر کا نام اسی کے نام سے نکلا۔", "एक रिवायत के मुताबिक़ इसे विर्क क़बीले के एक सरदार ने बसाया, और शहर का नाम इसी के नाम से निकला।", "village elders seen from far under a big banyan tree, painting style", 1, {"label": "ورک"}),
  ("یہ علاقہ صدیوں سے کھیتی باڑی کا مرکز رہا ہے۔ جی ٹی روڈ نے اسے بڑے شہروں سے جوڑے رکھا۔", "यह इलाक़ा सदियों से खेती बाड़ी का मरकज़ रहा है। जी टी रोड ने इसे बड़े शहरों से जोड़े रखा।", "old grand trunk road lined with trees, sepia", 0, {}),
  ("انیس سو بانوے میں کاموکی کو تحصیل کا درجہ ملا۔", "उन्नीस सौ बानवे में कामोकी को तहसील का दर्जा मिला।", "MAP", 0, {"stamp": "1992", "hit": True}),
 ]),
 ("چاولوں کا شہر", "upbeat", [
  ("کاموکی کو چاولوں کا شہر بھی کہا جاتا ہے۔", "कामोकी को चावलों का शहर भी कहा जाता है।", "bowl of long basmati rice grains, close up warm light", 0, {"label": "چاول", "hit": True}),
  ("اس کی غلہ منڈی خاص طور پر چاول کی تجارت کے لیے مشہور ہے، اور بہت مصروف رہتی ہے۔", "इसकी ग़ल्ला मंडी ख़ास तौर पर चावल की तिजारत के लिए मशहूर है, और बहुत मसरूफ़ रहती है।", "traders seen from far inspecting paddy grains in their hands", 1, {}),
  ("شہر میں چاول چھڑنے والی بہت سی ملیں، یعنی رائس شیلرز، ہیں۔", "शहर में चावल छड़ने वाली बहुत सी मिलें, यानी राइस शेलर्स, हैं।", "rice sheller machines with polished rice pouring out, close up", 0, {"label": "Rice Shellers"}),
  ("گوجرانوالہ، حافظ آباد اور شیخوپورہ کا یہ پورا علاقہ باسمتی کی پٹی کہلاتا ہے۔", "गुजराँवाला, हाफ़िज़ाबाद और शेख़ूपुरा का यह पूरा इलाक़ा बासमती की पट्टी कहलाता है।", "MAP", 0, {"label": "باسمتی بیلٹ"}),
  ("یہاں کا چاول ملک کے دوسرے شہروں کے ساتھ دوسرے ملکوں تک بھی جاتا ہے۔", "यहाँ का चावल मुल्क के दूसरे शहरों के साथ दूसरे मुल्कों तक भी जाता है।", "rice sacks stacked in a warehouse ready for shipping", 0, {}),
 ]),
 ("خدا حافظ کاموکی", "emotional", [
  ("ایک شہر جو جی ٹی روڈ کے کنارے مغل دور سے آباد ہے، اور آج بھی دھان کی خوشبو سے پہچانا جاتا ہے۔", "एक शहर जो जी टी रोड के किनारे मुग़ल दौर से आबाद है, और आज भी धान की ख़ुशबू से पहचाना जाता है।", "paddy fields at sunset beside a highway", 0, {}),
  ("یہ تھا کاموکی۔", "यह था कामोकी।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "highway through rice fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kamoke (GT Road; grain market; Mughal era)", "https://en.wikipedia.org/wiki/Kamoke"),
 ("Wikipedia, Kamoke Tehsil (2023: 681,339; tehsil 1992)", "https://en.wikipedia.org/wiki/Kamoke_Tehsil"),
 ("CityPopulation.de, Kamoke (2017: 248,814; 2023: 292,023)", "https://citypopulation.de/en/pakistan/punjab/gujranwala/7080301__kāmoke"),
 ("MC Kamoke, History", "https://mckamoke.lgpunjab.org.pk/about-us/history/"),
 ("Graana, A complete guide to Kamoke", "https://graana.com/blog/a-complete-guide-to-kamoke"),
]

build({"title": "Kamoke ki Sair: Chawalon ki Mandi | کاموکی کی سیر: چاولوں کی منڈی",
       "title_ur": "کاموکی کی سیر: چاولوں کی منڈی", "thumb_ur": "کاموکی: غلہ منڈی", "place": "Kamoke, Pakistan"},
      ['31.97,74.22', 'کاموکی', 'PAK', 'گوجرانوالہ@32.16,74.19', 'لاہور@31.55,74.34', 'مریدکے@31.80,74.26'],
      chapters, sources, 'kamoke.json')
