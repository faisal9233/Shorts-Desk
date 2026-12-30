from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("یونانی شہر کا پڑوسی", "mystery", [
  ("دریا کے کنارے پتھر کے ستون، یونانی تھیٹر کی سیڑھیاں، اور ایک بھولا ہوا شہر۔", "दरिया के किनारे पत्थर के सुतून, यूनानी थिएटर की सीढ़ियाँ, और एक भूला हुआ शहर।", "ancient greek column capitals lying in grass by a river", 0, S),
  ("یہ کھنڈر اسی صوبے میں ملے۔", "यह खंडहर इसी सूबे में मिले।", "river plain with low hills, morning", 0, {"hit": True}),
  ("آج ہم چلیں گے تالقان کی سیر پر۔", "आज हम चलेंगे तालक़ान की सैर पर।", "aerial view of a town in a green valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("تالقان افغانستان کے شمال مشرق میں صوبہ تخار کا صدر مقام ہے۔", "तालक़ान अफ़ग़ानिस्तान के उत्तर पूर्व में सूबा तख़ार का सदर मक़ाम है।", "MAP", 0, {}),
  ("آبادی کے پکے اعداد نہیں ملتے۔", "आबादी के पक्के अदद नहीं मिलते।", "town market, people seen from behind", 1, {}),
 ]),
 ("آئی خانم", "epic", [
  ("تخار میں، دریائے آمو اور کوکچہ کے سنگم پر، آئی خانم کا قدیم یونانی شہر ملا۔", "तख़ार में, दरिया-ए-आमू और कोकचा के संगम पर, आई ख़ानम का क़दीम यूनानी शहर मिला।", "MAP", 0, {"label": "Ai-Khanoum", "hit": True}),
  ("یہ سکندر کے بعد کے یونانی حکمرانوں کا شہر تھا، جس میں تھیٹر اور ورزش گاہ بھی تھی۔", "यह सिकंदर के बाद के यूनानी हुक्मरानों का शहर था, जिसमें थिएटर और वरज़िश गाह भी थी।", "ruins of a stone amphitheater on a hillside", 0, {}),
 ]),
 ("کھیت اور نمک", "upbeat", [
  ("تالقان کے آس پاس کھیتی ہوتی ہے، اور صوبے کے پہاڑوں میں نمک کی کانیں ہیں۔", "तालक़ान के आस पास खेती होती है, और सूबे के पहाड़ों में नमक की कानें हैं।", "green fields with poplar trees, farmers seen from a distance", 1, {"hit": True}),
 ]),
 ("خدا حافظ تالقان", "emotional", [
  ("سبز وادی، اور پاس ہی ایک بھولا ہوا یونانی شہر۔", "सब्ज़ वादी, और पास ही एक भूला हुआ यूनानी शहर।", "valley at sunset", 0, {}),
  ("یہ تھا تالقان۔", "यह था तालक़ान।", "town at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Taloqan (Takhar capital)", "https://en.wikipedia.org/wiki/Taloqan"),
 ("Wikipedia, Ai-Khanoum (Greek city in Takhar; theatre and gymnasium)", "https://en.wikipedia.org/wiki/Ai-Khanoum"),
 ("Wikipedia, Takhar Province (agriculture; salt mines)", "https://en.wikipedia.org/wiki/Takhar_Province"),
]

build({"title": "Taloqan ki Sair: Yunani Shehar ka Padosi | تالقان کی سیر: یونانی شہر کا پڑوسی",
       "title_ur": "تالقان کی سیر: یونانی شہر کا پڑوسی", "thumb_ur": "تالقان", "place": "Taloqan, Afghanistan"},
      ['36.73,69.54', 'تالقان', 'AFG', 'آئی خانم@37.17,69.41', 'قندوز@36.73,68.87', 'فیض آباد@37.12,70.58'],
      chapters, sources, 'taloqan.json')
