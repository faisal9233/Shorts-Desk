from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("کمراٹ کا دروازہ", "mystery", [
  ("دریائے پنجکوڑہ کا ٹھنڈا، تیز پانی، گھنے جنگل، اور برف سے ڈھکی چوٹیاں۔", "दरियाए पंजकोड़ा का ठंडा, तेज़ पानी, घने जंगल, और बर्फ़ से ढकी चोटियाँ।", "fast clear river through pine forest with snowy peaks, morning", 0, S),
  ("اس دریا کے کنارے ایک چھوٹا سا پہاڑی قصبہ ہے، جہاں سے ایک مشہور وادی کا سفر شروع ہوتا ہے۔", "इस दरिया के किनारे एक छोटा सा पहाड़ी क़स्बा है, जहाँ से एक मशहूर वादी का सफ़र शुरू होता है।", "small mountain village by a river", 0, {"hit": True}),
  ("آج ہم چلیں گے تھل کی سیر پر۔", "आज हम चलेंगे थल की सैर पर।", "aerial view of a mountain village in a forested valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("یہ تھل خیبر پختونخوا کے ضلع اپر دیر کے پہاڑی علاقے میں ہے، دریائے پنجکوڑہ کے کنارے۔", "यह थल ख़ैबर पख़्तूनख़्वा के ज़िले अपर दीर के पहाड़ी इलाक़े में है, दरियाए पंजकोड़ा के किनारे।", "MAP", 0, {}),
  ("ایک ذریعے کے مطابق یہ تقریباً سات ہزار فٹ کی بلندی پر ہے، اور اسے کمراٹ وادی کا بیس کیمپ کہا جاتا ہے۔", "एक ज़रिये के मुताबिक़ यह तक़रीबन सात हज़ार फ़ुट की बुलंदी पर है, और कुमराट वादी का बेस कैंप कहलाता है।", "tents in a forest clearing", 0, {"stamp": "~7,000 ft", "hit": True}),
  ("سچ یہ ہے کہ اس قصبے کی آبادی کا کوئی پکا عدد ہمیں نہیں ملا۔", "सच यह है कि इस क़स्बे की आबादी का कोई पक्का अदद हमें नहीं मिला।", "village houses of wood and stone", 0, {}),
 ]),
 ("کمراٹ وادی", "epic", [
  ("کمراٹ وادی، پنجکوڑہ وادی کا اوپری حصہ ہے، اپر دیر میں۔", "कुमराट वादी, पंजकोड़ा वादी का ऊपरी हिस्सा है, अपर दीर में।", "alpine meadow with tall pines and a river", 0, {"label": "Kumrat", "hit": True}),
  ("تھل سے کمراٹ تک گاڑی میں تقریباً پینتالیس منٹ لگتے ہیں۔ آگے کی سڑک کچی ہے، اس لیے اکثر فور ویل گاڑی چاہیے ہوتی ہے۔", "थल से कुमराट तक गाड़ी में तक़रीबन पैंतालीस मिनट लगते हैं। आगे की सड़क कच्ची है, इसलिए अक्सर फ़ोर व्हील गाड़ी चाहिए होती है।", "jeep on a rough mountain track seen from far", 0, {"stamp": "~45 min"}),
  ("ڈان کے مطابق کمراٹ اب سیاحوں کی ایک مقبول جگہ بن چکی ہے۔", "डॉन के मुताबिक़ कुमराट अब सय्याहों की एक मक़बूल जगह बन चुकी है।", "tourists seen from behind walking in a meadow", 1, {}),
 ]),
 ("پہاڑ کی زندگی", "upbeat", [
  ("گرمیوں میں یہاں سیاح آتے ہیں، اور سردیوں میں برف پورے علاقے کو ڈھانپ لیتی ہے۔", "गर्मियों में यहाँ सय्याह आते हैं, और सर्दियों में बर्फ़ पूरे इलाक़े को ढाँप लेती है।", "snow-covered wooden houses in a valley", 0, {"hit": True}),
  ("یاد رہے، دیر کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, दीर की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ تھل", "emotional", [
  ("دریا کے کنارے ایک چھوٹا قصبہ، جو ایک خوبصورت وادی کا دروازہ ہے۔", "दरिया के किनारे एक छोटा क़स्बा, जो एक ख़ूबसूरत वादी का दरवाज़ा है।", "mountains at sunset", 0, {}),
  ("یہ تھا تھل۔", "यह था थल।", "village at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kumrat Valley (upper Panjkora, Upper Dir)", "https://en.wikipedia.org/wiki/Kumrat_Valley"),
 ("Dawn, Dir's Kumrat valley a popular tourist destination", "https://www.dawn.com/news/1407095/dirs-kumrat-valley-a-popular-tourist-destination"),
 ("Express Tribune, Bringing back the tourists to Kumrat (Thal; 45 min)", "https://tribune.com.pk/story/914932/untapped-potential-bringing-back-the-tourists-to-kumrat"),
]

build({"title": "Thal ki Sair: Kumrat ka Darwaza | تھل کی سیر: کمراٹ کا دروازہ",
       "title_ur": "تھل کی سیر: کمراٹ کا دروازہ", "thumb_ur": "تھل", "place": "Thal, Pakistan"},
      ['35.48,72.24', 'تھل', 'PAK', 'کمراٹ@35.53,72.22', 'دیر@35.21,71.88', 'شرینگل@35.29,72.03'],
      chapters, sources, 'thal.json')
