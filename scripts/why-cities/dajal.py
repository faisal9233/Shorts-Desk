from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پہاڑوں کے دامن میں", "mystery", [
  ("پنجاب کے جنوب مغربی کونے میں، جہاں میدان ختم ہو کر پہاڑ شروع ہوتے ہیں، ایک قصبہ ہے۔", "पंजाब के दक्षिण पच्छिमी कोने में, जहाँ मैदान ख़त्म हो कर पहाड़ शुरू होते हैं, एक क़स्बा है।", "flat green plains ending at brown mountains, wide shot, morning", 0, S),
  ("اس قصبے کے نام پر گائے کی ایک نسل بھی ہے۔", "इस क़स्बे के नाम पर गाय की एक नस्ल भी है।", "strong white cattle grazing in a field", 0, {"hit": True}),
  ("اور چھ سال میں اس کی آبادی تقریباً دوگنی ہو گئی۔", "और छह साल में इसकी आबादी तक़रीबन दोगुनी हो गई।", "small town with new houses at its edges, aerial", 0, {}),
  ("آج ہم چلیں گے داجل کی سیر پر۔", "आज हम चलेंगे दाजल की सैर पर।", "aerial view of a small town with mountains in the background, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("داجل پنجاب کے ضلع راجن پور میں تحصیل داجل کا صدر مقام ہے۔", "दाजल पंजाब के ज़िले राजनपुर में तहसील दाजल का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ بلوچستان کی سرحد کے قریب ہے، اور پہاڑ یہاں سے صرف چند کلومیٹر دور ہیں۔", "यह बलूचिस्तान की सरहद के क़रीब है, और पहाड़ यहाँ से सिर्फ़ चंद किलोमीटर दूर हैं।", "MAP", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں اس کی آبادی تقریباً بائیس ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में इसकी आबादी तक़रीबन बाईस हज़ार थी।", "small town bazaar with shops, people seen from far", 1, {"stamp": "2017: 22,244"}),
  ("اور ایک ذریعے کے مطابق دو ہزار تئیس میں یہ تقریباً چالیس ہزار سات سو ہو گئی۔", "और एक ज़रिये के मुताबिक़ दो हज़ार तेईस में यह तक़रीबन चालीस हज़ार सात सौ हो गई।", "busy town street with motorbikes and carts", 1, {"stamp": "2023: ~40,666", "hit": True}),
  ("انیس سو اٹھانوے میں یہ تقریباً پندرہ ہزار تھی۔", "उन्नीस सौ अट्ठानवे में यह तक़रीबन पंद्रह हज़ार थी।", "MAP", 0, {"stamp": "1998: 15,197"}),
 ]),
 ("پرانی کہانی", "epic", [
  ("ایک روایت کے مطابق داجل شروع میں ایک چھوٹا سا گاؤں تھا، اور وقت کے ساتھ اس کا نام بدلتے بدلتے داجل بن گیا۔", "एक रिवायत के मुताबिक़ दाजल शुरू में एक छोटा सा गाँव था, और वक़्त के साथ इसका नाम बदलते बदलते दाजल बन गया।", "small mud village at the foot of mountains, painting style", 0, {}),
  ("کہا جاتا ہے کہ اٹھارہ سو ستائیس تک یہ علاقہ خان آف قلات کے پاس تھا۔", "कहा जाता है कि अठारह सौ सत्ताईस तक यह इलाक़ा ख़ान ऑफ़ क़लात के पास था।", "old stone fort in dry mountain land, painting style", 0, {"stamp": "1827", "hit": True}),
  ("یعنی بلوچستان سے اس کا رشتہ صرف سرحد کا نہیں، تاریخ کا بھی ہے۔", "यानी बलूचिस्तान से इसका रिश्ता सिर्फ़ सरहद का नहीं, तारीख़ का भी है।", "MAP", 0, {}),
 ]),
 ("کھیت اور مویشی", "upbeat", [
  ("داجل کی زمین زرخیز ہے۔ یہاں کپاس، گندم، سبزیاں، آم اور کھجور اگتے ہیں۔", "दाजल की ज़मीन ज़रख़ेज़ है। यहाँ कपास, गेहूँ, सब्ज़ियाँ, आम और खजूर उगते हैं।", "date palms beside a cotton field, golden light", 0, {"hit": True}),
  ("کھیتوں کو پانی داجل نہر سے ملتا ہے، جو دریائے سندھ پر تونسہ بیراج سے نکلتی ہے۔", "खेतों को पानी दाजल नहर से मिलता है, जो दरियाए सिंध पर तौंसा बैराज से निकलती है।", "barrage gates on a wide river releasing water", 0, {"label": "تونسہ بیراج"}),
  ("اور یہاں کی پہچان دجل نسل کی گائے بھی ہے، جو مضبوط اور محنتی جانور مانی جاتی ہے۔", "और यहाँ की पहचान दाजल नस्ल की गाय भी है, जो मज़बूत और मेहनती जानवर मानी जाती है।", "white cattle pulling a cart in a village, warm light", 0, {"label": "Dajal cattle"}),
  ("گرمیوں میں یہاں کے لوگ ٹھنڈک کے لیے پہاڑوں پر ماڑی کے ہل سٹیشن جاتے ہیں۔", "गर्मियों में यहाँ के लोग ठंडक के लिए पहाड़ों पर माड़ी के हिल स्टेशन जाते हैं।", "mountain road climbing to a cool green plateau", 0, {}),
 ]),
 ("خدا حافظ داجل", "emotional", [
  ("ایک قصبہ جو پہاڑوں کے دامن میں بسا ہے، اور جس کی پہچان اس کے کھیت اور مویشی ہیں۔", "एक क़स्बा जो पहाड़ों के दामन में बसा है, और जिसकी पहचान इसके खेत और मवेशी हैं।", "mountains at sunset over fields", 0, {}),
  ("یہ تھا داجل۔", "यह था दाजल।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road toward mountains at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Dajal Tehsil (Khan of Kalat until 1827; crops; Dajal canal; Marri)", "https://en.wikipedia.org/wiki/Dajal_Tehsil"),
 ("CityPopulation.de, Dajal (1998–2023)", "https://citypopulation.de/en/pakistan/punjab/rajanpur/7270302__dājal/"),
 ("Pakistan Bureau of Statistics, 2017 census, Rajanpur", "https://www.pbs.gov.pk/sites/default/files/population/2017/results/06825.pdf"),
 ("Wikipedia, Dajal cattle", "https://en.wikipedia.org/wiki/Dajal_cattle"),
 ("Wikipedia, Rajanpur District", "https://en.wikipedia.org/wiki/Rajanpur_District"),
]

build({"title": "Dajal ki Sair: Paharon ka Daman | داجل کی سیر: پہاڑوں کا دامن",
       "title_ur": "داجل کی سیر: پہاڑوں کا دامن", "thumb_ur": "داجل", "place": "Dajal, Pakistan"},
      ['29.56,70.38', 'داجل', 'PAK', 'راجن پور@29.10,70.33', 'ڈیرہ غازی خان@30.05,70.63', 'جام پور@29.64,70.60'],
      chapters, sources, 'dajal.json')
