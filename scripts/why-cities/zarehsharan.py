from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پکتیکا کا مرکز", "mystery", [
  ("خشک پہاڑیوں کے بیچ ایک کھلا میدان، اور اس پر ایک چھوٹا شہر۔", "ख़ुश्क पहाड़ियों के बीच एक खुला मैदान, और उस पर एक छोटा शहर।", "dry hills around an open plain with a small town, morning", 0, S),
  ("آج ہم چلیں گے شرنہ کی سیر پر۔", "आज हम चलेंगे शरना की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("شرنہ، جسے زڑہ شرن بھی کہتے ہیں، افغانستان کے جنوب مشرق میں صوبہ پکتیکا کا صدر مقام ہے۔", "शरना, जिसे ज़ड़ा शरन भी कहते हैं, अफ़ग़ानिस्तान के दक्षिण पूर्व में सूबा पकतीका का सदर मक़ाम है।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("پہاڑی صوبہ", "upbeat", [
  ("پکتیکا کی مشرقی سرحد پاکستان سے ملتی ہے، اور اس کا بڑا حصہ پہاڑی اور خشک ہے۔", "पकतीका की मशरिक़ी सरहद पाकिस्तान से मिलती है, और इसका बड़ा हिस्सा पहाड़ी और ख़ुश्क है।", "MAP", 0, {"hit": True}),
  ("یہاں کے لوگ زیادہ تر کھیتی اور مویشی پال کر گزارا کرتے ہیں۔", "यहाँ के लोग ज़्यादातर खेती और मवेशी पाल कर गुज़ारा करते हैं।", "goats on a dry hillside, herder seen from far behind", 1, {}),
 ]),
 ("خدا حافظ شرنہ", "emotional", [
  ("خشک پہاڑیاں، اور ایک کھلا میدان۔", "ख़ुश्क पहाड़ियाँ, और एक खुला मैदान।", "hills at sunset", 0, {}),
  ("یہ تھا شرنہ۔", "यह था शरना।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Sharana (Paktika capital)", "https://en.wikipedia.org/wiki/Sharana"),
 ("Wikipedia, Paktika Province (border with Pakistan; livelihoods)", "https://en.wikipedia.org/wiki/Paktika_Province"),
]

build({"title": "Sharana ki Sair: Paktika ka Markaz | شرنہ کی سیر: پکتیکا کا مرکز",
       "title_ur": "شرنہ کی سیر: پکتیکا کا مرکز", "thumb_ur": "شرنہ", "place": "Zareh Sharan, Afghanistan"},
      ['33.14,68.79', 'شرنہ', 'AFG', 'غزنی@33.55,68.42', 'گردیز@33.60,69.22', 'وانا@32.30,69.57'],
      chapters, sources, 'zarehsharan.json')
