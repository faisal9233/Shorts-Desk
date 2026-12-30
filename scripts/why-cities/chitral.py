from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("ہندوکش کے پاؤں میں", "mystery", [
  ("ایک برفانی چوٹی، سات ہزار سات سو میٹر سے اونچی۔ ہندوکش کی سب سے اونچی چوٹی۔", "एक बर्फ़ानी चोटी, सात हज़ार सात सौ मीटर से ऊँची। हिंदूकुश की सबसे ऊँची चोटी।", "massive snow peak above a green valley, morning", 0, {**S, "stamp": "7,708 m"}),
  ("اس کا نام ہے ترچ میر۔ اور اس کے پاؤں میں ایک دریا کے کنارے ایک شہر۔", "इसका नाम है तिरिच मीर। और इसके पाँव में एक दरिया के किनारे एक शहर।", "river valley town under snow mountains", 0, {"label": "Tirich Mir", "hit": True}),
  ("آج ہم چلیں گے چترال کی سیر پر۔", "आज हम चलेंगे चित्राल की सैर पर।", "aerial view of a mountain town by a river, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("چترال خیبر پختونخوا کے شمال میں، دریائے چترال کے کنارے ایک شہر ہے۔", "चित्राल ख़ैबर पख़्तूनख़्वा के शुमाल में, दरियाए चित्राल के किनारे एक शहर है।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں شہر کی آبادی تقریباً ستاون ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में शहर की आबादी तक़रीबन सत्तावन हज़ार थी।", "mountain town bazaar, people seen from far", 1, {"stamp": "57,157", "hit": True}),
  ("انیس سو سینتالیس تک چترال ایک الگ ریاست کا دارالحکومت تھا۔", "उन्नीस सौ सैंतालीस तक चित्राल एक अलग रियासत का दारुलहुकूमत था।", "old princely state photograph, sepia", 0, {"stamp": "1947"}),
 ]),
 ("قلعہ اور شاہی مسجد", "epic", [
  ("دریا کے کنارے شاہی قلعہ ہے، جو ریاست کے حکمرانوں کا گھر تھا۔", "दरिया के किनारे शाही क़िला है, जो रियासत के हुक्मरानों का घर था।", "old mud and timber fort by a rushing river", 0, {"label": "شاہی قلعہ", "hit": True}),
  ("اور اس کے ساتھ ہی سفید گنبدوں والی شاہی مسجد۔", "और उसके साथ ही सफ़ेद गुंबदों वाली शाही मस्जिद।", "white domed mosque with mountains behind", 0, {"label": "شاہی مسجد"}),
  ("ایک ذریعے کے مطابق یہاں انگریزوں کے دور کا پرانا قلعہ اور چھاؤنی بھی اب تک موجود ہے۔", "एक ज़रिये के मुताबिक़ यहाँ अंग्रेज़ों के दौर का पुराना क़िला और छावनी भी अब तक मौजूद है।", "old colonial buildings in a mountain town", 0, {}),
 ]),
 ("کیلاش کی وادیاں", "festive", [
  ("چترال شہر کے جنوب مغرب میں تین دور دراز وادیاں ہیں، جہاں کیلاش لوگ رہتے ہیں۔", "चित्राल शहर के जुनूब मग़रिब में तीन दूर दराज़ वादियाँ हैं, जहाँ कैलाश लोग रहते हैं।", "remote mountain valley with wooden houses on slopes", 0, {"label": "Kalash", "hit": True}),
  ("ان کی اپنی زبان، اپنے رنگ برنگے لباس اور اپنے تہوار ہیں۔", "उनकी अपनी ज़बान, अपने रंग बिरंगे लिबास और अपने त्योहार हैं।", "colorful embroidered dresses seen from behind at a festival", 1, {}),
  ("یاد رہے، بٹ خیلہ اور مالاکنڈ کی طرف کی سیر ہم پہلے کر چکے ہیں۔ چترال کا راستہ وہیں سے، دیر اور لواری سے ہو کر آتا ہے۔", "याद रहे, बट ख़ेला और मालाकंड की तरफ़ की सैर हम पहले कर चुके हैं। चित्राल का रास्ता वहीं से, दीर और लवारी से हो कर आता है।", "MAP", 0, {}),
 ]),
 ("خدا حافظ چترال", "emotional", [
  ("ایک شہر جو برف، دریا اور پرانی ریاست کی یادوں کے بیچ بسا ہے۔", "एक शहर जो बर्फ़, दरिया और पुरानी रियासत की यादों के बीच बसा है।", "snow peak glowing at sunset", 0, {}),
  ("یہ تھا چترال۔", "यह था चित्राल।", "mountain town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "mountain road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Chitral (2023: 57,157; princely state capital; Shahi Qilla, Shahi Mosque)", "https://en.wikipedia.org/wiki/Chitral"),
 ("Wikipedia, Chitral District (Tirich Mir; Kalash valleys)", "https://wikiwand.com/en/articles/Chitral_district"),
 ("Encyclopaedia Iranica, Chitral i. Geography", "https://www.iranicaonline.org/articles/chitral-i-geography/"),
]

build({"title": "Chitral ki Sair: Hindukush ke Paon Mein | چترال کی سیر: ہندوکش کے پاؤں میں",
       "title_ur": "چترال کی سیر: ہندوکش کے پاؤں میں", "thumb_ur": "چترال", "place": "Chitral, Pakistan"},
      ['35.85,71.79', 'چترال', 'PAK', 'ترچ میر@36.26,71.84', 'دیر@35.21,71.88', 'بٹ خیلہ@34.62,71.97'],
      chapters, sources, 'chitral.json')
