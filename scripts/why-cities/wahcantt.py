from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("واہ!", "mystery", [
  ("سولہ سو سات۔ ایک مغل بادشاہ سفر سے واپس آ رہا ہے۔ راستے میں وہ ایک جگہ رکتا ہے، جہاں ٹھنڈے پانی کے چشمے بہہ رہے ہیں۔", "सोलह सौ सात। एक मुग़ल बादशाह सफ़र से वापस आ रहा है। रास्ते में वह एक जगह रुकता है, जहाँ ठंडे पानी के चश्मे बह रहे हैं।", "mughal royal caravan stopping at a garden with springs, painting style", 1, {**S, "stamp": "1607"}),
  ("کہا جاتا ہے کہ وہ منظر دیکھ کر بادشاہ کے منہ سے نکلا، واہ!", "कहा जाता है कि वह मंज़र देख कर बादशाह के मुँह से निकला, वाह!", "clear spring water flowing through a stone channel in a garden, close up", 0, {"label": "واہ!", "hit": True}),
  ("اور اسی ایک لفظ نے اس جگہ کو اس کا نام دے دیا۔", "और इसी एक लफ़्ज़ ने इस जगह को इसका नाम दे दिया।", "old garden pavilion with arches reflected in water, golden light", 0, {}),
  ("آج ہم چلیں گے واہ کینٹ کی سیر پر۔", "आज हम चलेंगे वाह कैंट की सैर पर।", "aerial view of a green planned town with hills behind, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("واہ کینٹ پنجاب کے ضلع راولپنڈی کے پاس، اسلام آباد سے شمال مغرب میں ہے۔", "वाह कैंट पंजाब के ज़िले रावलपिंडी के पास, इस्लामाबाद से उत्तर पच्छिम में है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں اس کی آبادی تقریباً چار لاکھ تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में इसकी आबादी तक़रीबन चार लाख थी।", "neat tree lined streets with houses, people seen from far, morning", 1, {"stamp": "400,733", "hit": True}),
  ("یہ پنجاب کا سترہواں اور پاکستان کا چوبیسواں سب سے بڑا شہر ہے۔", "यह पंजाब का सत्रहवाँ और पाकिस्तान का चौबीसवाँ सबसे बड़ा शहर है।", "MAP", 0, {"stamp": "#24"}),
  ("انیس سو اکیاون میں یہاں صرف تقریباً تینتیس ہزار لوگ رہتے تھے۔", "उन्नीस सौ इक्यावन में यहाँ सिर्फ़ तक़रीबन तैंतीस हज़ार लोग रहते थे।", "old black and white photo style of a small town, sepia", 0, {"stamp": "1951: 32,823"}),
 ]),
 ("مغل باغ", "epic", [
  ("اس جگہ کا پرانا نام جلال سر تھا۔", "इस जगह का पुराना नाम जलाल सर था।", "old map with a hand written place name, parchment", 0, {"label": "جلال سر"}),
  ("بادشاہ جہانگیر نے اپنی یادداشتوں، تزک جہانگیری، میں اس جگہ کا ذکر کیا ہے۔", "बादशाह जहाँगीर ने अपनी याद दाश्तों, तुज़्क ए जहाँगीरी, में इस जगह का ज़िक्र किया है।", "open old persian manuscript with calligraphy, close up", 0, {"label": "تزک جہانگیری"}),
  ("یہاں چشموں کے پانی سے ایک مغل باغ بنا، جسے آج واہ گارڈنز کہا جاتا ہے۔", "यहाँ चश्मों के पानी से एक मुग़ल बाग़ बना, जिसे आज वाह गार्डन्स कहा जाता है।", "mughal garden with water channels, pools and old stone pavilions", 0, {"label": "Wah Gardens", "hit": True}),
  ("یہ باغ کس نے بنوایا، اس پر ذرائع میں فرق ہے۔ کچھ اسے اکبر کے دور کا بتاتے ہیں، اور کچھ راجہ مان سنگھ سے جوڑتے ہیں۔", "यह बाग़ किसने बनवाया, इस पर ज़राए में फ़र्क़ है। कुछ इसे अकबर के दौर का बताते हैं, और कुछ राजा मान सिंह से जोड़ते हैं।", "ruined garden walls with old trees, afternoon light", 0, {}),
  ("مغل بادشاہ کشمیر اور کابل کے سفر میں اکثر یہاں رک کر آرام کرتے تھے۔", "मुग़ल बादशाह कश्मीर और काबुल के सफ़र में अक्सर यहाँ रुक कर आराम करते थे।", "royal tents set up beside a garden pool, painting style", 0, {}),
 ]),
 ("کارخانوں کا شہر", "modern", [
  ("دسمبر انیس سو اکیاون میں یہاں پاکستان آرڈیننس فیکٹریز کے پہلے چار ورکشاپس کا افتتاح ہوا۔", "दिसंबर उन्नीस सौ इक्यावन में यहाँ पाकिस्तान ऑर्डिनेंस फ़ैक्ट्रीज़ के पहले चार वर्कशॉप्स का इफ़्तिताह हुआ।", "large industrial buildings behind trees, sepia photograph look", 0, {"stamp": "12.1951", "hit": True}),
  ("افتتاح اس وقت کے وزیر اعظم خواجہ ناظم الدین نے کیا۔", "इफ़्तिताह उस वक़्त के वज़ीर ए आज़म ख़्वाजा नाज़िमुद्दीन ने किया।", "ribbon cutting ceremony with officials seen from far, sepia", 1, {}),
  ("انہی کارخانوں کی وجہ سے یہ جگہ واہ کینٹ، یعنی واہ چھاؤنی کہلائی۔", "इन्हीं कारख़ानों की वजह से यह जगह वाह कैंट, यानी वाह छावनी कहलाई।", "cantonment gate with a signboard, daylight", 0, {"label": "Wah Cantt"}),
  ("آج یہاں تقریباً بیس صنعتی یونٹ ہیں، اور ہزاروں لوگ ان میں کام کرتے ہیں۔", "आज यहाँ तक़रीबन बीस सनअती यूनिट हैं, और हज़ारों लोग इनमें काम करते हैं।", "workers seen from far leaving a factory gate at shift change", 1, {"stamp": "~20 units"}),
  ("شہر صاف ستھرا اور منصوبہ بندی سے بنا ہے۔ کشادہ سڑکیں، سبزہ، سکول اور کالج اس کی پہچان ہیں۔", "शहर साफ़ सुथरा और मंसूबा बंदी से बना है। कुशादा सड़कें, सब्ज़ा, स्कूल और कॉलेज इसकी पहचान हैं।", "wide clean road with trees and a college building, morning", 0, {}),
 ]),
 ("خدا حافظ واہ کینٹ", "emotional", [
  ("ایک شہر جس کا نام ایک بادشاہ کی حیرت سے پڑا، اور جو آج پاکستان کے بڑے صنعتی شہروں میں سے ایک ہے۔", "एक शहर जिसका नाम एक बादशाह की हैरत से पड़ा, और जो आज पाकिस्तान के बड़े सनअती शहरों में से एक है।", "mughal garden pool at sunset", 0, {}),
  ("یہ تھا واہ کینٹ۔", "यह था वाह कैंट।", "town lights at dusk with hills, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "tree lined road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Wah Cantonment (2023: 400,733; POF December 1951)", "https://en.wikipedia.org/wiki/Wah_Cantonment"),
 ("Wikipedia, Wah Gardens", "https://en.wikipedia.org/wiki/Wah_Gardens"),
 ("Wikipedia, Wah (city) (Jalal Sar; Jahangir 1607)", "https://en.wikipedia.org/wiki/Wah_(city)"),
 ("GlobalSecurity, Wah Cantonment", "https://www.globalsecurity.org/military/world/pakistan/cantt-wah.htm"),
 ("WEC University for Women, About Wah", "https://wecuw.edu.pk/index.php/about/wah"),
]

build({"title": "Wah Cantt ki Sair: Badshah ka Wah | واہ کینٹ کی سیر: بادشاہ کا واہ",
       "title_ur": "واہ کینٹ کی سیر: بادشاہ کا واہ", "thumb_ur": "واہ کینٹ: مغل باغ", "place": "Wah Cantt, Pakistan"},
      ['33.77,72.75', 'واہ کینٹ', 'PAK', 'اسلام آباد@33.68,73.05', 'ٹیکسلا@33.74,72.79', 'حسن ابدال@33.82,72.69'],
      chapters, sources, 'wahcantt.json')
