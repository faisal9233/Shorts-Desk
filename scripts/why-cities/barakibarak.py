from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("لوگر کی وادی", "mystery", [
  ("کابل کے جنوب میں ایک سبز وادی، اور اس کے بیچ دریائے لوگر۔", "काबुल के दक्षिण में एक सब्ज़ वादी, और उसके बीच दरिया-ए-लोगर।", "green farming valley with a river and poplar trees, morning", 0, S),
  ("آج ہم چلیں گے برکی برک کی سیر پر۔", "आज हम चलेंगे बरकी बरक की सैर पर।", "aerial view of villages in a green valley, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("برکی برک صوبہ لوگر کا ایک ضلع اور قصبہ ہے، کابل سے جنوب میں۔", "बरकी बरक सूबा लोगर का एक ज़िला और क़स्बा है, काबुल से दक्षिण में।", "MAP", 0, {}),
  ("یہ ایک چھوٹا قصبہ ہے، اور اس کے بارے میں بہت زیادہ معلومات نہیں ملتیں۔", "यह एक छोटा क़स्बा है, और इसके बारे में बहुत ज़्यादा मालूमात नहीं मिलतीं।", "village lane with mud walls, people seen from behind", 1, {"hit": True}),
 ]),
 ("تانبے کا پہاڑ", "epic", [
  ("اسی صوبے میں میس عینک ہے، جہاں تانبے کا بہت بڑا ذخیرہ ہے۔", "इसी सूबे में मेस ऐनक है, जहाँ ताँबे का बहुत बड़ा ज़ख़ीरा है।", "copper colored rocky hills", 0, {"label": "Mes Aynak", "hit": True}),
  ("اور وہیں ایک قدیم بدھ شہر کے کھنڈر بھی ملے، جو تقریباً دو ہزار سال پرانے ہیں۔", "और वहीं एक क़दीम बुद्ध शहर के खंडहर भी मिले, जो तक़रीबन दो हज़ार साल पुराने हैं।", "excavated ancient monastery walls and stupas", 0, {}),
 ]),
 ("خدا حافظ برکی برک", "emotional", [
  ("سبز وادی، اور پہاڑوں میں چھپا تانبا۔", "सब्ज़ वादी, और पहाड़ों में छुपा ताँबा।", "valley at sunset", 0, {}),
  ("یہ تھا برکی برک۔", "यह था बरकी बरक।", "villages at dusk, slow push in", 0, {"pause": 0.6}),
 ]),
]

sources = [
 ("Wikipedia, Baraki Barak District (Logar)", "https://en.wikipedia.org/wiki/Baraki_Barak_District"),
 ("Wikipedia, Logar Province (Logar River)", "https://en.wikipedia.org/wiki/Logar_Province"),
 ("Wikipedia, Mes Aynak (copper deposit; Buddhist city)", "https://en.wikipedia.org/wiki/Mes_Aynak"),
]

build({"title": "Baraki Barak ki Sair: Logar ki Wadi | برکی برک کی سیر: لوگر کی وادی",
       "title_ur": "برکی برک کی سیر: لوگر کی وادی", "thumb_ur": "برکی برک", "place": "Baraki Barak, Afghanistan"},
      ['33.97,68.97', 'برکی برک', 'AFG', 'کابل@34.53,69.17', 'پل علم@33.98,69.03', 'میس عینک@34.26,69.31'],
      chapters, sources, 'barakibarak.json')
