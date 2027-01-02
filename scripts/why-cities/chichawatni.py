from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لگایا ہوا جنگل", "mystery", [
  ("سیدھی قطاروں میں ہزاروں درخت، اور ان کے بیچ سے گزرتی ایک نہر۔", "सीधी क़तारों में हज़ारों दरख़्त, और उनके बीच से गुज़रती एक नहर।", "planted forest with straight rows of tall trees and a canal, morning mist", 0, S),
  ("یہ جنگل خود نہیں اگا۔ اسے سو سال پہلے انسانوں نے لگایا تھا۔", "यह जंगल ख़ुद नहीं उगा। इसे सौ साल पहले इंसानों ने लगाया था।", "old forest road with tall trees, sepia look", 0, {"hit": True}),
  ("آج ہم چلیں گے چیچہ وطنی کی سیر پر۔", "आज हम चलेंगे चीचा वतनी की सैर पर।", "aerial view of a town next to a large forest, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چیچہ وطنی پنجاب کے ضلع ساہیوال کی ایک تحصیل اور شہر ہے۔", "चीचा वतनी पंजाब के ज़िले साहीवाल की एक तहसील और शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ایک لاکھ بارہ ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन एक लाख बारह हज़ार थी।", "busy town bazaar, people seen from far", 1, {"stamp": "112,191", "hit": True}),
  ("انیس سو بہتر میں یہ صرف تقریباً چونتیس ہزار تھی۔", "उन्नीस सौ बहत्तर में यह सिर्फ़ तक़रीबन चौंतीस हज़ार थी।", "MAP", 0, {"stamp": "1972: 34,064"}),
  ("اور پورے ساہیوال ضلع کی آبادی تقریباً اٹھائیس لاکھ بیاسی ہزار ہے۔", "और पूरे साहीवाल ज़िले की आबादी तक़रीबन अट्ठाईस लाख बयासी हज़ार है।", "villages among fields, aerial", 0, {"stamp": "2,881,811"}),
 ]),
 ("چیچہ وطنی کا جنگل", "epic", [
  ("یہاں کا جنگل چیچہ وطنی ریزرو فاریسٹ کہلاتا ہے، اور شہر محکمہ جنگلات کی ایک ڈویژن کا صدر مقام ہے۔", "यहाँ का जंगल चीचा वतनी रिज़र्व फ़ॉरेस्ट कहलाता है, और शहर महकमा ए जंगलात की एक डिवीज़न का सदर मक़ाम है।", "forest department sign at the edge of a woodland", 0, {"label": "Reserved Forest", "hit": True}),
  ("چیچہ وطنی پلانٹیشن انیس سو تئیس سے ہے۔", "चीचा वतनी प्लांटेशन उन्नीस सौ तेईस से है।", "old photograph style of workers planting saplings in rows", 1, {"stamp": "1923"}),
  ("ایک ذریعے کے مطابق چھانگا مانگا کے بعد یہ پاکستان کا دوسرا سب سے بڑا لگایا ہوا جنگل ہے۔", "एक ज़रिये के मुताबिक़ छांगा मांगा के बाद यह पाकिस्तान का दूसरा सबसे बड़ा लगाया हुआ जंगल है।", "MAP", 0, {"label": "#2"}),
  ("گرمیوں میں یہ جنگل آس پاس کے لوگوں کے لیے سائے اور سیر کی جگہ ہے۔", "गर्मियों में यह जंगल आस पास के लोगों के लिए साये और सैर की जगह है।", "families seen from far walking on a shaded forest path", 1, {}),
 ]),
 ("کھیت اور سڑک", "upbeat", [
  ("چیچہ وطنی لاہور ملتان سڑک اور ریلوے لائن پر ہے۔", "चीचा वतनी लाहौर मुल्तान सड़क और रेलवे लाइन पर है।", "train passing through farmland near a forest", 0, {"hit": True}),
  ("آس پاس کے کھیتوں میں گندم، کپاس اور مکئی اگتی ہے۔", "आस पास के खेतों में गेहूँ, कपास और मक्का उगती है।", "farmers seen from far in a maize field", 1, {}),
  ("یاد رہے، اسی علاقے کی طرف ہماری پہلی سیر پاکپتن کی تھی۔", "याद रहे, इसी इलाक़े की तरफ़ हमारी पहली सैर पाकपत्तन की थी।", "MAP", 0, {}),
 ]),
 ("خدا حافظ چیچہ وطنی", "emotional", [
  ("ایک شہر جس کے پاس انسانوں کا لگایا ہوا ایک پورا جنگل ہے۔", "एक शहर जिसके पास इंसानों का लगाया हुआ एक पूरा जंगल है।", "forest at sunset", 0, {}),
  ("یہ تھا چیچہ وطنی۔", "यह था चीचा वतनी।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "forest road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chichawatni (Reserved Forest; plantation 1923; 2023: 112,191)", "https://en.wikipedia.org/wiki/Chichawatni"),
 ("CityPopulation.de, Chichawatni (1972–2023)", "https://citypopulation.de/en/pakistan/punjab/sahiwal/7290201__chīchāwatni"),
 ("Wikipedia, Chichawatni Tehsil", "https://en.wikipedia.org/wiki/Chichawatni_Tehsil"),
 ("Wikipedia, Sahiwal District (2023: 2,881,811)", "https://en.wikipedia.org/wiki/Sahiwal_District"),
]

build({"title": "Chichawatni ki Sair: Lagaya Hua Jungle | چیچہ وطنی کی سیر: لگایا ہوا جنگل",
       "title_ur": "چیچہ وطنی کی سیر: لگایا ہوا جنگل", "thumb_ur": "چیچہ وطنی", "place": "Chichawatni, Pakistan"},
      ['30.53,72.69', 'چیچہ وطنی', 'PAK', 'ساہیوال@30.67,73.11', 'میاں چنوں@30.44,72.35', 'پاکپتن@30.34,73.39'],
      chapters, sources, 'chichawatni.json')
