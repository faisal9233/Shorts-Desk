"""Builds src/lib/studio/lessons.json from the written lesson files in content/lessons/*.txt.

Format, one topic per block:

  #27
  @ Faisal: Today let's meet the letter A!          (optional intro lines; who = Faisal, Friend or Narrator)
  > Narrator: Once upon a time...                   (optional story lines, in order)
  - A / Apple | An apple is red and crunchy.        (an item: card / optional sub line | a fact; repeat = card)
  - Ant | Ants are tiny and they work together. | Ant, ant, ant!   (optional third part: what children repeat)
  ! Remember: be kind to everyone.                  (optional moral)
  ~ First song line                                 (song lines, 2 to 6)
  ? Which one is a fruit? | Apple | Car | Shoe      (quiz: question | right answer | wrong | wrong)
  r Today we learned ...                            (optional recap)

Lessons 1-10 were written by hand in JSON and are kept as they are unless a file overrides them.
"""
import json, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "src", "lib", "studio", "lessons.json")
TOPICS = os.path.join(ROOT, "src", "lib", "studio", "topics.json")
SRC = os.path.join(ROOT, "content", "lessons")
PIC = {"rabbit": "rabbit", "bunny": "rabbit", "cow": "cow", "calf": "cow", "goat": "goat", "sheep": "sheep", "lamb": "sheep", "camel": "camel",
       "horse": "horse", "pony": "horse", "cat": "cat", "kitten": "cat", "duck": "duck", "duckling": "duck", "chicken": "chicken", "hen": "chicken",
       "rooster": "chicken", "chick": "chicken", "goose": "goose", "parrot": "parrot", "bird": "bird", "sparrow": "bird"}
WHO = {"faisal": "Faisal", "friend": "Friend", "narrator": "Narrator", "f": "Faisal", "b": "Friend", "n": "Narrator"}


def who_text(rest, default):
    m = re.match(r"^(\w+)\s*:\s*(.+)$", rest)
    if m and m.group(1).lower() in WHO: return WHO[m.group(1).lower()], m.group(2).strip()
    return default, rest.strip()


def pic_for(*words):
    for w in words:
        for token in re.findall(r"[a-z]+", (w or "").lower()):
            if token in PIC: return PIC[token]
    return None


def parse(text, path):
    lessons = {}
    for block in re.split(r"(?m)^#(?=\d)", text):
        block = block.strip()
        if not block: continue
        head, *rows = block.split("\n")
        no = int(head.strip())
        lesson = {"intro": [], "story": [], "items": [], "song": [], "quiz": []}
        rnd = random.Random(no)
        k = 0
        for raw in rows:
            line = raw.strip()
            if not line or line.startswith("//"): continue
            tag, rest = line[0], line[1:].strip()
            if tag == "@":
                w, t = who_text(rest, "Faisal" if len(lesson["intro"]) % 2 == 0 else "Friend")
                lesson["intro"].append({"who": w, "text": t})
            elif tag == ">":
                w, t = who_text(rest, "Narrator")
                lesson["story"].append({"who": w, "text": t})
            elif tag == "-":
                parts = [p.strip() for p in rest.split("|")]
                name = parts[0]; fact = parts[1] if len(parts) > 1 else ""
                card, sub = (name.split(" / ", 1) + [None])[:2] if " / " in name else (name, None)
                say = parts[2] if len(parts) > 2 and parts[2] else f"{sub or card}!"
                spoken = sub or card
                first = {"who": "Narrator", "text": rnd.choice([f"Look! {spoken}.", f"Next: {spoken}!", f"Let's learn: {spoken}!", f"Here is {spoken}!"])}
                item = {"card": card, "lines": [first], "repeat": say, "answer": say}
                if sub: item["sub"] = sub
                if fact: item["lines"].append({"who": "Faisal" if k % 2 == 0 else "Friend", "text": fact})
                p = pic_for(card, sub)
                if p: item["pic"] = p
                lesson["items"].append(item); k += 1
            elif tag == "!":
                lesson["moral"] = rest
            elif tag == "~":
                lesson["song"].append(rest)
            elif tag == "?":
                parts = [p.strip() for p in rest.split("|")]
                if len(parts) < 3: raise SystemExit(f"{path} #{no}: a quiz line needs a question, the answer and at least one wrong answer")
                q, right, wrong = parts[0], parts[1], parts[2:4]
                choices = [right] + wrong; rnd.shuffle(choices)
                lesson["quiz"].append({"question": f"Question {len(lesson['quiz']) + 1}. {q}", "choices": choices, "answer": right})
            elif tag == "r":
                lesson["recap"] = rest
            else:
                raise SystemExit(f"{path} #{no}: unknown line {line!r}")
        if len(lesson["items"]) < 3: raise SystemExit(f"{path} #{no}: needs at least 3 items")
        if len(lesson["quiz"]) < 3: raise SystemExit(f"{path} #{no}: needs 3 quiz questions")
        if len(lesson["song"]) < 2: raise SystemExit(f"{path} #{no}: needs a song")
        for key in ("intro", "story"):
            if not lesson[key]: del lesson[key]
        lessons[str(no)] = lesson
    return lessons


def main():
    current = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    keep = {k: v for k, v in current.items() if int(k) <= 10}
    topics = {t["no"]: t for t in json.load(open(TOPICS, encoding="utf-8"))}
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".txt"): continue
        path = os.path.join(SRC, name)
        for no, lesson in parse(open(path, encoding="utf-8").read(), path).items():
            if int(no) not in topics: raise SystemExit(f"{path}: topic #{no} does not exist")
            keep[no] = lesson
    ordered = {k: keep[k] for k in sorted(keep, key=int)}
    json.dump(ordered, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    missing = [n for n in sorted(topics) if str(n) not in ordered]
    print(f"{len(ordered)} lessons written; {len(missing)} topics still without a lesson" + (f" (first: #{missing[0]})" if missing else ""))


if __name__ == "__main__":
    main()
