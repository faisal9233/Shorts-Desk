from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لال میدان", "mystery", [
  ("دور سے دیکھیں تو لگتا ہے زمین پر لال قالین بچھا ہے۔", "दूर से देखें तो लगता है ज़मीन पर लाल क़ालीन बिछा है।", "huge field covered with drying red chillies, aerial, bright sun", 0, S),
  ("قریب جائیں تو پتا چلتا ہے، یہ لاکھوں سرخ مرچیں ہیں جو دھوپ میں سوکھ رہی ہیں۔", "क़रीब जाएँ तो पता चलता है, यह लाखों सुर्ख़ मिर्चें हैं जो धूप में सूख रही हैं।", "close up of piles of dried red chillies", 0, {"hit": True}),
  ("اس چھوٹے سے شہر کو ایشیا کا سرخ مرچ کا دارالحکومت کہا جاتا ہے۔", "इस छोटे से शहर को एशिया का सुर्ख़ मिर्च का दारुल हुकूमत कहा जाता है।", "chilli market yard with sacks and traders seen from far", 1, {}),
  ("آج ہم چلیں گے کنری کی سیر پر۔", "आज हम चलेंगे कुनरी की सैर पर।", "aerial view of a small sindhi town among red and green fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("کنری سندھ کے ضلع عمرکوٹ کا ایک قصبہ اور تعلقہ ہے، صحرائے تھر کے کنارے۔", "कुनरी सिंध के ज़िले उमरकोट का एक क़स्बा और तअल्लुक़ा है, सहराए थर के किनारे।", "MAP", 0, {}),
  ("دو ہزار تئیس کی مردم شماری میں تعلقے کی آبادی تقریباً دو لاکھ سینتیس ہزار تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में तअल्लुक़े की आबादी तक़रीबन दो लाख सैंतीस हज़ार थी।", "villages among fields at the edge of a desert, aerial", 0, {"stamp": "237,063", "hit": True}),
  ("خود قصبہ چھوٹا ہے۔ ایک رپورٹ اس کی آبادی تقریباً پچیس ہزار بتاتی ہے۔", "ख़ुद क़स्बा छोटा है। एक रिपोर्ट इसकी आबादी तक़रीबन पच्चीस हज़ार बताती है।", "quiet small town street with low houses, afternoon", 0, {"stamp": "~25,000"}),
  ("پورے عمرکوٹ ضلع کی آبادی تقریباً ساڑھے گیارہ لاکھ ہے۔", "पूरे उमरकोट ज़िले की आबादी तक़रीबन साढ़े ग्यारह लाख है।", "MAP", 0, {"stamp": "1,159,831"}),
 ]),
 ("مرچ کی منڈی", "upbeat", [
  ("کنری کی منڈی کو ایشیا کی سب سے بڑی مرچ منڈی کہا جاتا ہے۔ یہ لقب سرکاری نہیں، مگر عام طور پر یہی کہا جاتا ہے۔", "कुनरी की मंडी को एशिया की सबसे बड़ी मिर्च मंडी कहा जाता है। यह लक़ब सरकारी नहीं, मगर आम तौर पर यही कहा जाता है।", "busy chilli market with mountains of red chillies", 0, {"label": "Chilli Capital", "hit": True}),
  ("ایک رپورٹ کے مطابق فصل کے موسم میں یہاں روزانہ دو سو میٹرک ٹن سے زیادہ مرچ بکتی ہے۔", "एक रिपोर्ट के मुताबिक़ फ़सल के मौसम में यहाँ रोज़ाना दो सौ मीट्रिक टन से ज़्यादा मिर्च बिकती है।", "trucks being loaded with sacks of chillies", 0, {"stamp": "200+ ton/day"}),
  ("اور یہ علاقہ پاکستان کی پچاسی فیصد سے زیادہ سرخ مرچ پیدا کرتا ہے۔", "और यह इलाक़ा पाकिस्तान की पचासी फ़ीसद से ज़्यादा सुर्ख़ मिर्च पैदा करता है।", "MAP", 0, {"stamp": "85%+", "hit": True}),
  ("یعنی پاکستان میں جو لال مرچ کھانے میں ڈالی جاتی ہے، اس کا بڑا حصہ یہیں سے آتا ہے۔", "यानी पाकिस्तान में जो लाल मिर्च खाने में डाली जाती है, उसका बड़ा हिस्सा यहीं से आता है।", "red chilli powder being added to a pot of curry, close up", 0, {}),
  ("کھیتوں میں مرچ چننے والے مزدور رنگین کپڑوں میں دور سے پھولوں کی طرح لگتے ہیں۔", "खेतों में मिर्च चुनने वाले मज़दूर रंगीन कपड़ों में दूर से फूलों की तरह लगते हैं।", "workers in colorful clothes seen from far picking chillies in a field", 1, {}),
 ]),
 ("مشکلیں", "sad", [
  ("مگر مرچ کی فصل نازک ہے۔ بے وقت بارش، بیماریاں اور قیمتوں کا اتار چڑھاؤ کسانوں کے لیے بڑا مسئلہ ہیں۔", "मगर मिर्च की फ़सल नाज़ुक है। बेवक़्त बारिश, बीमारियाँ और क़ीमतों का उतार चढ़ाव किसानों के लिए बड़ा मसला हैं।", "dark rain clouds over a chilli drying field", 0, {}),
  ("کبھی کبھی بارش میں سوکھتی مرچیں خراب ہو جاتی ہیں، اور پورے سال کی محنت ضائع ہو جاتی ہے۔", "कभी कभी बारिश में सूखती मिर्चें ख़राब हो जाती हैं, और पूरे साल की मेहनत ज़ाया हो जाती है।", "wet chillies on muddy ground after rain, close up", 0, {}),
  ("اسی لیے یہاں کے لوگ بہتر گوداموں اور سکھانے کے نئے طریقوں کی ضرورت کی بات کرتے ہیں۔", "इसी लिए यहाँ के लोग बेहतर गोदामों और सुखाने के नए तरीक़ों की ज़रूरत की बात करते हैं।", "covered warehouse storing sacks of chillies", 0, {}),
 ]),
 ("خدا حافظ کنری", "emotional", [
  ("ایک چھوٹا سا قصبہ، جو پورے ملک کے کھانوں کو ذائقہ اور رنگ دیتا ہے۔", "एक छोटा सा क़स्बा, जो पूरे मुल्क के खानों को ज़ायक़ा और रंग देता है।", "red chilli field at sunset", 0, {}),
  ("یہ تھا کنری۔", "यह था कुनरी।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "desert edge road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Kunri Tehsil (2023: 237,063; chilli capital claim)", "https://en.wikipedia.org/wiki/Kunri_Tehsil"),
 ("Google Arts & Culture, A virtual tour of Asia's largest chili market: Kunri", "https://artsandculture.google.com/story/aQVxikIP3LMmLw"),
 ("The Star, Red alert in chilli capital (200+ t/day; 85%+; ~25,000)", "https://www.thestar.com.my/news/focus/2026/08/26/red-alert-in-chilli-capital"),
 ("Dawn, Painful pinch of pepper prices", "https://dawn.com/news/1792636"),
 ("Wikipedia, Umerkot District (2023: 1,159,831)", "https://en.wikipedia.org/wiki/Umerkot_District"),
]

build({"title": "Kunri ki Sair: Laal Mirch ka Shehar | کنری کی سیر: لال مرچ کا شہر",
       "title_ur": "کنری کی سیر: لال مرچ کا شہر", "thumb_ur": "کنری: مرچوں کی منڈی", "place": "Kunri, Pakistan"},
      ['25.18,69.57', 'کنری', 'PAK', 'عمرکوٹ@25.36,69.74', 'میرپور خاص@25.53,69.01', 'مٹھی@24.74,69.80'],
      chapters, sources, 'kunri.json')
