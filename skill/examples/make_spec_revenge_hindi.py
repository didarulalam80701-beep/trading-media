"""Spec for video 6 (one-off Hindi): Revenge Trading. Hindi voice, Hinglish captions, English line.
Voice sped up x1.06 with ffmpeg atempo, so every ElevenLabs word time is divided by SPEED."""
import json
import os

SKILL = "/root/.claude/skills/trading-reel-video"
SPEED = 1.06
raw = [("Ek",0.16),("loss",0.4),("ke",0.68),("baad",0.8),("log",1.52),("sabse",1.92),("badi",2.4),("galti",2.64),("karte",2.96),("hain...",3.32),
("Aur",4.15),("end",4.4),("mein",4.64),("main",4.96),("aapko",5.12),("ek",5.36),("rule",5.6),("bataunga",5.84),("jo",6.52),("account",6.72),("bachata",7.16),("hai.",7.56),
("Ise",8.147),("kehte",8.36),("hain",8.72),("Revenge",9.04),("Trading.",9.52),
("Iske",10.24),("teen",10.64),("signs",10.88),("hain,",11.24),("aur",11.64),("teesra",11.92),("lagbhag",12.56),("sab",13.12),("karte",13.32),("hain.",13.64),
("Pehla:",14.229),("loss",14.96),("ke",15.28),("turant",15.52),("baad",15.92),("naya",16.4),("trade.",16.72),
("Doosra:",17.48),("Lot",18.24),("size",18.56),("double.",19.04),
("Sab",20.08),("kehte",20.32),("hain",20.64),("loss",21.12),("jaldi",21.36),("recover",21.76),("karo...",22.0),
("par",22.617),("asal",22.76),("mein",23.04),("yahi",23.52),("jaldbaazi",23.92),("account",24.56),("khatam",25.04),("karti",25.36),("hai!",25.68),
("Teesra:",26.24),("Stop",27.12),("Loss",27.36),("hata",27.68),("dena.",28.0),
("Toh",28.63),("rule:",28.8),("ek",29.6),("loss",29.88),("ke",30.04),("baad",30.16),("chart",30.8),("band,",31.04),("das",31.68),("minute",31.92),("break,",32.24),("bro.",32.64),
("Yahi",33.44),("hai",33.76),("ek",34.08),("loss",34.36),("ke",34.52),("baad",34.64),("ki",34.88),("sabse",35.2),("badi",35.68),("galti.",35.92),
("Comment",36.6),("mein",36.88),("likho,",36.987),("aapne",37.6),("kabhi",37.92),("revenge",38.24),("trade",38.64),("kiya?",38.88),
("Haan",39.48),("ya",39.92),("na.",40.08)]
words = [(w, round(t / SPEED, 3)) for w, t in raw]
VOICE_END = round(40.64 / SPEED, 2)
groups = [(0,4,"After one loss,"),(4,10,"people make the biggest mistake..."),
(10,18,"and at the end, I'll give you one rule"),(18,22,"that saves your account."),
(22,27,"It's called Revenge Trading."),(27,31,"It has 3 signs,"),(31,37,"and almost everyone does the third."),
(37,44,"One: a new trade right after a loss."),(44,48,"Two: double the Lot size."),
(48,55,"Everyone says: recover the loss fast..."),(55,59,"but actually, this"),(59,64,"rush wipes out your account!"),
(64,69,"Three: removing the Stop Loss."),(69,71,"So the rule:"),(71,77,"after a loss, close the chart,"),
(77,81,"take a 10 minute break, bro."),(81,87,"That's, after one loss,"),(87,91,"the biggest mistake."),
(91,94,"Comment below:"),(94,99,"have you ever revenge traded?"),(99,102,"Yes or no?")]
BLUE_I = [16, 19, 25, 26, 29, 45, 46, 53, 60, 65, 66, 70, 75, 79]
ACC_I = [7, 32, 40, 47, 56, 61, 90]
STYLE = {i: "blue" for i in BLUE_I}
STYLE.update({i: "accent" for i in ACC_I})
if os.environ.get("SHOW"):
    for i, (w, t) in enumerate(words):
        print(i, w, t, STYLE.get(i, ""))
chunks = []
for a, b, en in groups:
    toks = []
    for i in range(a, b):
        txt = words[i][0].rstrip(",:!?.").rstrip(".")
        d = {"text": txt, "t": words[i][1]}
        if i in STYLE:
            d["style"] = STYLE[i]
        toks.append(d)
    chunks.append({"tokens": toks, "en": en, "end": VOICE_END})
T = lambda i: words[i][1]  # noqa: E731
dur = round(VOICE_END + 0.12 + 0.75, 2)
# R5 no intro: the first word is the promise. R1 promise "biggest mistake + 1 rule at the end" (lock box).
# R2 counting: 3 signs with a 1/3 -> 3/3 counter. R3 best last, announced early: "teesra lagbhag sab karte hain".
# R4 change every 3 s: scenes 2.5-4 s + beats. R6 twist at ~55%: "Sab kehte hain... par asal mein" (lime flip, glitch, shake).
# R7 loop ending: "Yahi hai ek loss ke baad ki sabse badi galti" echoes line 1, then a short CTA.
S = {"hook": [0, T(10) - 0.05], "promise": [T(10) - 0.05, T(22) - 0.05], "name": [T(22) - 0.05, T(27) - 0.05],
     "signs": [T(27) - 0.05, T(37) - 0.05], "s1": [T(37) - 0.05, T(44) - 0.05], "s2": [T(44) - 0.05, T(48) - 0.05],
     "twist": [T(48) - 0.05, T(64) - 0.05], "s3": [T(64) - 0.05, T(69) - 0.05], "rule": [T(69) - 0.05, T(81) - 0.05],
     "loop": [T(81) - 0.05, T(91) + 0.45], "cta": [T(91) + 0.45, dur]}
B = {"loss": T(1), "galti": T(7), "end": T(11), "rule1": T(16), "acct": T(19), "rev": T(25), "trd": T(26),
     "teen": T(28), "teesra": T(32), "sab": T(34), "pehla": T(37), "turant": T(40), "naya": T(42),
     "doosra": T(44), "lot": T(45), "double": T(47), "says": T(48), "recover": T(53), "par": T(55),
     "jald": T(59), "acct2": T(60), "khatam": T(61), "teesra2": T(64), "stop": T(65), "hata": T(67),
     "rule": T(70), "chart": T(75), "band": T(76), "das": T(77), "brk": T(79), "yahi": T(81), "galti2": T(90),
     "typed": T(99), "typed_end": T(99) + 0.35, "hook_impact": T(7)}
flip = [round(B["par"] - 0.05, 3), round(B["acct2"] - 0.05, 3)]
spec = {
    "duration": dur, "voice": "voice.mp3", "voice_delay": 0.12, "chunks": chunks, "scenes": S, "beats": B,
    "cta": {"headline": "Kabhi revenge trade kiya?", "headline_en": "Ever revenge traded?",
            "typed": "Haan", "hint": "Add a comment..."},
    "nfa_line": "Sirf education ke liye",
    "flips": [flip],
    "chapters": [[0, "01 · THE MISTAKE", ""], [S["name"][0], "02 · REVENGE TRADING", ""],
                 [S["signs"][0], "03 · 3 SIGNS", "0/3"], [S["s1"][0], "SIGN 1/3", "1/3"],
                 [S["s2"][0], "SIGN 2/3", "2/3"], [S["twist"][0], "04 · THE TRUTH", "TWIST"],
                 [S["s3"][0], "SIGN 3/3", "3/3"], [S["rule"][0], "05 · THE RULE", "RULE"],
                 [S["loop"][0], "06 · RECAP", ""], [S["cta"][0], "07 · YOUR TURN", ""]],
    "red_flashes": [B["khatam"], B["hata"]],
}
av = json.load(open(os.path.join(SKILL, "assets", "avatar.json")))
av["src"] = os.path.join(SKILL, "assets", av["src"])
spec["avatar"] = av
spec["sfx"] = [[B["loss"], "drop", -12], [B["galti"], "impact", -13], [B["end"] - 0.6, "riser", -17],
               [B["rule1"], "tick", -16], [B["rule1"] + 0.4, "tick", -17], [B["acct"], "ding", -15],
               [B["rev"] - 0.7, "riser", -16], [B["rev"], "impact", -11], [B["trd"], "glitch", -15],
               [B["teen"], "pop", -14], [B["teesra"], "heartbeat", -12], [B["sab"], "tick", -17],
               [B["pehla"], "ding", -14], [B["turant"], "swoosh_up", -14], [B["naya"], "click", -13],
               [B["doosra"], "ding", -14], [B["lot"], "click", -14], [B["double"], "impact", -12],
               [B["says"], "pop", -15], [B["recover"], "chime", -17],
               [B["par"], "glitch", -12], [B["par"], "drop", -11], [B["jald"], "riser", -18],
               [B["khatam"], "impact", -10], [B["khatam"] + 0.05, "glitch", -14],
               [B["teesra2"], "ding_hi", -15], [B["stop"], "click", -14], [B["hata"], "drop", -11],
               [B["rule"] - 0.5, "riser", -16], [B["rule"], "swoosh_up", -13], [B["rule"] + 0.2, "chime", -15],
               [B["chart"], "click", -13], [B["das"], "ding", -14], [B["brk"], "ding_hi", -15],
               [B["yahi"], "impact", -14], [B["galti2"], "drop", -13],
               [B["typed"], "click", -12], [B["typed_end"] + 0.6, "pop", -12]]
spec["punches"] = [B["galti"], B["rev"], B["double"], B["khatam"], B["rule"], B["brk"]]
spec["shakes"] = [B["par"], B["khatam"], B["hata"]]
spec["flashes"] = [S[k][0] for k in ("promise", "name", "signs", "s1", "s2", "twist", "s3", "rule", "loop", "cta")]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(words), len(chunks), "dur", dur, "flip", flip, "twist at %.0f%%" % (100 * B["par"] / dur))
for k, v in S.items():
    print(k, v, round(v[1] - v[0], 2))
