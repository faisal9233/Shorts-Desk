from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پٹریوں کا سنگم", "mystery", [
  ("کراچی سے شمال کی طرف جاتی بڑی ریلوے لائن۔ اور اس پر ایک اسٹیشن، جہاں سے ایک اور پٹری الگ ہوتی تھی۔", "कराची से शुमाल की तरफ़ जाती बड़ी रेलवे लाइन। और उस पर एक स्टेशन, जहाँ से एक और पटरी अलग होती थी।", "railway junction with diverging tracks, morning", 0, S),
  ("اس جنکشن کے گرد ایک شہر بڑھا۔", "इस जंक्शन के गिर्द एक शहर बढ़ा।", "town around a railway station", 0, {"hit": True}),
  ("آج ہم چلیں گے محراب پور کی سیر پر۔", "आज हम चलेंगे मेहराबपुर की सैर पर।", "aerial view of a town by a railway line, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("محراب پور سندھ کے ضلع نوشہرو فیروز کا ایک شہر ہے۔", "मेहराबपुर सिंध के ज़िले नौशहरो फ़ीरोज़ का एक शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں اس کی آبادی تقریباً اٹھاون ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में इसकी आबादी तक़रीबन अठावन हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "57,978", "hit": True}),
  ("دو ہزار سترہ میں یہ تقریباً ساڑھے تریپن ہزار تھی۔", "दो हज़ार सत्रह में यह तक़रीबन साढ़े तिरपन हज़ार थी।", "MAP", 0, {"stamp": "2017: 53,608"}),
 ]),
 ("محراب پور جنکشن", "epic", [
  ("محراب پور کراچی سے شمال جانے والی مین ریلوے لائن پر ہے۔", "मेहराबपुर कराची से शुमाल जाने वाली मेन रेलवे लाइन पर है।", "long train passing a station", 0, {"hit": True}),
  ("یہ ایک جنکشن ہے، جہاں سے ایک برانچ لائن ٹنڈو آدم کی طرف جاتی تھی۔ یہ لائن اب استعمال میں نہیں۔", "यह एक जंक्शन है, जहाँ से एक ब्रांच लाइन टंडो आदम की तरफ़ जाती थी। यह लाइन अब इस्तेमाल में नहीं।", "abandoned railway track overgrown with grass", 0, {"label": "Mehrabpur Jn · MHR"}),
  ("یاد رہے، مورو، کنڈیارو اور نواب شاہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, मोरो, कंडियारो और नवाबशाह की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("سندھ کے کھیت", "upbeat", [
  ("شہر کے آس پاس دریائے سندھ کے بائیں کنارے کے نہری کھیت ہیں۔", "शहर के आस पास दरियाए सिंध के बाएँ किनारे के नहरी खेत हैं।", "farmers seen from far in green canal-fed fields", 1, {"hit": True}),
  ("سچ یہ ہے کہ اس شہر کی پرانی تاریخ کے بارے میں ہمیں کوئی پکا ذریعہ نہیں ملا۔", "सच यह है कि इस शहर की पुरानी तारीख़ के बारे में हमें कोई पक्का ज़रिया नहीं मिला।", "old station building", 0, {}),
 ]),
 ("خدا حافظ محراب پور", "emotional", [
  ("ریل کی سیٹی، اور اس کے گرد بسا ایک شہر۔", "रेल की सीटी, और उसके गिर्द बसा एक शहर।", "train at sunset", 0, {}),
  ("یہ تھا محراب پور۔", "यह था मेहराबपुर।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "railway track at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Mehrabpur (2017–2023; junction)", "https://en.wikipedia.org/wiki/Mehrabpur"),
 ("Wikipedia, Mehrabpur Junction railway station (MHR; Tando Adam branch)", "https://en.wikipedia.org/wiki/Mehrabpur_Junction_railway_station"),
 ("CityPopulation.de, Mehrabpur", "https://citypopulation.de/en/pakistan/sindh/naushahro_feroze/8140304__mehrābpur"),
]

build({"title": "Mehrabpur ki Sair: Patriyon ka Sangam | محراب پور کی سیر: پٹریوں کا سنگم",
       "title_ur": "محراب پور کی سیر: پٹریوں کا سنگم", "thumb_ur": "محراب پور", "place": "Mehrabpur, Pakistan"},
      ['27.10,68.42', 'محراب پور', 'PAK', 'نوشہرو فیروز@26.84,68.12', 'مورو@26.66,68.00', 'کنڈیارو@27.06,68.21'],
      chapters, sources, 'mehrabpur.json')
