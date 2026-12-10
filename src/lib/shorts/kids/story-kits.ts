import type { CastId, Emotion, Gesture, Mark, Mood, MoveAction, Place, Sfx, StoryScene, TimeOfDay } from "./story-types";

/**
 * Hand-written Hindi story kits for the daily generator.
 *
 * Tokens: {H} is the hero's Hindi name and {S} the trial solver's. {H:m|f} picks the
 * masculine or feminine Hindi form for the hero, {S:m|f} for the solver.
 * Speaker "H" is the hero and "S" the solver. Every other speaker is a fixed character.
 */

export type RoleId = CastId | "H" | "S";
export type TemplateMove = { who: RoleId | "all"; action: MoveAction; to?: Mark };
export type TemplateLine = {
  sp: "narrator" | "tree" | RoleId;
  t: string;
  e: Emotion;
  g?: Gesture;
  mv?: TemplateMove[];
  sfx?: Sfx;
  look?: RoleId | "camera" | "tree";
  focus?: RoleId | "tree";
};
export type TemplateScene = {
  key: string;
  place: Place;
  time: TimeOfDay;
  mood: Mood;
  tree?: StoryScene["tree"];
  weather?: StoryScene["weather"];
  marks?: "formation" | "enter" | "hero";
  lines: TemplateLine[];
};

export type StoryKit = {
  id: string;
  theme: "friendship" | "kindness" | "honesty" | "science" | "magic" | "helping" | "islamic";
  heroes: CastId[];
  titleHi: string;
  titleEn: string;
  summaryEn: string;
  summaryHi: string;
  moralEn: string;
  moralHi: string;
  opening: TemplateScene[];
  finale: TemplateScene[];
};

export type Trial = { id: string; solvers: CastId[]; scene: TemplateScene };

const L = (sp: TemplateLine["sp"], t: string, e: Emotion, extra: Omit<TemplateLine, "sp" | "t" | "e"> = {}): TemplateLine => ({ sp, t, e, ...extra });
const N = (t: string, e: Emotion = "calm", extra: Omit<TemplateLine, "sp" | "t" | "e"> = {}) => L("narrator", t, e, extra);
const ENTER: TemplateMove[] = [{ who: "all", action: "walk", to: "formation" }];
const LEAVE: TemplateMove[] = [{ who: "all", action: "walk", to: "offRight" }];
const HOP_LEAVE: TemplateMove[] = [{ who: "all", action: "hop", to: "offRight" }];

export const KITS: StoryKit[] = [
  {
    id: "rainbow-hill",
    theme: "friendship",
    heroes: ["bunny", "lulu", "momo"],
    titleHi: "{H} और इंद्रधनुष की पहाड़ी",
    titleEn: "{EN} and the Rainbow Hill",
    summaryEn: "After the rain, {EN} and friends climb Rainbow Hill to learn how a rainbow is made, solving every problem on the way together.",
    summaryHi: "बारिश के बाद {H} और दोस्त इंद्रधनुष का राज़ जानने पहाड़ी पर जाते हैं।",
    moralEn: "Friends who are different are most beautiful together, like a rainbow.",
    moralHi: "अलग-अलग होकर भी साथ रहने में ही सबसे बड़ी ख़ूबसूरती है।",
    opening: [
      {
        key: "rain-morning",
        place: "garden",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("सुबह-सुबह हल्की बारिश हुई थी, और बगीचे की घास पर पानी की बूँदें मोतियों जैसी चमक रही थीं।"),
          N("{H} बाहर बैठ{H:ा|ी} आसमान को देख रह{H:ा|ी} {H:था|थी}।", "calm", { focus: "H" }),
          L("H", "दोस्तो, जल्दी आओ! देखो, आसमान में कितना सुंदर इंद्रधनुष निकला है!", "excited", { g: "point", mv: ENTER }),
          L("momo", "वाह! लाल, नारंगी, पीला, हरा, नीला... कितने सारे रंग!", "surprised"),
          L("lulu", "पर इंद्रधनुष बनता कैसे है? यह आता कहाँ से है?", "curious", { g: "think" }),
          L("pip", "मेरी दादी कहती हैं, कि पहाड़ी की चोटी से इंद्रधनुष सबसे सुंदर दिखता है।", "calm"),
          L("H", "तो चलो, हम सब मिलकर पहाड़ी पर चलते हैं, और इसका राज़ जानते हैं!", "proud", { g: "cheer" }),
        ],
      },
      {
        key: "pack",
        place: "garden",
        time: "morning",
        mood: "adventure",
        marks: "formation",
        lines: [
          N("{H} ने एक छोटा थैला लिया, और उसमें पानी और कुछ मीठे फल रख लिए।", "happy", { focus: "H" }),
          L("lulu", "सब साथ रहेंगे, और एक-दूसरे का ध्यान रखेंगे। ठीक है?", "calm", { look: "camera" }),
          L("pip", "बिल्कुल! दोस्ती का पहला नियम, कोई पीछे नहीं छूटेगा!", "happy", { g: "nod" }),
          N("सबने हाँ में सिर हिलाया, और दोस्तों की टोली ख़ुशी-ख़ुशी चल पड़ी।", "happy", { mv: HOP_LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "hilltop",
        place: "meadow",
        time: "day",
        mood: "magic",
        marks: "enter",
        lines: [
          N("आख़िरकार, सब दोस्त पहाड़ी की चोटी पर पहुँच गए।", "happy", { mv: ENTER }),
          N("सामने आसमान में, सात रंगों वाला बड़ा-सा इंद्रधनुष चमक रहा था।", "surprised", { sfx: "sparkle" }),
          L("H", "कितना सुंदर! पर अब बताओ, यह बनता कैसे है?", "curious", { look: "pip" }),
          L("pip", "जब सूरज की रोशनी बारिश की नन्ही बूँदों से होकर गुज़रती है, तो वह सात रंगों में बँट जाती है।", "calm", { g: "point" }),
          L("lulu", "यानी हर बूँद एक छोटे-से जादुई शीशे जैसी है!", "excited", { g: "clap" }),
          L("momo", "लाल, नारंगी, पीला, हरा, आसमानी, नीला, और बैंगनी! पूरे सात रंग!", "happy"),
        ],
      },
      {
        key: "together",
        place: "meadow",
        time: "evening",
        mood: "joy",
        marks: "formation",
        lines: [
          L("H", "इंद्रधनुष के रंग अलग-अलग हैं, पर साथ मिलकर कितने सुंदर लगते हैं।", "calm"),
          L("H", "बिल्कुल हमारी तरह! हम सब अलग हैं, पर साथ मिलकर सबसे अच्छे दोस्त हैं।", "happy", { g: "cheer" }),
          N("रास्ते में आई हर मुश्किल को, दोस्तों ने मिलकर आसान बना दिया था।", "proud"),
          N("तो बच्चो, आज हमने सीखा कि अलग-अलग होकर भी, साथ रहने में ही सबसे बड़ी ख़ूबसूरती है।", "happy", { look: "camera" }),
          N("अगली बार बारिश के बाद, आप भी आसमान में इंद्रधनुष ज़रूर ढूँढिएगा!", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "little-nest",
    theme: "kindness",
    heroes: ["bunny", "lulu", "momo"],
    titleHi: "{H} और नन्हा घोंसला",
    titleEn: "{EN} and the Little Nest",
    summaryEn: "{EN} finds a baby bird blown out of its nest and, with friends, carries it safely back to its mother.",
    summaryHi: "{H} को हवा से गिरा एक घोंसला मिलता है, और दोस्त मिलकर चूज़े को उसकी माँ तक पहुँचाते हैं।",
    moralEn: "Be kind to the small and the weak.",
    moralHi: "छोटे और कमज़ोर जीवों पर दया करना बहुत बड़ी बात है।",
    opening: [
      {
        key: "found-nest",
        place: "garden",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("एक सुबह, रात की तेज़ हवा के बाद, {H} बगीचे में टहल रह{H:ा|ी} {H:था|थी}।", "calm", { focus: "H" }),
          N("तभी उसे घास में एक छोटा-सा घोंसला दिखा, जिसमें एक नन्हा चूज़ा चीं-चीं कर रहा था।", "surprised"),
          L("H", "अरे! यह नन्हा चूज़ा तो अकेला है। इसकी माँ कहाँ है?", "worried", { g: "think" }),
          L("pip", "मैंने ऊपर से देखा था! इसकी माँ पहाड़ी वाले ऊँचे पेड़ पर इसे ढूँढ रही है।", "worried", { mv: [{ who: "pip", action: "fly", to: "centerRight" }], sfx: "whoosh" }),
          L("H", "हमें इसे सही-सलामत इसकी माँ तक पहुँचाना होगा।", "proud", { g: "nod" }),
          L("pip", "रास्ता लंबा है, पर मैं ऊपर से रास्ता दिखाता चलूँगा।", "calm"),
        ],
      },
      {
        key: "carry-nest",
        place: "garden",
        time: "morning",
        mood: "adventure",
        marks: "enter",
        lines: [
          N("तभी बाक़ी दोस्त भी वहाँ आ पहुँचे।", "happy", { mv: ENTER }),
          L("momo", "मैं घोंसले को बहुत संभालकर उठाऊँगा, ताकि चूज़े को झटका न लगे।", "calm", { g: "nod" }),
          L("lulu", "और मैं रास्ते में इसे पत्तों से छाया दूँगी।", "happy"),
          N("दोस्तों ने घोंसले को धीरे से उठाया, और ऊँचे पेड़ की ओर चल पड़े।", "proud", { mv: LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "mother-bird",
        place: "forest",
        time: "day",
        mood: "magic",
        marks: "enter",
        lines: [
          N("आख़िरकार, वे पहाड़ी वाले ऊँचे पेड़ के नीचे पहुँचे।", "calm", { mv: ENTER }),
          N("पेड़ की एक डाल पर, एक चिड़िया उदास बैठी थी।", "sad"),
          L("pip", "चिड़िया मौसी, देखिए! हम आपका बच्चा लाए हैं!", "excited", { mv: [{ who: "pip", action: "fly", to: "back" }], sfx: "whoosh" }),
          N("चिड़िया ख़ुशी से नीचे उड़ आई, और अपने चूज़े को प्यार से पंखों में छिपा लिया।", "happy", { sfx: "chime" }),
          L("pip", "चिड़िया मौसी कह रही हैं, आप सबका दिल से धन्यवाद!", "happy", { mv: [{ who: "pip", action: "fly", to: "centerRight" }] }),
        ],
      },
      {
        key: "kind-heart",
        place: "forest",
        time: "evening",
        mood: "joy",
        marks: "formation",
        lines: [
          L("H", "किसी की मदद करके कितना अच्छा लगता है, है ना?", "happy"),
          L("momo", "हाँ! आज का दिन सबसे अच्छा दिन है।", "happy", { g: "clap" }),
          N("उस शाम, पेड़ पर चिड़िया का मीठा गीत गूँजता रहा।", "calm", { sfx: "chime" }),
          N("तो बच्चो, आज हमने सीखा कि छोटे और कमज़ोर जीवों पर दया करना बहुत बड़ी बात है।", "proud", { look: "camera" }),
          N("अगर आपको कोई मुश्किल में दिखे, तो आप भी उसकी मदद ज़रूर करना।", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "golden-bell",
    theme: "honesty",
    heroes: ["bunny", "lulu", "pip"],
    titleHi: "{H} और सुनहरी घंटी",
    titleEn: "{EN} and the Golden Bell",
    summaryEn: "{EN} finds a precious golden bell and, instead of keeping it, travels with friends to return it to Grandma Tortoise.",
    summaryHi: "{H} को एक सुनहरी घंटी मिलती है, और वह उसे रखने की बजाय उसके मालिक को लौटाने निकलता है।",
    moralEn: "Honesty is the greatest treasure.",
    moralHi: "ईमानदारी ही सबसे बड़ा ख़ज़ाना है।",
    opening: [
      {
        key: "find-bell",
        place: "meadow",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("एक दिन, {H} को घास के मैदान में एक चमकती हुई सुनहरी घंटी मिली।", "surprised", { focus: "H", sfx: "chime" }),
          L("H", "कितनी सुंदर घंटी है! यह तो टन-टन बजती है!", "excited", { g: "jump" }),
          L("momo", "यह तो बहुत क़ीमती लगती है। तुम इसे अपने पास रख लो!", "excited", { mv: [{ who: "momo", action: "walk", to: "centerRight" }] }),
          N("{H} ने एक पल सोचा।", "calm", { focus: "H" }),
          L("H", "नहीं मोमो। यह मेरी नहीं है। जिसकी है, उसे बहुत चिंता हो रही होगी।", "calm", { g: "shake", look: "momo" }),
          L("lulu", "देखो, घंटी पर कुछ लिखा है... कछुआ दादी, झील के पार।", "curious", { mv: [{ who: "lulu", action: "hop", to: "centerLeft" }] }),
        ],
      },
      {
        key: "decide",
        place: "meadow",
        time: "morning",
        mood: "adventure",
        marks: "formation",
        lines: [
          L("H", "चलो, हम यह घंटी कछुआ दादी को लौटाने चलते हैं।", "proud", { g: "point" }),
          L("pip", "झील तो बहुत दूर है, पर साथ चलेंगे तो रास्ता छोटा लगेगा!", "happy"),
          L("momo", "तुम ठीक कहते हो। जो चीज़ हमारी नहीं, वह हमें नहीं रखनी चाहिए।", "calm", { g: "nod" }),
          N("और चारों दोस्त ईमानदारी के सफ़र पर निकल पड़े।", "happy", { mv: HOP_LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "grandma",
        place: "river",
        time: "day",
        mood: "gentle",
        marks: "enter",
        lines: [
          N("आख़िरकार, वे झील के किनारे कछुआ दादी के घर पहुँचे।", "calm", { mv: ENTER }),
          N("कछुआ दादी उदास बैठी थीं, क्योंकि उनकी प्यारी घंटी खो गई थी।", "sad"),
          L("H", "दादी, क्या यह आपकी घंटी है? यह हमें मैदान में मिली।", "calm", { g: "bow" }),
          N("दादी की आँखों में ख़ुशी के आँसू आ गए। यह घंटी उन्हें उनके दादा ने दी थी।", "happy", { sfx: "chime" }),
          N("दादी ने प्यार से कहा, तुम सब बहुत ईमानदार बच्चे हो। सच्चाई सोने से भी ज़्यादा क़ीमती है।", "happy"),
        ],
      },
      {
        key: "honest",
        place: "river",
        time: "evening",
        mood: "joy",
        marks: "formation",
        lines: [
          N("दादी ने सबको मीठे बेर खिलाए, और ढेर सारी कहानियाँ सुनाईं।", "happy", { sfx: "crunch" }),
          L("momo", "अच्छा हुआ हमने घंटी नहीं रखी। दादी की मुस्कान घंटी से भी ज़्यादा सुंदर है।", "happy"),
          L("H", "हाँ! सच बोलने और सही काम करने से दिल हल्का रहता है।", "proud", { g: "nod" }),
          N("तो बच्चो, आज हमने सीखा कि जो चीज़ हमारी नहीं है, उसे उसके मालिक को लौटा देना चाहिए।", "proud", { look: "camera" }),
          N("याद रखना, ईमानदारी ही सबसे बड़ा ख़ज़ाना है।", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "sunflower-seeds",
    theme: "science",
    heroes: ["bunny", "momo", "pip"],
    titleHi: "{H} और सूरजमुखी के बीज",
    titleEn: "{EN} and the Sunflower Seeds",
    summaryEn: "{EN} wants to grow sunflowers and learns that seeds need soil, water, and sunlight, fetching fresh water from a far spring.",
    summaryHi: "{H} सूरजमुखी उगाना चाहता है, और सीखता है कि बीज को मिट्टी, पानी और धूप चाहिए।",
    moralEn: "Hard work and patience help good things grow.",
    moralHi: "मेहनत और धैर्य से ही सुंदर चीज़ें बढ़ती हैं।",
    opening: [
      {
        key: "seeds",
        place: "garden",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("{H} के पास सूरजमुखी के कुछ छोटे-छोटे बीज थे।", "calm", { focus: "H" }),
          L("H", "मैं इन बीजों से बड़े-बड़े पीले फूल उगाना चाहत{H:ा|ी} हूँ। पर कैसे?", "curious", { g: "think" }),
          L("lulu", "बीज को उगने के लिए तीन चीज़ें चाहिए: अच्छी मिट्टी, पानी, और धूप।", "calm", { mv: [{ who: "lulu", action: "hop", to: "centerLeft" }] }),
          L("momo", "मिट्टी तो यहाँ है। पर बगीचे का कुआँ सूखा है। साफ़ पानी कहाँ से लाएँ?", "worried", { mv: [{ who: "momo", action: "walk", to: "centerRight" }] }),
          L("pip", "पहाड़ी के पीछे एक मीठे पानी का झरना है! मैंने उड़ते हुए देखा है।", "excited", { mv: [{ who: "pip", action: "fly", to: "right" }], sfx: "whoosh" }),
        ],
      },
      {
        key: "plant",
        place: "garden",
        time: "morning",
        mood: "adventure",
        marks: "formation",
        lines: [
          L("H", "तो पहले बीज बोते हैं, फिर झरने से पानी लाने चलते हैं!", "proud", { g: "cheer" }),
          N("दोस्तों ने मिट्टी में छोटे-छोटे गड्ढे बनाए, और हर गड्ढे में एक बीज रख दिया।", "calm", { sfx: "rustle" }),
          L("lulu", "बीज के ऊपर हल्की मिट्टी डालो, ताकि वह आराम से सो सके।", "happy"),
          N("फिर वे ख़ाली टोकरी और पत्तों के कटोरे लेकर, पानी की खोज में चल पड़े।", "happy", { mv: LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "sprouts",
        place: "garden",
        time: "day",
        mood: "magic",
        marks: "enter",
        lines: [
          N("झरने से पानी लाकर, दोस्तों ने बीजों को अच्छी तरह सींचा।", "calm", { mv: ENTER, sfx: "splash" }),
          N("हर दिन वे पानी देते, और सूरज की धूप मिट्टी को गर्म रखती।", "calm"),
          N("कुछ दिनों बाद, मिट्टी से नन्हे हरे अंकुर बाहर झाँकने लगे!", "surprised", { sfx: "chime" }),
          L("lulu", "देखो! बीज के अंदर एक नन्हा पौधा सोया हुआ था, जो अब जाग गया है!", "excited", { g: "point" }),
          N("धीरे-धीरे पौधे बड़े हुए, और उन पर बड़े-बड़े पीले सूरजमुखी खिल उठे।", "happy", { sfx: "sparkle" }),
        ],
      },
      {
        key: "bloom",
        place: "garden",
        time: "evening",
        mood: "joy",
        marks: "formation",
        lines: [
          L("H", "सूरजमुखी तो सच में सूरज की तरफ़ मुँह करके खड़े हैं!", "surprised", { g: "point" }),
          L("pip", "हाँ! ये फूल धूप की ओर मुड़ते हैं, इसीलिए इनका नाम सूरजमुखी है।", "calm"),
          L("momo", "और हमारी मेहनत से ही ये इतने सुंदर बने हैं।", "proud", { g: "nod" }),
          N("तो बच्चो, आज हमने सीखा कि पौधों को बढ़ने के लिए मिट्टी, पानी और धूप चाहिए, और साथ में धैर्य भी।", "proud", { look: "camera" }),
          N("आप भी एक बीज बोकर देखिए, और रोज़ उसे पानी दीजिए!", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "moon-flower",
    theme: "magic",
    heroes: ["bunny", "lulu", "momo"],
    titleHi: "{H} और चाँद का फूल",
    titleEn: "{EN} and the Moon Flower",
    summaryEn: "The fireflies' light has gone out. {EN} and friends brave the dark magical forest to revive the Moon Flower and bring the light back.",
    summaryHi: "जुगनुओं की रोशनी चली गई है। {H} और दोस्त चाँद के फूल को फिर से खिलाने निकलते हैं।",
    moralEn: "Courage and friendship chase away every darkness.",
    moralHi: "हिम्मत और दोस्ती से हर अँधेरा दूर हो जाता है।",
    opening: [
      {
        key: "dark-forest",
        place: "forest",
        time: "evening",
        mood: "magic",
        marks: "formation",
        lines: [
          N("जादुई जंगल में हर रात जुगनू टिमटिमाते थे, और पूरा जंगल रोशनी से भर जाता था।", "calm"),
          N("पर आज रात जंगल में अँधेरा था। एक भी जुगनू नहीं चमक रहा था।", "worried"),
          L("H", "अरे! जुगनुओं की रोशनी कहाँ चली गई?", "worried", { g: "think" }),
          L("pip", "जुगनुओं के राजा ने बताया, कि उनका चाँद का फूल मुरझा गया है। उसी से उन्हें रोशनी मिलती है।", "sad"),
          L("lulu", "चाँद का फूल फिर से खिल सकता है, अगर उसे चमकती झील का पानी मिले!", "curious", { g: "point" }),
        ],
      },
      {
        key: "brave",
        place: "forest",
        time: "evening",
        mood: "adventure",
        marks: "formation",
        lines: [
          L("H", "तो हम चमकती झील से पानी लाएँगे, और जंगल की रोशनी वापस लाएँगे!", "proud", { g: "cheer" }),
          L("momo", "अँधेरे में डर तो लगेगा, पर हम साथ रहेंगे।", "calm", { g: "nod" }),
          L("pip", "और जो भी डरे, वह गाना गाए! गाने से डर भाग जाता है।", "happy"),
          N("दोस्तों ने एक-दूसरे का हाथ पकड़ा, और जादुई रास्ते पर चल पड़े।", "proud", { mv: LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "bloom-light",
        place: "magic_tree",
        time: "night",
        mood: "magic",
        tree: "reviving",
        marks: "enter",
        lines: [
          N("आख़िरकार, वे उस जगह पहुँचे जहाँ चाँद का फूल मुरझाया पड़ा था।", "calm", { mv: ENTER, focus: "tree" }),
          N("{H} ने चमकती झील का पानी धीरे से फूल की जड़ों में डाला।", "calm", { focus: "H", sfx: "splash" }),
          N("पहले एक पत्ती चमकी, फिर दूसरी... और फिर पूरा फूल चाँदी जैसी रोशनी से खिल उठा!", "surprised", { focus: "tree", sfx: "sparkle" }),
          L("lulu", "देखो! जुगनू वापस आ रहे हैं!", "excited", { g: "point" }),
          N("हज़ारों जुगनू फूल के चारों ओर नाचने लगे, और जंगल फिर से जगमगा उठा।", "happy", { sfx: "chime" }),
        ],
      },
      {
        key: "starry",
        place: "meadow",
        time: "night",
        mood: "night",
        marks: "formation",
        lines: [
          L("pip", "जुगनुओं के राजा कह रहे हैं, आप सबका बहुत-बहुत शुक्रिया!", "happy"),
          L("H", "जब हम साथ थे, तो अँधेरा भी डरावना नहीं लगा।", "calm"),
          N("उस रात, दोस्त तारों और जुगनुओं के नीचे बैठकर गाने गाते रहे।", "happy", { mv: [{ who: "all", action: "sit" }] }),
          N("तो बच्चो, आज हमने सीखा कि हिम्मत और दोस्ती से हर अँधेरा दूर हो जाता है।", "proud", { look: "camera" }),
          N("शुभ रात्रि, और मीठे सपने!", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "ant-home",
    theme: "helping",
    heroes: ["bunny", "lulu", "pip"],
    titleHi: "{H} और चींटियों का घर",
    titleEn: "{EN} and the Ants' Home",
    summaryEn: "Rain has washed away the ants' home. {EN} and friends gather dry straw and grain and learn how ants work together.",
    summaryHi: "बारिश में चींटियों का घर टूट जाता है, और {H} और दोस्त उनकी मदद करते हैं।",
    moralEn: "Helping together makes every problem easier.",
    moralHi: "मिलकर मदद करने से हर मुश्किल आसान हो जाती है।",
    opening: [
      {
        key: "broken-home",
        place: "garden",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("रात की बारिश के बाद, {H} बगीचे में घूम रह{H:ा|ी} {H:था|थी}।", "calm", { focus: "H" }),
          N("तभी उसने देखा, कि चींटियों का घर पानी से टूट गया है, और नन्ही चींटियाँ परेशान दौड़ रही हैं।", "worried"),
          L("H", "बेचारी चींटियाँ! इनका सारा अनाज बिखर गया है।", "sad"),
          L("momo", "चींटियाँ बहुत छोटी हैं, पर बहुत मेहनती होती हैं। हमें इनकी मदद करनी चाहिए।", "calm", { mv: [{ who: "momo", action: "walk", to: "centerRight" }] }),
          L("lulu", "रानी चींटी कह रही है, कि नया घर बनाने के लिए सूखे तिनके और अनाज के दाने चाहिए।", "curious", { mv: [{ who: "lulu", action: "hop", to: "centerLeft" }] }),
        ],
      },
      {
        key: "plan",
        place: "garden",
        time: "morning",
        mood: "adventure",
        marks: "formation",
        lines: [
          L("H", "तो चलो, हम सूखे तिनके और अनाज के दाने इकट्ठा करने चलते हैं!", "proud", { g: "cheer" }),
          L("pip", "मैं ऊपर से देख लूँगा कि सूखे तिनके कहाँ मिलेंगे!", "excited", { mv: [{ who: "pip", action: "fly", to: "back" }] }),
          L("momo", "और मैं भारी गट्ठर उठा लूँगा।", "proud", { g: "nod" }),
          N("और दोस्त मदद की खोज में चल पड़े।", "happy", { mv: LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "rebuild",
        place: "garden",
        time: "day",
        mood: "joy",
        marks: "enter",
        lines: [
          N("दोस्त ढेर सारे सूखे तिनके और अनाज के दाने लेकर लौटे।", "happy", { mv: ENTER, sfx: "rustle" }),
          N("चींटियों ने एक लंबी कतार बनाई, और हर चींटी एक-एक दाना उठाकर नए घर में ले जाने लगी।", "calm"),
          L("lulu", "देखो! चींटियाँ अपने वज़न से कई गुना भारी दाना उठा लेती हैं!", "surprised", { g: "point" }),
          L("momo", "और कोई भी अकेला काम नहीं करता। सब मिलकर करते हैं।", "calm", { g: "nod" }),
          N("शाम तक, चींटियों का नया घर बनकर तैयार हो गया।", "proud", { sfx: "chime" }),
        ],
      },
      {
        key: "lesson",
        place: "garden",
        time: "evening",
        mood: "gentle",
        marks: "formation",
        lines: [
          N("रानी चींटी ने सबको धन्यवाद कहा, और बताया कि चींटियाँ सर्दियों के लिए अनाज बचाकर रखती हैं।", "calm"),
          L("H", "छोटी-छोटी चींटियों से भी हम कितना कुछ सीख सकते हैं!", "happy"),
          L("pip", "मेहनत, एकता, और आने वाले कल की तैयारी!", "proud", { g: "cheer" }),
          N("तो बच्चो, आज हमने सीखा कि दूसरों की मदद करना, और मिलकर काम करना, हर मुश्किल को आसान बना देता है।", "proud", { look: "camera" }),
          N("आप भी अपने घर के किसी काम में मदद ज़रूर करना!", "happy", { look: "camera" }),
        ],
      },
    ],
  },
  {
    id: "basket-of-thanks",
    theme: "islamic",
    heroes: ["bunny", "momo", "lulu"],
    titleHi: "{H} और शुक्र की टोकरी",
    titleEn: "{EN} and the Basket of Thanks",
    summaryEn: "{EN} picks a basket of fruit, remembers to thank Allah, and travels with friends to share it with lonely Grandpa Owl.",
    summaryHi: "{H} अल्लाह का शुक्र अदा करता है, और फलों की टोकरी अकेले उल्लू दादा के साथ बाँटने निकलता है।",
    moralEn: "Be thankful to Allah for His blessings, and share them with others.",
    moralHi: "अल्लाह की नेमतों का शुक्र अदा करो, और उन्हें दूसरों के साथ बाँटो।",
    opening: [
      {
        key: "harvest",
        place: "garden",
        time: "morning",
        mood: "gentle",
        marks: "hero",
        lines: [
          N("एक सुबह, {H} ने अपने बगीचे के पेड़ से मीठे-मीठे फल तोड़े।", "happy", { focus: "H", sfx: "rustle" }),
          L("H", "बिस्मिल्लाह! आज तो पूरी टोकरी भर गई!", "happy", { g: "cheer" }),
          L("momo", "इतने सारे फल! अल्लाह ने हमें कितनी नेमतें दी हैं।", "surprised", { mv: [{ who: "momo", action: "walk", to: "centerRight" }] }),
          L("H", "अलहम्दुलिल्लाह! सच में, हमें शुक्र अदा करना चाहिए।", "calm", { g: "nod" }),
          L("lulu", "मेरी अम्मी कहती हैं, कि शुक्र का सबसे अच्छा तरीक़ा है, अपनी चीज़ें दूसरों के साथ बाँटना।", "calm", { mv: [{ who: "lulu", action: "hop", to: "centerLeft" }] }),
        ],
      },
      {
        key: "share-plan",
        place: "garden",
        time: "morning",
        mood: "adventure",
        marks: "formation",
        lines: [
          L("pip", "पहाड़ी के उस पार बूढ़े उल्लू दादा अकेले रहते हैं। उनके पास कोई फल नहीं है।", "sad", { mv: [{ who: "pip", action: "fly", to: "centerRight" }] }),
          L("H", "तो चलो, हम यह टोकरी उल्लू दादा को देकर आते हैं!", "proud", { g: "point" }),
          L("momo", "टोकरी मैं उठाऊँगा। अच्छे काम में देर नहीं करनी चाहिए।", "proud"),
          N("दोस्तों ने टोकरी उठाई, और नेकी के सफ़र पर चल पड़े।", "happy", { mv: LEAVE }),
        ],
      },
    ],
    finale: [
      {
        key: "owl",
        place: "forest",
        time: "evening",
        mood: "gentle",
        marks: "enter",
        lines: [
          N("शाम होते-होते, वे उल्लू दादा के पेड़ के नीचे पहुँच गए।", "calm", { mv: ENTER }),
          L("H", "अस्सलामु अलैकुम, उल्लू दादा! हम आपके लिए फल लाए हैं।", "happy", { g: "wave" }),
          N("उल्लू दादा ने मुस्कुराकर जवाब दिया, वअलैकुम अस्सलाम, मेरे प्यारे बच्चो!", "happy"),
          N("उन्होंने कहा, जो दूसरों के साथ बाँटता है, अल्लाह उसकी नेमतों में बरकत देता है।", "calm"),
          L("momo", "हमने फल दिए, पर हमें तो और भी ज़्यादा ख़ुशी मिल गई!", "happy", { g: "clap" }),
        ],
      },
      {
        key: "stars",
        place: "meadow",
        time: "night",
        mood: "night",
        marks: "enter",
        lines: [
          N("रात को घर लौटते हुए, सबने आसमान के चमकते तारों को देखा।", "calm", { mv: ENTER }),
          L("H", "इतने सुंदर तारे, ठंडी हवा, और प्यारे दोस्त। अलहम्दुलिल्लाह!", "calm"),
          L("lulu", "हर अच्छी चीज़ के लिए शुक्र अदा करना, और बाँटना, यही आज की सबसे अच्छी सीख है।", "calm"),
          N("तो बच्चो, आज हमने सीखा कि अल्लाह की दी हुई नेमतों का शुक्र अदा करें, और उन्हें दूसरों के साथ बाँटें।", "proud", { look: "camera" }),
          N("खाने से पहले बिस्मिल्लाह, और खाने के बाद अलहम्दुलिल्लाह कहना मत भूलिएगा!", "happy", { look: "camera" }),
        ],
      },
    ],
  },
];

export const TRIALS: Trial[] = [
  {
    id: "log-bridge",
    solvers: ["momo"],
    scene: {
      key: "log-bridge",
      place: "river",
      time: "day",
      mood: "tense",
      marks: "enter",
      lines: [
        N("रास्ते में एक चौड़ी नदी आ गई। उस पर कोई पुल नहीं था।", "worried", { mv: ENTER }),
        L("H", "अब हम उस पार कैसे जाएँगे? पानी तो गहरा है।", "worried", { g: "think" }),
        L("S", "वह देखो, किनारे पर एक मज़बूत लकड़ी का लट्ठा पड़ा है!", "curious", { g: "point" }),
        N("{S} ने पूरी ताक़त लगाकर लट्ठा उठाया, और उसे नदी के ऊपर रख दिया।", "proud", { focus: "S", sfx: "splash" }),
        L("S", "लो, हमारा अपना छोटा-सा पुल तैयार है!", "proud", { g: "cheer" }),
        L("lulu", "धीरे-धीरे चलना, और नीचे पानी को मत देखना!", "calm"),
        N("सबने एक-एक करके, संभलकर पुल पार किया।", "happy", { mv: HOP_LEAVE }),
      ],
    },
  },
  {
    id: "lost-path",
    solvers: ["pip"],
    scene: {
      key: "lost-path",
      place: "forest",
      time: "day",
      mood: "tense",
      marks: "enter",
      lines: [
        N("जंगल घना होता गया, और रास्ते कई तरफ़ बँट गए।", "curious", { mv: ENTER }),
        L("H", "हम तो भटक गए हैं। अब किधर जाएँ?", "worried"),
        L("S", "रुको! मैं ऊपर उड़कर देखता हूँ।", "proud", { mv: [{ who: "S", action: "fly", to: "back" }], sfx: "whoosh" }),
        N("{S} पेड़ों के ऊपर ऊँचा उड़ा, और दूर-दूर तक देखा।", "calm", { focus: "S" }),
        L("S", "मुझे रास्ता दिख गया! दाईं ओर, बड़े पत्थर के पास से!", "excited", { mv: [{ who: "S", action: "fly", to: "center" }] }),
        L("momo", "शाबाश! ऊपर से सब कुछ कितना साफ़ दिखता है।", "happy", { g: "clap" }),
        N("सबने {S} के पीछे-पीछे चलकर, सही रास्ता पकड़ लिया।", "happy", { mv: LEAVE }),
      ],
    },
  },
  {
    id: "leaf-umbrellas",
    solvers: ["lulu", "bunny"],
    scene: {
      key: "leaf-umbrellas",
      place: "forest",
      time: "day",
      mood: "tense",
      weather: "rain",
      marks: "formation",
      lines: [
        N("अचानक आसमान में काले बादल छा गए, और ज़ोर से बारिश होने लगी।", "scared", { sfx: "thunder" }),
        L("H", "अरे! हम तो पूरे भीग जाएँगे!", "scared"),
        L("S", "चिंता मत करो! ये बड़े-बड़े पत्ते छाते का काम करेंगे।", "calm", { g: "point" }),
        N("{S} ने सबको एक-एक बड़ा पत्ता दिया, और सब उनके नीचे छिप गए।", "calm", { focus: "S", sfx: "rain" }),
        N("थोड़ी देर में बारिश रुक गई, और पत्तों से टप-टप बूँदें गिरने लगीं।", "happy"),
        L("S", "देखा? थोड़ी समझदारी से हर मुश्किल हल हो जाती है!", "proud", { g: "nod" }),
        L("pip", "और मेरे पंख भी सूखे रह गए!", "happy", { g: "cheer" }),
      ],
    },
  },
  {
    id: "counting-stones",
    solvers: ["lulu", "bunny"],
    scene: {
      key: "counting-stones",
      place: "river",
      time: "day",
      mood: "adventure",
      marks: "enter",
      lines: [
        N("आगे एक छोटी धारा थी, जिसके पानी के बीच गोल-गोल पत्थर रखे थे।", "curious", { mv: ENTER }),
        L("S", "अगर हम पत्थर गिनते हुए कूदें, तो कोई नहीं गिरेगा!", "excited", { g: "point" }),
        L("S", "चलो, मेरे साथ गिनो! एक, दो, तीन, चार, पाँच!", "happy", { mv: [{ who: "S", action: "hop", to: "right" }], sfx: "splash" }),
        N("सबने मिलकर गिना: छह, सात, आठ, नौ, और दस!", "excited", { mv: [{ who: "all", action: "hop", to: "formation" }], sfx: "splash" }),
        L("H", "वाह! दस पत्थर, और हम सब उस पार!", "excited", { g: "cheer" }),
        L("momo", "गिनती आती हो, तो रास्ता भी खेल बन जाता है!", "happy"),
        N("गिनती के इस खेल से, मुश्किल रास्ता भी मज़ेदार बन गया।", "happy", { mv: LEAVE }),
      ],
    },
  },
  {
    id: "windy-meadow",
    solvers: ["momo"],
    scene: {
      key: "windy-meadow",
      place: "meadow",
      time: "day",
      mood: "tense",
      marks: "formation",
      lines: [
        N("खुले मैदान में अचानक बहुत तेज़ हवा चलने लगी।", "worried", { sfx: "whoosh" }),
        L("pip", "बचाओ! हवा मुझे उड़ा ले जा रही है!", "scared", { mv: [{ who: "pip", action: "fly", to: "right" }] }),
        L("S", "घबराओ मत, पिप! मैं आ रहा हूँ!", "proud", { mv: [{ who: "S", action: "run", to: "centerRight" }] }),
        N("{S} ने पिप को अपने मज़बूत पंजों में धीरे से थाम लिया।", "calm", { focus: "S", mv: [{ who: "pip", action: "fly", to: "center" }] }),
        L("pip", "धन्यवाद! तुम सच्चे दोस्त हो।", "happy", { look: "S" }),
        L("H", "चलो, सब एक-दूसरे के पास रहकर चलते हैं, ताकि कोई न उड़े।", "calm", { g: "nod" }),
        N("हवा धीमी हुई, और दोस्त कंधे से कंधा मिलाकर आगे बढ़े।", "happy", { mv: LEAVE }),
      ],
    },
  },
  {
    id: "hollow-log",
    solvers: ["bunny", "lulu"],
    scene: {
      key: "hollow-log",
      place: "forest",
      time: "day",
      mood: "adventure",
      marks: "enter",
      lines: [
        N("रास्ते में एक बड़ा-सा पेड़ गिरा पड़ा था, जिसने पूरा रास्ता रोक दिया था।", "worried", { mv: ENTER, sfx: "rustle" }),
        L("H", "यह तो बहुत बड़ा है। इसे कोई नहीं हटा सकता।", "worried"),
        L("S", "देखो, इसके तने में एक खोखली सुरंग है! मैं छोट{S:ा|ी} हूँ, मैं अंदर जाकर देखत{S:ा|ी} हूँ।", "curious", { g: "point" }),
        N("{S} फुदककर सुरंग में {S:गया|गई}, और थोड़ी देर बाद दूसरी तरफ़ से आवाज़ आई।", "curious", { mv: [{ who: "S", action: "hop", to: "offRight" }] }),
        L("S", "सुरंग उस पार निकलती है! सब आ जाओ!", "excited"),
        L("momo", "मैं थोड़ा मोटा हूँ, पर कोशिश ज़रूर करूँगा!", "happy", { g: "nod" }),
        N("एक-एक करके, सब सुरंग से होकर निकल गए, और हँसते हुए आगे बढ़े।", "happy", { mv: HOP_LEAVE }),
      ],
    },
  },
  {
    id: "firefly-cave",
    solvers: ["pip"],
    scene: {
      key: "firefly-cave",
      place: "forest",
      time: "evening",
      mood: "tense",
      marks: "enter",
      lines: [
        N("आगे एक अँधेरी गुफ़ा थी। रास्ता उसी के अंदर से जाता था।", "worried", { mv: ENTER }),
        L("H", "गुफ़ा में तो बहुत अँधेरा है। मुझे थोड़ा डर लग रहा है।", "scared"),
        L("S", "डरो मत! मैं अपने जुगनू दोस्तों को बुलाता हूँ।", "calm", { mv: [{ who: "S", action: "fly", to: "back" }], sfx: "whoosh" }),
        N("थोड़ी ही देर में ढेर सारे जुगनू आ गए, और गुफ़ा में टिमटिमाती रोशनी फैल गई।", "surprised", { sfx: "chime" }),
        L("H", "अब तो गुफ़ा भी सुंदर लग रही है!", "happy", { g: "clap" }),
        L("lulu", "दोस्त साथ हों, तो अँधेरा भी उजाला लगता है।", "calm"),
        N("जुगनुओं की रोशनी में, सब आराम से गुफ़ा पार कर गए।", "happy", { mv: LEAVE }),
      ],
    },
  },
  {
    id: "share-berries",
    solvers: ["momo", "bunny", "lulu", "pip"],
    scene: {
      key: "share-berries",
      place: "meadow",
      time: "day",
      mood: "gentle",
      marks: "enter",
      lines: [
        N("चलते-चलते सबको भूख लगी, तो वे एक पेड़ की छाँव में बैठ गए।", "calm", { mv: [...ENTER, { who: "all", action: "sit" }] }),
        L("S", "मेरे पास थोड़े-से बेर हैं। आओ, हम सब मिलकर खाते हैं।", "happy"),
        L("H", "पर बेर तो कम हैं। तुम्हें {S:भूखा|भूखी} रहना पड़ेगा।", "worried", { look: "S" }),
        L("S", "बाँटकर खाने से थोड़ा भी बहुत हो जाता है!", "calm", { g: "nod" }),
        N("सबने एक-एक बेर खाया, और हँसते-बात करते थकान भूल गए।", "happy", { sfx: "crunch" }),
        L("momo", "दोस्तों के साथ खाया हुआ बेर, सबसे मीठा बेर होता है!", "happy"),
        N("फिर सब ताज़ा होकर, अपने सफ़र पर आगे बढ़ चले।", "happy", { mv: LEAVE }),
      ],
    },
  },
];
