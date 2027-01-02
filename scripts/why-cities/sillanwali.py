from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("سنہرے ہاتھ", "mystery", [
  ("لکڑی کا ایک ٹکڑا۔ خراد پر گھومتا ہے، اور ایک کاریگر کے ہاتھ اسے ایک خوبصورت پیالے میں بدل دیتے ہیں۔", "लकड़ी का एक टुकड़ा। ख़राद पर घूमता है, और एक कारीगर के हाथ उसे एक ख़ूबसूरत प्याले में बदल देते हैं।", "wooden bowl turning on a lathe, hands only, close up, morning light", 0, S),
  ("یہ پیالہ پھر سمندر پار کسی دوسرے ملک کے گھر میں پہنچتا ہے۔", "यह प्याला फिर समंदर पार किसी दूसरे मुल्क के घर में पहुँचता है।", "carved wooden crafts packed in boxes", 0, {"hit": True}),
  ("آج ہم چلیں گے سلانوالی کی سیر پر۔", "आज हम चलेंगे सिलानवाली की सैर पर।", "aerial view of a town among fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("سلانوالی پنجاب کے ضلع سرگودھا کا ایک شہر اور تحصیل کا صدر مقام ہے، سرگودھا شہر سے تقریباً سینتیس کلومیٹر۔", "सिलानवाली पंजाब के ज़िले सरगोधा का एक शहर और तहसील का सदर मक़ाम है, सरगोधा शहर से तक़रीबन सैंतीस किलोमीटर।", "MAP", 0, {"stamp": "37 km"}),
  ("دو ہزار تئیس کی مردم شماری میں اس کی آبادی تقریباً انچاس ہزار تین سو تھی۔", "दो हज़ार तेईस की मर्दुम शुमारी में इसकी आबादी तक़रीबन उनचास हज़ार तीन सौ थी।", "busy town bazaar, people seen from far", 1, {"stamp": "49,311", "hit": True}),
  ("پوری تحصیل سولہ یونین کونسلوں میں بٹی ہے، اور اس کی آبادی تقریباً تین لاکھ چھیاسی ہزار ہے۔", "पूरी तहसील सोलह यूनियन काउंसिलों में बंटी है, और इसकी आबादी तक़रीबन तीन लाख छियासी हज़ार है।", "villages among fields, aerial", 0, {"stamp": "385,887"}),
 ]),
 ("لکڑی کا کام", "epic", [
  ("سلانوالی لکڑی کے دستکاری کے کام کے لیے مشہور ہے۔ ایک صنعت کار کے مطابق یہ کام پاکستان بننے کے وقت سے یہاں ہو رہا ہے۔", "सिलानवाली लकड़ी के दस्तकारी के काम के लिए मशहूर है। एक सनअतकार के मुताबिक़ यह काम पाकिस्तान बनने के वक़्त से यहाँ हो रहा है।", "workshop with carved wooden items on shelves", 0, {"hit": True}),
  ("ایکسپریس ٹریبیون کے مطابق یہاں دس ہزار سے زیادہ لوگوں کا روزگار اسی کام سے جڑا ہے، اور تقریباً سو چھوٹے بڑے کارخانے ہیں۔", "एक्सप्रेस ट्रिब्यून के मुताबिक़ यहाँ दस हज़ार से ज़्यादा लोगों का रोज़गार इसी काम से जुड़ा है, और तक़रीबन सौ छोटे बड़े कारख़ाने हैं।", "craftsmen seen from behind working in a wood workshop", 1, {"stamp": "10,000+ · ~100"}),
  ("یہاں کی چیزیں ملائیشیا، چین، انڈونیشیا، امارات، یورپ اور امریکہ تک جاتی ہیں۔", "यहाँ की चीज़ें मलेशिया, चीन, इंडोनेशिया, इमारात, यूरोप और अमरीका तक जाती हैं।", "world map with lines from a small town", 0, {}),
 ]),
 ("مشکلیں", "sad", [
  ("لیکن مہنگی بجلی اور کم مزدوری نے اس کام کو مشکل بنا دیا ہے۔", "लेकिन महंगी बिजली और कम मज़दूरी ने इस काम को मुश्किल बना दिया है।", "dim workshop with idle lathe", 0, {"hit": True}),
  ("یاد رہے، سرگودھا، کوٹ مومن اور فاروکہ کی سیر ہم پہلے کر چکے ہیں۔", "याद रहे, सरगोधा, कोट मोमिन और फ़ारूका की सैर हम पहले कर चुके हैं।", "MAP", 0, {}),
 ]),
 ("خدا حافظ سلانوالی", "emotional", [
  ("ایک شہر جس کے کاریگروں کے ہاتھ دنیا بھر میں پہنچتے ہیں۔", "एक शहर जिसके कारीगरों के हाथ दुनिया भर में पहुँचते हैं।", "wooden crafts glowing in sunset light", 0, {}),
  ("یہ تھا سلانوالی۔", "यह था सिलानवाली।", "town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "country road at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Express Tribune, The golden hands of Sillanwali (2020)", "https://tribune.com.pk/story/2184303/golden-hands-sillanwali"),
 ("Dawn, High-cost power takes its toll on handicraft business", "https://www.dawn.com/news/1494252/high-cost-power-takes-its-toll-on-handicraft-business"),
 ("Wikipedia, Sillanwali (2023: 49,311; 37 km)", "https://en.wikipedia.org/wiki/Sillanwali"),
 ("Wikipedia, Sillanwali Tehsil (16 union councils)", "https://en.wikipedia.org/wiki/Sillanwali_Tehsil"),
 ("CityPopulation.de, Sillanwali tehsil (2023: 385,887)", "https://www.citypopulation.de/en/pakistan/punjab/admin/sargodha/73002__sillanwali"),
]

build({"title": "Sillanwali ki Sair: Sunehre Haath | سلانوالی کی سیر: سنہرے ہاتھ",
       "title_ur": "سلانوالی کی سیر: سنہرے ہاتھ", "thumb_ur": "سلانوالی", "place": "Sillanwali, Pakistan"},
      ['31.83,72.54', 'سلانوالی', 'PAK', 'سرگودھا@32.08,72.67', 'فاروکہ@31.89,72.41', 'جھنگ@31.27,72.32'],
      chapters, sources, 'sillanwali.json')
