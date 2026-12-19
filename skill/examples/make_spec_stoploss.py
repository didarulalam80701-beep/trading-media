"""Example spec (the first video: stop-loss). Copy it per video and change words, groups,
styles, scenes, beats and cta. Word times come from ElevenLabs' own timestamps
(creative_get_flow_run_status -> media[0].words). Run it in the video's work folder,
next to voice.mp3; it writes spec.json there."""
import json
import os

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

words = [("নতুন",0),("ট্রেডারদের",0.4),("অ্যাকাউন্ট",0.96),("শেষ",1.44),("হয়ে",1.68),("যায়,",1.92),
("একটা",2.441),("মাত্র",2.721),("ভুলে।",3.061),
("সেটা",3.788),("হলো,",4.041),("স্টপ",4.561),("লস",4.961),("না",5.281),("দেওয়া।",5.441),
("স্টপ",6.161),("লস",6.521),("মানে,",6.721),("আগে",7.441),("থেকেই",7.681),("ঠিক",7.921),("করা,",8.161),
("দাম",8.721),("কতটা",9.121),("পড়লে",9.521),("আপনি",9.841),("বের",10.081),("হয়ে",10.321),("যাবেন।",10.481),
("ধরুন,",11.521),("একশো",12.161),("টাকায়",12.308),("কিনলেন,",12.621),
("আর",13.281),("স্টপ",13.521),("লস",13.841),("দিলেন",14.041),("পঁচানব্বই",14.561),("টাকায়।",15.121),
("দাম",15.921),("যতই",16.241),("পড়ুক,",16.641),
("আপনার",17.201),("লস",17.521),("মাত্র",17.761),("পাঁচ",18.161),("টাকা।",18.401),
("নিয়মটা",19.361),("সহজ:",19.841),("প্রতিটা",20.641),("ট্রেডে,",21.121),
("অ্যাকাউন্টের",21.761),("এক",22.481),("থেকে",22.641),("দুই",22.96),("শতাংশের",23.121),("বেশি",23.681),("ঝুঁকি",23.921),("নেবেন",24.241),("না।",24.561),
("আগে",25.361),("টিকে",25.521),("থাকুন,",25.841),
("লাভ",26.601),("পরে",26.988),("আসবে।",27.281),
("আপনি",28.201),("কি",28.401),("স্টপ",28.641),("লস",28.881),("ব্যবহার",29.081),("করেন?",29.441),
("কমেন্টে",30.161),("লিখুন,",30.561),("হ্যাঁ",31.121),("অথবা",31.681),("না।",32.081)]

groups = [(0,6,"New traders blow up their accounts..."),(6,9,"...with just one mistake."),
(9,15,"Not using a stop-loss."),(15,22,"A stop-loss means deciding in advance"),
(22,29,"how far the price can fall before you exit."),(29,33,"Say you buy at 100 taka,"),
(33,39,"and set your stop-loss at 95."),(39,42,"However far the price falls,"),
(42,47,"your loss is only 5 taka."),(47,51,"The rule is simple: on every trade,"),
(51,60,"never risk more than 1-2% of your account."),(60,63,"Survive first,"),
(63,66,"profit comes later."),(66,72,"Do you use a stop-loss?"),(72,77,"Comment: yes or no.")]

BLUE_I = [1, 11, 12, 15, 16, 26, 27, 34, 35, 45, 46, 52, 53, 54, 55, 61, 68, 69, 72]
ACC_I = [8, 18, 19, 37, 44, 48, 57, 63, 74, 76]
STYLE = {i: "blue" for i in BLUE_I}
STYLE.update({i: "accent" for i in ACC_I})

chunks = []
for a, b, en in groups:
    toks = []
    for i in range(a, b):
        d = {"text": words[i][0].rstrip(",।:"), "t": words[i][1]}
        if i in STYLE:
            d["style"] = STYLE[i]
        toks.append(d)
    chunks.append({"tokens": toks, "en": en, "end": 32.4})

spec = {
    "duration": 33.6,
    "voice": "voice.mp3",
    "voice_delay": 0.12,
    "pill": "ট্রেডিং শিক্ষা",
    "chunks": chunks,
    "scenes": {"hook": [0, 4.5], "mistake": [4.5, 6.1], "define": [6.1, 11.45], "example": [11.45, 19.3],
               "rule": [19.3, 25.3], "survive": [25.3, 28.1], "cta": [28.1, 33.6]},
    "beats": {"hook_impact": 3.06, "mistake_x": 5.28, "sl_line": 7.44, "exit": 10.48,
              "entry": 12.16, "sl95": 14.56, "fall": 15.92, "hit": 17.2, "loss5": 18.16,
              "pct": 22.48, "shield": 25.52, "growth": 26.6, "typed": 31.12, "typed_end": 31.6},
    "cta": {"headline": "আপনি কি স্টপ লস ব্যবহার করেন?", "headline_en": "Do you use a stop-loss?",
            "typed": "হ্যাঁ", "hint": "কমেন্ট লিখুন..."},
}
av = json.load(open(os.path.join(SKILL, "assets", "avatar.json")))
av["src"] = os.path.join(SKILL, "assets", av["src"])
spec["avatar"] = av
B = spec["beats"]
spec["sfx"] = [[B["hook_impact"], "impact", -12], [B["mistake_x"], "pop", -12], [B["hit"], "pop", -12],
               [B["loss5"], "chime", -17], [B["pct"], "chime_hi", -17], [B["shield"], "pop", -14],
               [B["typed"], "click", -12], [B["typed_end"] + 0.6, "click", -10]]
spec["flashes"] = [spec["scenes"][k][0] for k in ("mistake", "define", "example", "rule", "survive", "cta")]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(words), len(chunks))
