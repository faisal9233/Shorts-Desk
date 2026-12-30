from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("پستے کے جنگل", "mystery", [
  ("سبز پہاڑیاں، اور ان پر دور دور تک پھیلے جنگلی پستے کے درخت۔", "सब्ज़ पहाड़ियाँ, और उन पर दूर दूर तक फैले जंगली पिस्ते के दरख़्त।", "wild pistachio trees scattered on rolling green hills, morning", 0, S),
  ("آج ہم چلیں گے قلعہ نو کی سیر پر۔", "आज हम चलेंगे क़िला-ए-नौ की सैर पर।", "aerial view of a small town among hills, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("قلعہ نو افغانستان کے شمال مغرب میں صوبہ بادغیس کا صدر مقام ہے، ترکمانستان کی طرف۔", "क़िला-ए-नौ अफ़ग़ानिस्तान के उत्तर पश्चिम में सूबा बादग़ीस का सदर मक़ाम है, तुर्कमानिस्तान की तरफ़।", "MAP", 0, {}),
  ("یہ ایک چھوٹا شہر ہے، اور اس کی آبادی کے پکے اعداد نہیں ملتے۔", "यह एक छोटा शहर है, और इसकी आबादी के पक्के अदद नहीं मिलते।", "small bazaar, people seen from behind", 1, {"hit": True}),
 ]),
 ("پستے", "upbeat", [
  ("بادغیس اپنے جنگلی پستے کے درختوں کے لیے مشہور ہے۔", "बादग़ीस अपने जंगली पिस्ते के दरख़्तों के लिए मशहूर है।", "ripe pistachio clusters on a branch, close-up", 0, {"hit": True}),
  ("پستے کے موسم میں دیہات کے لوگ جنگلوں سے پستہ چن کر لاتے ہیں۔", "पिस्ते के मौसम में देहात के लोग जंगलों से पिस्ता चुन कर लाते हैं।", "people picking nuts from trees seen from far behind", 1, {}),
 ]),
 ("خدا حافظ قلعہ نو", "emotional", [
  ("سبز پہاڑیاں، اور پستے کے جنگل۔", "सब्ज़ पहाड़ियाँ, और पिस्ते के जंगल।", "hills at sunset", 0, {}),
  ("یہ تھا قلعہ نو۔", "यह था क़िला-ए-नौ।", "small town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Qala i Naw (Badghis capital)", "https://en.wikipedia.org/wiki/Qala_i_Naw"),
 ("Wikipedia, Badghis Province (pistachio woodlands)", "https://en.wikipedia.org/wiki/Badghis_Province"),
]

build({"title": "Qala-e-Naw ki Sair: Piste ke Jangal | قلعہ نو کی سیر: پستے کے جنگل",
       "title_ur": "قلعہ نو کی سیر: پستے کے جنگل", "thumb_ur": "قلعہ نو", "place": "Qala i Naw, Afghanistan"},
      ['34.98,63.13', 'قلعہ نو', 'AFG', 'ہرات@34.35,62.20', 'میمنہ@35.93,64.77', 'چغچران@34.52,65.25'],
      chapters, sources, 'qalainaw.json')
