from make import build

S = {"speed": 0.88, "pause": 0.5}
chapters = [
 ("دو صوبوں کی سرحد", "mystery", [
  ("ایک سڑک ہے۔ اس کے ایک طرف پنجاب ہے، اور کچھ ہی آگے سندھ شروع ہو جاتا ہے۔", "एक सड़क है। इसके एक तरफ़ पंजाब है, और कुछ ही आगे सिंध शुरू हो जाता है।", "highway with a provincial border sign and fields on both sides, morning", 0, S),
  ("یہاں لوگ ایک ہی جملے میں پنجابی، سرائیکی اور سندھی کے لفظ ملا دیتے ہیں۔", "यहाँ लोग एक ही जुमले में पंजाबी, सराइकी और सिंधी के लफ़्ज़ मिला देते हैं।", "people seen from far chatting at a roadside tea stall, warm light", 1, {"hit": True}),
  ("اور اس شہر کا نام ایک ایسے نواب کے نام پر ہے، جو اپنی ریاست کا آخری حکمران تھا۔", "और इस शहर का नाम एक ऐसे नवाब के नाम पर है, जो अपनी रियासत का आख़िरी हुक्मरान था।", "old royal palace gate with guards seen from far, painting style", 1, {}),
  ("آج ہم چلیں گے صادق آباد کی سیر پر۔", "आज हम चलेंगे सादिक़ाबाद की सैर पर।", "aerial view of a town with factories and cotton fields, golden hour", 0, {"pause": 0.6}),
 ]),
 ("ایک نظر میں", "modern", [
  ("صادق آباد پنجاب کے ضلع رحیم یار خان کی ایک تحصیل اور شہر ہے۔", "सादिक़ाबाद पंजाब के ज़िले रहीम यार ख़ान की एक तहसील और शहर है।", "MAP", 0, {}),
  ("یہ پنجاب کا تقریباً آخری بڑا شہر ہے، اور اس کے بالکل پاس سندھ کی سرحد ہے۔", "यह पंजाब का तक़रीबन आख़िरी बड़ा शहर है, और इसके बिल्कुल पास सिंध की सरहद है।", "MAP", 0, {"label": "پنجاب · سندھ"}),
  ("اس کے مغرب میں دریائے سندھ ہے، اور جنوب مشرق کی طرف ریت کا علاقہ چولستان شروع ہوتا ہے۔", "इसके मग़रिब में दरियाए सिंध है, और जुनूब मशरिक़ की तरफ़ रेत का इलाक़ा चोलिस्तान शुरू होता है।", "MAP", 0, {}),
  ("سرحد کے اُس پار سندھ کے قصبے گھوٹکی اور ڈہرکی ہیں، جہاں بھی کھاد اور گیس کی صنعت ہے۔", "सरहद के उस पार सिंध के क़स्बे घोटकी और डहरकी हैं, जहाँ भी खाद और गैस की सनअत है।", "MAP", 0, {}),
  ("دو ہزار سترہ کی مردم شماری میں شہر کی آبادی تقریباً دو لاکھ اڑتیس ہزار تھی۔", "दो हज़ार सत्रह की मर्दुम शुमारी में शहर की आबादी तक़रीबन दो लाख अड़तीस हज़ार थी।", "busy town road with rickshaws and shops, people seen from far, afternoon", 1, {"stamp": "~238,000"}),
  ("اور دو ہزار تئیس میں پوری تحصیل کی آبادی تقریباً تیرہ لاکھ بیاسی ہزار تھی۔", "और दो हज़ार तेईस में पूरी तहसील की आबादी तक़रीबन तेरह लाख बयासी हज़ार थी।", "villages and fields with canals, aerial, morning", 0, {"stamp": "1,381,759"}),
  ("کراچی سے لاہور جانے والی قومی شاہراہ اور ریلوے لائن دونوں اسی علاقے سے گزرتی ہیں۔", "कराची से लाहौर जाने वाली क़ौमी शाहराह और रेलवे लाइन दोनों इसी इलाक़े से गुज़रती हैं।", "long trucks on a highway beside a railway track, sunset", 0, {}),
  ("اسی لیے یہاں ٹرکوں کے اڈے، ہوٹل اور ورکشاپس بہت ہیں، اور شہر رات کو بھی جاگتا رہتا ہے۔", "इसी लिए यहाँ ट्रकों के अड्डे, होटल और वर्कशॉप्स बहुत हैं, और शहर रात को भी जागता रहता है।", "roadside truck stop with colorful trucks and tea stalls at night, lights", 0, {}),
 ]),
 ("آخری نواب", "epic", [
  ("کبھی یہ پورا علاقہ ریاست بہاولپور کا حصہ تھا، جس پر عباسی نواب حکومت کرتے تھے۔", "कभी यह पूरा इलाक़ा रियासत बहावलपुर का हिस्सा था, जिस पर अब्बासी नवाब हुकूमत करते थे।", "MAP", 0, {"label": "ریاست بہاولپور"}),
  ("بہاولپور ریاست اٹھارہویں صدی میں قائم ہوئی، اور تقریباً دو سو سال تک قائم رہی۔", "बहावलपुर रियासत अठारहवीं सदी में क़ायम हुई, और तक़रीबन दो सौ साल तक क़ायम रही।", "old royal court painting with nobles seen from far, rich colors", 1, {}),
  ("اس ریاست کے بارہویں اور آخری نواب، صادق خان پنجم، نے انیس سو سات سے انیس سو پچپن تک حکومت کی۔", "इस रियासत के बारहवें और आख़िरी नवाब, सादिक़ ख़ान पंजुम, ने उन्नीस सौ सात से उन्नीस सौ पचपन तक हुकूमत की।", "grand white palace with domes and gardens, painting style, golden light", 0, {"stamp": "1907–1955", "hit": True}),
  ("انہی کے نام پر اس شہر کا نام صادق آباد رکھا گیا۔", "इन्हीं के नाम पर इस शहर का नाम सादिक़ाबाद रखा गया।", "town name board at an old gate, close up", 0, {"label": "صادق آباد"}),
  ("ایک ذریعے کے مطابق نئے شہر کا افتتاح انیس سو اڑتالیس میں ہوا، یعنی پاکستان بننے کے ایک سال بعد۔", "एक ज़रिये के मुताबिक़ नए शहर का इफ़्तिताह उन्नीस सौ अड़तालीस में हुआ, यानी पाकिस्तान बनने के एक साल बाद।", "newly built town with straight roads, sepia photograph look", 1, {"stamp": "1948"}),
  ("نواب صادق خان پنجم نے پاکستان بننے کے بعد اپنی ریاست کو پاکستان سے ملایا۔", "नवाब सादिक़ ख़ान पंजुम ने पाकिस्तान बनने के बाद अपनी रियासत को पाकिस्तान से मिलाया।", "green flag raised over an old palace, painting style", 0, {}),
  ("ان کا دور بہاولپور میں تعلیم، نہروں اور عمارتوں کی تعمیر کے لیے یاد کیا جاتا ہے۔", "उनका दौर बहावलपुर में तालीम, नहरों और इमारतों की तामीर के लिए याद किया जाता है।", "grand old college building with arches and lawns, morning light", 0, {}),
  ("پھر انیس سو پچپن میں ریاست بہاولپور ختم ہو کر مغربی پاکستان میں شامل ہو گئی۔", "फिर उन्नीस सौ पचपन में रियासत बहावलपुर ख़त्म हो कर मग़रिबी पाकिस्तान में शामिल हो गई।", "old map with state borders fading away, parchment", 0, {"stamp": "1955"}),
 ]),
 ("کھاد کا کارخانہ", "modern", [
  ("صادق آباد کے پاس گوٹھ ماچھی میں پاکستان کے سب سے بڑے کھاد کے کارخانوں میں سے ایک ہے۔", "सादिक़ाबाद के पास गोठ माछी में पाकिस्तान के सबसे बड़े खाद के कारख़ानों में से एक है।", "large fertilizer plant with towers and pipes, aerial, morning", 0, {"label": "گوٹھ ماچھی", "hit": True}),
  ("یہ فوجی فرٹیلائزر کمپنی کا پہلا یوریا کا کارخانہ تھا، جو انیس سو اناسی بیاسی کے دوران شروع ہوا۔", "यह फ़ौजी फ़र्टिलाइज़र कंपनी का पहला यूरिया का कारख़ाना था, जो उन्नीस सौ उनासी बयासी के दौरान शुरू हुआ।", "workers seen from far in helmets inside a chemical plant, daylight", 1, {"stamp": "1979–82"}),
  ("ایک رپورٹ کے مطابق آج یہاں سال میں تقریباً تیرہ لاکھ ٹن یوریا بنانے کی صلاحیت ہے۔", "एक रिपोर्ट के मुताबिक़ आज यहाँ साल में तक़रीबन तेरह लाख टन यूरिया बनाने की सलाहियत है।", "white urea granules pouring onto a conveyor, close up", 0, {"stamp": "~1.33M t/yr"}),
  ("اس کے لیے گیس سندھ کے ماڑی کے گیس فیلڈز سے آتی ہے۔", "इसके लिए गैस सिंध के माड़ी के गैस फ़ील्ड्ज़ से आती है।", "gas pipeline crossing a desert landscape, wide shot", 0, {}),
  ("یہی گیس کھاد بنانے کا اصل خام مال ہے۔ گیس سے پہلے امونیا بنتی ہے، اور پھر امونیا سے یوریا۔", "यही गैस खाद बनाने का असल ख़ाम माल है। गैस से पहले अमोनिया बनती है, और फिर अमोनिया से यूरिया।", "simple diagram style animation of gas to ammonia to urea, clean graphics", 0, {}),
  ("یہاں بننے والی کھاد ملک بھر کے کسانوں تک جاتی ہے، اور گندم اور کپاس کی فصل بڑھاتی ہے۔", "यहाँ बनने वाली खाद मुल्क भर के किसानों तक जाती है, और गेहूँ और कपास की फ़सल बढ़ाती है।", "farmer seen from behind spreading fertilizer in a green wheat field", 1, {}),
  ("کارخانے کے ساتھ ملازمین کے لیے ایک الگ کالونی، سکول اور ہسپتال بھی بنے ہیں۔", "कारख़ाने के साथ मुलाज़िमीन के लिए एक अलग कॉलोनी, स्कूल और हस्पताल भी बने हैं।", "neat residential colony with trees and a school building, morning", 0, {}),
 ]),
 ("بھونگ کی مسجد", "warm", [
  ("صادق آباد تحصیل میں ہی بھونگ کا گاؤں ہے، جہاں کی مسجد دنیا بھر میں مشہور ہے۔", "सादिक़ाबाद तहसील में ही भोंग का गाँव है, जहाँ की मस्जिद दुनिया भर में मशहूर है।", "richly decorated village mosque with colorful tiles and gold, golden hour", 0, {"label": "بھونگ"}),
  ("اس پر انیس سو بتیس سے انیس سو بیاسی تک، تقریباً پچاس سال کام ہوا۔", "इस पर उन्नीस सौ बत्तीस से उन्नीस सौ बयासी तक, तक़रीबन पचास साल काम हुआ।", "craftsmen's hands setting colored tiles, close up", 1, {"stamp": "1932–1982"}),
  ("انیس سو چھیاسی میں اسے آغا خان ایوارڈ ملا۔ اس کی پوری کہانی ہم رحیم یار خان کی قسط میں سنا چکے ہیں۔", "उन्नीस सौ छियासी में इसे आग़ा ख़ान अवॉर्ड मिला। इसकी पूरी कहानी हम रहीम यार ख़ान की क़िस्त में सुना चुके हैं।", "ornate mosque courtyard with marble and mirror work, afternoon", 0, {"stamp": "1986"}),
  ("صادق آباد آنے والے بہت سے لوگ بھونگ کی مسجد دیکھنے ضرور جاتے ہیں۔", "सादिक़ाबाद आने वाले बहुत से लोग भोंग की मस्जिद देखने ज़रूर जाते हैं।", "visitors seen from far at the gate of an ornate mosque, evening", 1, {}),
 ]),
 ("کپاس اور گنا", "festive", [
  ("صادق آباد کے آس پاس کے کھیتوں میں کپاس اور گنا بہت اگتا ہے۔", "सादिक़ाबाद के आस पास के खेतों में कपास और गन्ना बहुत उगता है।", "cotton field with white bolls and pickers seen from far, sunny", 1, {"hit": True}),
  ("گرمیوں میں یہاں بہت سخت گرمی پڑتی ہے، مگر نہری پانی سے کھیت سبز رہتے ہیں۔", "गर्मियों में यहाँ बहुत सख़्त गर्मी पड़ती है, मगर नहरी पानी से खेत सब्ज़ रहते हैं।", "canal water flowing into green fields under a hot sun", 0, {}),
  ("کپاس کی چنائی کے موسم میں عورتیں رنگ برنگے کپڑوں میں کھیتوں میں کام کرتی ہیں، اور کھیت سفید ہو جاتے ہیں۔", "कपास की चुनाई के मौसम में औरतें रंग बिरंगे कपड़ों में खेतों में काम करती हैं, और खेत सफ़ेद हो जाते हैं।", "women seen from far in colorful clothes picking cotton, golden light", 1, {}),
  ("رحیم یار خان ضلع میں چھ شوگر ملیں ہیں، اور ان کے لیے گنا ان کھیتوں سے بھی جاتا ہے۔", "रहीम यार ख़ान ज़िले में छह शुगर मिलें हैं, और इनके लिए गन्ना इन खेतों से भी जाता है।", "tractor trolleys loaded with sugarcane on a rural road, dust", 0, {}),
  ("یہاں کی منڈیوں میں کپاس کی گانٹھیں، گندم کی بوریاں اور سبزیاں بکتی ہیں۔", "यहाँ की मंडियों में कपास की गाँठें, गेहूँ की बोरियाँ और सब्ज़ियाँ बिकती हैं।", "market with cotton bales and grain sacks, traders seen from far", 1, {}),
  ("شام کو بازاروں میں سجّی، دال اور چائے کے ڈھابوں پر رونق ہوتی ہے۔", "शाम को बाज़ारों में सज्जी, दाल और चाय के ढाबों पर रौनक़ होती है।", "street food stall with roasting meat and tea at night, warm light", 0, {}),
 ]),
 ("خدا حافظ صادق آباد", "emotional", [
  ("ایک شہر جو ایک نواب کے نام پر بسا، جو دو صوبوں کو جوڑتا ہے، اور جہاں سے ملک بھر کے کھیتوں کو کھاد جاتی ہے۔", "एक शहर जो एक नवाब के नाम पर बसा, जो दो सूबों को जोड़ता है, और जहाँ से मुल्क भर के खेतों को खाद जाती है।", "highway at sunset with factory lights far away", 0, {}),
  ("یہ تھا صادق آباد۔", "यह था सादिक़ाबाद।", "cotton field at dusk with warm sky, slow push in", 0, {"pause": 0.6}),
  ("پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "फिर मिलेंगे, एक नए शहर की सैर पर। ख़ुदा हाफ़िज़।", "road through cotton fields at dawn, slow drone forward", 0, {"pause": 0.8}),
 ]),
]

sources = [
 ("Wikipedia, Sadiqabad, Punjab (2017: ~238,313; named after the last Nawab)", "https://en.wikipedia.org/wiki/Sadiqabad,_Punjab"),
 ("Wikipedia, Sadiqabad Tehsil", "https://en.wikipedia.org/wiki/Sadiqabad_Tehsil"),
 ("CityPopulation.de, Sadiqabad Tehsil (2023: 1,381,759)", "https://www.citypopulation.de/en/pakistan/punjab/admin/rahim_yar_khan/72602__sadiqabad"),
 ("Wikipedia, Sadeq Khan V, last Nawab of Bahawalpur (1907–1955)", "https://en.wikipedia.org/wiki/Sadeq_Mohammad_Khan_V"),
 ("Wikipedia, Bahawalpur (princely state)", "https://en.wikipedia.org/wiki/Bahawalpur_(princely_state)"),
 ("Wikipedia, Fauji Fertilizer Company", "https://en.wikipedia.org/wiki/Fauji_Fertilizer_Company"),
 ("Wikipedia, Machi Goth", "https://en.wikipedia.org/wiki/Machi_Goth"),
 ("Business Recorder, Goth Machhi design capacity (Mari gas)", "https://www.brecorder.com/news/3070383"),
 ("World Bank, Fauji Fertilizer project", "https://projects.worldbank.org/en/projects-operations/project-detail/P010106"),
 ("Wikipedia, Bhong Mosque", "https://en.wikipedia.org/wiki/Bhong_Mosque"),
 ("District Government Rahim Yar Khan, District industries", "https://rykhan.punjab.gov.pk/node/127"),
]

build({"title": "Sadiqabad ki Sair: Do Soobon ka Sangam | صادق آباد کی سیر: دو صوبوں کا سنگم",
       "title_ur": "صادق آباد کی سیر: دو صوبوں کا سنگم", "thumb_ur": "صادق آباد: آخری نواب کا شہر", "place": "Sadiqabad, Pakistan"},
      ['28.31,70.13', 'صادق آباد', 'PAK', 'رحیم یار خان@28.42,70.30', 'سکھر@27.70,68.86', 'بھونگ@28.36,69.91'],
      chapters, sources, 'sadiqabad.json')
