from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سفید سونا", "mystery", [
  ("کپاس کو پنجاب میں سفید سونا کہا جاتا ہے۔", "कपास को पंजाब में सफ़ेद सोना कहा जाता है।", "white cotton bolls glowing in morning sun, close up", 0, S),
  ("اور ایک شہر ایسا ہے جس کی پوری کہانی اسی سفید سونے کے گرد گھومتی ہے۔", "और एक शहर ऐसा है जिसकी पूरी कहानी इसी सफ़ेद सोने के गिर्द घूमती है।", "endless cotton fields with pickers seen from far, golden hour", 1, {"hit": True}),
  ("یہاں کبھی ملک کی بڑی ٹیکسٹائل ملوں میں سے ایک چلتی تھی، اور آج بھی پچاس سے زیادہ جننگ فیکٹریاں ہیں۔", "यहाँ कभी मुल्क की बड़ी टेक्सटाइल मिलों में से एक चलती थी, और आज भी पचास से ज़्यादा जिनिंग फ़ैक्ट्रियाँ हैं।", "cotton ginning factory with heaps of white cotton, workers seen from far", 1, {}),
  ("آج ہم چلیں گے بورے والا کی سیر پر۔", "आज हम चलेंगे बूरेवाला की सैर पर।", "aerial view of a farm town with factories among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("بورے والا پنجاب کے ضلع وہاڑی کی ایک تحصیل اور شہر ہے۔", "बूरेवाला पंजाब के ज़िले वहाड़ी की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ دہلی ملتان روڈ پر ہے، اور دریائے ستلج اس کے قریب سے گزرتا ہے۔", "यह देहली मुल्तान रोड पर है, और दरियाए सतलज इसके क़रीब से गुज़रता है।", "MAP", 0, {"label": "دریائے ستلج"}),
  ("دو ہزار سترہ کی مردم شماری کے عارضی اعداد کے مطابق شہر کی آبادی تقریباً دو لاکھ اکتیس ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी के आरज़ी आदाद के मुताबिक़ शहर की आबादी तक़रीबन दो लाख इकतीस हज़ार थी।", "busy town bazaar with rickshaws and shops, people seen from far", 1, {"stamp": "~231,797"}),
  ("اور پوری تحصیل کی آبادی دس لاکھ سے زیادہ تھی۔", "और पूरी तहसील की आबादी दस लाख से ज़्यादा थी।", "villages among cotton and wheat fields, aerial", 0, {"stamp": "1,015,385", "hit": True}),
  ("یہاں کے تقریباً چورانوے فیصد لوگ پنجابی بولتے ہیں۔", "यहाँ के तक़रीबन चौरानवे फ़ीसद लोग पंजाबी बोलते हैं।", "men seen from far chatting at a roadside tea stall", 1, {"stamp": "94% پنجابی"}),
 ]),
 ("نہر اور کھیت", "epic", [
  ("بورے والا کی کہانی بیسویں صدی کے شروع میں اس علاقے میں نہری کاشتکاری کے پھیلاؤ سے جڑی ہے۔", "बूरेवाला की कहानी बीसवीं सदी के शुरू में इस इलाक़े में नहरी काश्तकारी के फैलाव से जुड़ी है।", "canal flowing through newly cultivated fields, sepia painting style", 0, {}),
  ("تحصیل کے شمال میں آج بھی ایک پرانی نہر کے نشان ملتے ہیں، جسے سُکھ بیاس کہا جاتا ہے۔", "तहसील के उत्तर में आज भी एक पुरानी नहर के निशान मिलते हैं, जिसे सुख ब्यास कहा जाता है।", "dry old canal bed overgrown with grass, afternoon", 0, {"label": "سُکھ بیاس", "hit": True}),
  ("نہروں کے آنے کے بعد یہاں کی بنجر زمین کپاس اور گندم کے کھیتوں میں بدل گئی۔", "नहरों के आने के बाद यहाँ की बंजर ज़मीन कपास और गेहूँ के खेतों में बदल गई।", "green cotton plants in long rows, morning", 0, {}),
  ("شہر سے تقریباً اٹھارہ کلومیٹر دور دیوان صاحب میں بابا حاجی شیر دیوان کا مزار ہے، جہاں بہت لوگ زیارت کو آتے ہیں۔", "शहर से तक़रीबन अठारह किलोमीटर दूर दीवान साहब में बाबा हाजी शेर दीवान का मज़ार है, जहाँ बहुत लोग ज़ियारत को आते हैं।", "rural sufi shrine with a green dome and visitors seen from far", 1, {"stamp": "~18 km"}),
 ]),
 ("کپاس کا کاروبار", "upbeat", [
  ("بورے والا کی سب سے بڑی پہچان کپاس ہے۔", "बूरेवाला की सबसे बड़ी पहचान कपास है।", "cotton bales stacked in a warehouse, warm light", 0, {"label": "کپاس", "hit": True}),
  ("یہاں کبھی بورے والا ٹیکسٹائل ملز چلتی تھی، جو ملک کی بڑی ملوں میں سے ایک تھی۔ آج یہ لارنس پور لمیٹڈ کہلاتی ہے۔", "यहाँ कभी बूरेवाला टेक्सटाइल मिल्स चलती थी, जो मुल्क की बड़ी मिलों में से एक थी। आज यह लॉरेंसपुर लिमिटेड कहलाती है।", "large textile mill with spinning machines, close up", 0, {}),
  ("ایک ذریعے کے مطابق اس کی کتائی کی صلاحیت دو لاکھ سولہ ہزار تکلوں کی تھی۔", "एक ज़रिये के मुताबिक़ इसकी कताई की सलाहियत दो लाख सोलह हज़ार तकलों की थी।", "rows of spinning spindles in a mill, close up", 0, {"stamp": "216,000 spindles"}),
  ("شہر میں پچاس سے زیادہ کاٹن جننگ فیکٹریاں ہیں، جہاں کپاس سے بیج الگ کیے جاتے ہیں۔", "शहर में पचास से ज़्यादा कॉटन जिनिंग फ़ैक्ट्रियाँ हैं, जहाँ कपास से बीज अलग किए जाते हैं।", "ginning machine separating seeds from cotton, close up", 0, {"stamp": "50+"}),
  ("اور بنولے سے کھل بنتی ہے۔ رحیم یار خان کے بعد بورے والا ملک میں کھل بنانے والا دوسرا بڑا شہر ہے۔", "और बिनौले से खल बनती है। रहीम यार ख़ान के बाद बूरेवाला मुल्क में खल बनाने वाला दूसरा बड़ा शहर है।", "sacks of cotton seed cake in a market, close up", 0, {"label": "کھل"}),
 ]),
 ("خدا حافظ بورے والا", "emotional", [
  ("ایک شہر جو نہروں سے پیدا ہوا، اور کپاس کے سفید سونے سے پلا۔", "एक शहर जो नहरों से पैदा हुआ, और कपास के सफ़ेद सोने से पला।", "cotton field at sunset", 0, {}),
  ("یہ تھا بورے والا۔", "यह था बूरेवाला।", "town at dusk with factory lights, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road through cotton fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Burewala (Delhi–Multan Road; Sukh Bias; mills; seed cake)", "https://en.wikipedia.org/wiki/Burewala"),
 ("Wikipedia, Burewala Tehsil (2017: 1,015,385)", "https://en.wikipedia.org/wiki/Burewala_Tehsil"),
 ("MC Burewala, Annual Report 2022–23 (2017 provisional 231,797; 50+ ginning units)", "https://mcburewala.lgpunjab.org.pk/wp-content/uploads/2023/09/Annual_Report_MC-Burewala_2022-23-1.pdf"),
 ("Graana, Exploring Burewala", "https://graana.com/blog/exploring-burewala-a-vibrant-town-in-punjab-pakistan"),
]

build({"title": "Burewala ki Sair: Safed Sona | بورے والا کی سیر: سفید سونا",
       "title_ur": "بورے والا کی سیر: سفید سونا", "thumb_ur": "بورے والا: کپاس کا شہر", "place": "Burewala, Pakistan"},
      ['30.16,72.68', 'بورے والا', 'PAK', 'وہاڑی@30.04,72.35', 'عارف والا@30.29,73.07', 'ملتان@30.20,71.47'],
      chapters, sources, 'burewala.json')
