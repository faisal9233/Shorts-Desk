from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("درہ خیبر کا دروازہ", "mystery", [
  ("پشاور سے مغرب کی طرف ایک سڑک۔ آگے پہاڑ، اور پہاڑوں کے بیچ دنیا کا ایک مشہور درہ۔", "पेशावर से मग़रिब की तरफ़ एक सड़क। आगे पहाड़, और पहाड़ों के बीच दुनिया का एक मशहूर दर्रा।", "road leading toward rugged brown mountains, morning", 0, S),
  ("اور اس درے کے منہ پر ایک بڑا پتھر کا دروازہ۔", "और इस दर्रे के मुँह पर एक बड़ा पत्थर का दरवाज़ा।", "large stone gateway arch across a road", 0, {"label": "باب خیبر", "hit": True}),
  ("آج ہم چلیں گے جمرود کی سیر پر۔", "आज हम चलेंगे जमरूद की सैर पर।", "aerial view of a town at the foot of mountains, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("جمرود خیبر پختونخوا کے ضلع خیبر کا ایک قصبہ ہے، پشاور کے بالکل مغرب میں، درہ خیبر کے منہ پر۔", "जमरूद ख़ैबर पख़्तूनख़्वा के ज़िले ख़ैबर का एक क़स्बा है, पेशावर के बिल्कुल मग़रिब में, दर्रा ख़ैबर के मुँह पर।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں قصبے کی آبادی تقریباً ساڑھے چھپن ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में क़स्बे की आबादी तक़रीबन साढ़े छप्पन हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "56,642", "hit": True}),
  ("اور پوری تحصیل کی آبادی تقریباً دو لاکھ تینتالیس ہزار۔", "और पूरी तहसील की आबादी तक़रीबन दो लाख तैंतालीस हज़ार।", "villages among dry hills, aerial", 0, {"stamp": "243,290"}),
  ("یاد رہے، پشاور کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, पेशावर की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("جمرود کا قلعہ", "epic", [
  ("یہاں ایک پرانا قلعہ ہے۔ ایک ذریعے کے مطابق اسے اٹھارہ سو تئیس میں سکھ حکومت نے اپنی مغربی سرحد پر بنایا۔", "यहाँ एक पुराना क़िला है। एक ज़रिये के मुताबिक़ इसे अठारह सौ तेईस में सिख हुकूमत ने अपनी मग़रिबी सरहद पर बनाया।", "old fort shaped like a ship on a hill, painting style", 0, {"label": "Jamrud Fort", "stamp": "1823?", "hit": True}),
  ("ڈان اخبار کے مطابق اس کا نام فتح گڑھ رکھا گیا تھا۔", "डॉन अख़बार के मुताबिक़ इसका नाम फ़तहगढ़ रखा गया था।", "fort walls at dusk", 0, {"label": "Fatehgarh"}),
  ("اٹھارہ سو انچاس میں یہ انگریزوں کے پاس آیا۔ بعد میں یہاں خیبر رائفلز کا مرکز رہا، اور خیبر کا محصول بھی یہیں جمع ہوتا تھا۔", "अठारह सौ उनचास में यह अंग्रेज़ों के पास आया। बाद में यहाँ ख़ैबर राइफ़ल्ज़ का मरकज़ रहा, और ख़ैबर का महसूल भी यहीं जमा होता था।", "old colonial frontier post, sepia", 0, {"stamp": "1849"}),
 ]),
 ("باب خیبر", "upbeat", [
  ("قلعے کے بالکل ساتھ باب خیبر ہے، درہ خیبر کے داخلے کی یادگار۔", "क़िले के बिल्कुल साथ बाब-ए-ख़ैबर है, दर्रा ख़ैबर के दाख़िले की यादगार।", "stone gate with trucks passing seen from far", 1, {"hit": True}),
  ("اس سڑک سے آج بھی پاکستان اور افغانستان کے بیچ تجارت کے ٹرک گزرتے ہیں۔", "इस सड़क से आज भी पाकिस्तान और अफ़ग़ानिस्तान के बीच तिजारत के ट्रक गुज़रते हैं।", "decorated trucks on a mountain road", 0, {}),
 ]),
 ("خدا حافظ جمرود", "emotional", [
  ("ایک قصبہ جو صدیوں سے ایک دروازے کا پہرے دار ہے۔", "एक क़स्बा जो सदियों से एक दरवाज़े का पहरेदार है।", "mountains at sunset beyond a stone gate", 0, {}),
  ("یہ تھا جمرود۔", "यह था जमरूद।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Jamrud (2023: 56,642)", "https://en.wikipedia.org/wiki/Jamrud"),
 ("CityPopulation.de, Jamrud tehsil (2023: 243,290)", "https://www.citypopulation.de/en/pakistan/khyberpakhtunkhwa/admin/khyber/40202__jamrud"),
 ("Dawn, Jamrud fort — a valued heritage site (Fatehgarh)", "https://dawn.com/news/1496621/jamrud-fort-a-valued-heritage-site"),
 ("Wikipedia, Jamrud Fort (1849; Khyber Rifles; tolls)", "https://en.wikipedia.org/wiki/Jamrud_Fort"),
 ("Lonely Planet, Jamrud Fort (built 1823)", "https://www.lonelyplanet.com/points-of-interest/jamrud-fort/502210"),
 ("Wikipedia (simple), Bab-e-Khyber", "https://simple.wikipedia.org/wiki/Bab-e-Khyber"),
]

build({"title": "Jamrud ki Sair: Khyber ka Darwaza | جمرود کی سیر: خیبر کا دروازہ",
       "title_ur": "جمرود کی سیر: خیبر کا دروازہ", "thumb_ur": "جمرود", "place": "Jamrud, Pakistan"},
      ['34.00,71.38', 'جمرود', 'PAK', 'پشاور@34.01,71.58', 'لنڈی کوتل@34.10,71.15'],
      chapters, sources, 'jamrud.json')
