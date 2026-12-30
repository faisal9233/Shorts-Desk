from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("چھوٹا قصبہ، بڑا ہسپتال", "mystery", [
  ("سندھ کا ایک چھوٹا سا قصبہ۔ لیکن یہاں ملک بھر سے مریض آتے ہیں۔", "सिंध का एक छोटा सा क़स्बा। लेकिन यहाँ मुल्क भर से मरीज़ आते हैं।", "modern hospital building in a small town, morning", 0, S),
  ("کیونکہ یہاں جگر کی پیوند کاری مفت ہوتی ہے۔", "क्योंकि यहाँ जिगर की पैवंदकारी मुफ़्त होती है।", "hospital corridor, soft light, no faces", 0, {"hit": True}),
  ("آج ہم چلیں گے گمبٹ کی سیر پر۔", "आज हम चलेंगे गम्बट की सैर पर।", "aerial view of a small town among date palms, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("گمبٹ سندھ کے ضلع خیرپور کا ایک قصبہ اور تعلقہ ہے۔", "गम्बट सिंध के ज़िले ख़ैरपुर का एक क़स्बा और तअल्लुक़ा है।", "MAP", 0, {}),
  ("دو ہزار پندرہ کی ایک رپورٹ میں اسے تقریباً چالیس ہزار آبادی کا قصبہ بتایا گیا۔", "दो हज़ार पंद्रह की एक रिपोर्ट में इसे तक़रीबन चालीस हज़ार आबादी का क़स्बा बताया गया।", "small town street, people seen from far", 1, {"stamp": "~40,000 (2015)", "hit": True}),
  ("یاد رہے، اسی علاقے کے پنوعاقل کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, इसी इलाक़े के पनो आक़िल की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("جگر کی پیوند کاری", "epic", [
  ("گمبٹ انسٹیٹیوٹ آف میڈیکل سائنسز میں جنوری دو ہزار سولہ میں جگر کی پیوند کاری کا شعبہ بنا۔", "गम्बट इंस्टीट्यूट ऑफ़ मेडिकल साइंसेज़ में जनवरी दो हज़ार सोलह में जिगर की पैवंदकारी का शोबा बना।", "hospital sign, modern building", 0, {"label": "GIMS", "stamp": "Jan 2016", "hit": True}),
  ("اور اسی سال اپریل میں پہلا آپریشن ہوا۔", "और उसी साल अप्रैल में पहला ऑपरेशन हुआ।", "operating theatre lights, no faces", 0, {"stamp": "April 2016"}),
  ("شروع میں جرمنی اور دوسرے ملکوں کے سرجن آئے۔ پھر یہاں کی اپنی ٹیم تیار ہوئی۔", "शुरू में जर्मनी और दूसरे मुल्कों के सर्जन आए। फिर यहाँ की अपनी टीम तैयार हुई।", "surgeons seen from behind in a corridor", 1, {}),
  ("سندھ حکومت کے پیسے سے یہ علاج غریب مریضوں کے لیے مفت ہے۔", "सिंध हुकूमत के पैसे से यह इलाज ग़रीब मरीज़ों के लिए मुफ़्त है।", "patients' families seen from far waiting in a hospital lawn", 1, {"label": "مفت"}),
 ]),
 ("ہزار سے زیادہ", "emotional", [
  ("ایک ہزار کامیاب جگر کی پیوند کاری کے بعد، ایک رپورٹ کے مطابق یہ تعداد تقریباً گیارہ سو تک پہنچ گئی۔", "एक हज़ार कामयाब जिगर की पैवंदकारी के बाद, एक रिपोर्ट के मुताबिक़ यह तादाद तक़रीबन ग्यारह सौ तक पहुँच गई।", "counter numbers rising on a screen", 0, {"stamp": "~1,100", "hit": True}),
  ("یہاں پاکستان میں پہلی بار گردے اور زندہ ڈونر کے جگر کی ایک ساتھ پیوند کاری بھی ہوئی۔", "यहाँ पाकिस्तान में पहली बार गुर्दे और ज़िंदा डोनर के जिगर की एक साथ पैवंदकारी भी हुई।", "medical team hands, close up, no faces", 0, {"label": "First in Pakistan"}),
  ("اور یہاں دو سو سے زیادہ بون میرو ٹرانسپلانٹ بھی ہو چکے ہیں۔", "और यहाँ दो सौ से ज़्यादा बोन मैरो ट्रांसप्लांट भी हो चुके हैं।", "hospital ward window with light", 0, {"stamp": "200+"}),
 ]),
 ("خدا حافظ گمبٹ", "emotional", [
  ("ایک چھوٹا قصبہ، جس نے ہزاروں خاندانوں کو امید دی۔", "एक छोटा क़स्बा, जिसने हज़ारों ख़ानदानों को उम्मीद दी।", "town at sunset with palms", 0, {}),
  ("یہ تھا گمبٹ۔", "यह था गम्बट।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "highway at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Gambat Liver Transplant Center", "https://en.wikipedia.org/wiki/Gambat_Liver_Transplant_Center"),
 ("Dawn (2015), Gambat hospital offers free kidney, liver transplant facilities", "https://dawn.com/news/1194246/gambat-hospital-offers-free-kidney-liver-transplant-facilities"),
 ("The News, Gambat institute completes 1,000 successful liver transplants", "https://thenews.com.pk/print/1190672-gambat-institute-completes-1-000-successful-liver-transplants"),
 ("APP, GIMS ~1,100 liver and 200 bone marrow transplants", "https://www.app.com.pk/?p=1141962"),
 ("Government of Sindh, The Gambat Liver Transplant Center", "https://www.sindh.gov.pk/mega-project/the-gambat-liver-transplant-center"),
]

build({"title": "Gambat ki Sair: Chhota Qasba, Bara Hospital | گمبٹ کی سیر: چھوٹا قصبہ، بڑا ہسپتال",
       "title_ur": "گمبٹ کی سیر: چھوٹا قصبہ، بڑا ہسپتال", "thumb_ur": "گمبٹ", "place": "Gambat, Pakistan"},
      ['27.35,68.52', 'گمبٹ', 'PAK', 'خیرپور@27.53,68.76', 'رانی پور@27.29,68.51', 'سکھر@27.70,68.86'],
      chapters, sources, 'gambat.json')
