"""Video 10 (morning, Bangla, light look): $10 diye trading -> mase koto ay?
Evidence (vidIQ outlier search, Oct-Dec 2026, South Asia trading reels):
 "You cannot start trading with 10-20$" 93.7K (128x median), "Lot Size: agar capital 100 dollars" 425K (61x),
 "Loss Recovery Advice" 902K (62x), "Rs100 profit vs Rs10,000 loss" 572K (48x). Money/$ + small-capital hooks win.
Not posted before. Angle: the $10 -> $1000 Telegram promise vs the real 1% math, open loop "the last point".
Math: 1% of $10 = $0.10 per trade; even a very good month makes under $1. No income promise, no signal.
Scores: hook 9, curiosity 9, clarity 9, example 9, facts 8, retention 8, length 9 (88 words, 35 s), CTA 8.
Voice v2: Cartesia sonic-3.6, My Voice 2, one call per line with its own emotion/speed/volume (v2/gen.py), owner asked for more emotion."""
import json, os
SKILL = "/root/.claude/skills/trading-reel-video"
SP = 1.0
raw = json.load(open("v2/words_end.json"))["words"]
words = [(w, round(st / SP, 3)) for w, st, e in raw]
VOICE_END = round(raw[-1][2] / SP, 2)
groups = [(0,2,"$10!"),(2,9,"Start trading with just $10..."),(9,15,"how much will you make a month?"),
(15,20,"Miss the last point..."),(20,24,"and you lose even that $10."),(24,27,"On Telegram you see it, right?"),
(27,32,"$10 to $1000!"),(32,36,"But wait! Look at the math."),(36,41,"Risk 1% per trade..."),
(41,45,"meaning? Only 10 cents!"),(45,50,"Even in a great month, how much profit?"),(50,54,"maybe not even $1!"),
(54,60,"Then where does $1000 come from?"),(60,64,"Huge lots, pure gambling!"),(64,70,"And most times? The account hits zero!"),
(70,74,"So what's the last point?"),(74,82,"$10 isn't income money, it's learning money."),
(82,88,"Goal #1: keep the account alive."),(88,94,"How many dollars did you start with?"),(94,96,"Tell me in the comments!"),
(96,100,"Learn trading with me,"),(100,104,"and trade together..."),(104,110,"join my Telegram community now!"),(110,114,"The link is in my bio.")]
BLUE_I = [6, 38, 40, 44, 61, 67, 85, 98, 102, 105, 108, 110]
ACC_I = [1, 23, 53, 63, 69, 80, 104]
STYLE = {i: "blue" for i in BLUE_I}; STYLE.update({i: "accent" for i in ACC_I})
chunks = []
for a, b, en in groups:
    toks = []
    for i in range(a, b):
        d = {"text": words[i][0].rstrip(",।:!?.").rstrip("."), "t": words[i][1]}
        if i in STYLE: d["style"] = STYLE[i]
        toks.append(d)
    chunks.append({"tokens": toks, "en": en, "end": VOICE_END})
T = lambda i: words[i][1]
dur = round(VOICE_END + 0.12 + 1.0, 2)
# R1 question in line 1 (what you'll know by the end). R2 count: math -> month -> truth.
# R3 best point held back: "শেষের কথাটা না শুনলে ... হারাবেন" (5.6 s), paid at 26 s.
# R4 change every 2-3 s. R6 rehook ~58%: "তাহলে হাজার ডলার কীভাবে?" (lime flip), twist: account -> $0.
# R7 payoff "শেখার টাকা" + "account বাঁচিয়ে রাখা", then the CTA and stop.
c = lambda i: T(i) - 0.05
S = {"hook": [0, c(24)], "promise": [c(24), c(32)], "math": [c(32), c(45)], "month": [c(45), c(54)],
     "twist": [c(54), c(70)], "truth": [c(70), c(88)], "cta": [c(88), c(96)], "join": [c(96), dur]}
B = {"ten": T(0), "month_q": T(9), "ay": T(11), "chomke": T(13), "shesh": T(16), "harabe": T(23),
     "tg": T(24), "tg10": T(25), "tg1000": T(30), "kintu": T(32), "hisab": T(33), "risk": T(38), "pct": T(39),
     "cent0": T(41), "cent": T(44), "great": T(46), "labh": T(48), "one": T(51), "na": T(53),
     "tahole": T(54), "hajar": T(55), "lot": T(61), "jua": T(63), "acct": T(67), "zero": T(69),
     "q_last": T(70), "dosh": T(74), "ayer": T(77), "shekhar": T(80), "lokkho": T(82), "bachiye": T(86),
     "typed": T(94) - 0.4, "typed_end": T(94) + 0.1, "hook_impact": T(23), "j0": T(96), "j_now": T(104), "j_tg": T(108), "j_link": T(110)}
flip = [round(B["tahole"] - 0.05, 3), round(B["lot"] - 0.1, 3)]
spec = {"duration": dur, "voice": "v2/voice_end.mp3", "voice_delay": 0.12, "chunks": chunks, "scenes": S, "beats": B,
        "cta": {"headline": "কমেন্টে লিখুন", "headline_en": "Comment your amount", "typed": "$10", "hint": "কমেন্ট লিখুন..."},
        "flips": [flip],
        "chapters": [[0, "01 · $10", "HOOK"], [S["promise"][0], "02 · THE PROMISE", ""], [S["math"][0], "03 · THE MATH", "1/3"],
                     [S["month"][0], "04 · ONE MONTH", "2/3"], [S["twist"][0], "05 · THE TRUTH", "TWIST"],
                     [S["truth"][0], "06 · LAST POINT", "3/3"], [S["cta"][0], "07 · YOUR TURN", ""], [S["join"][0], "08 · JOIN", ""]],
        "red_flashes": [B["harabe"], B["zero"]]}
av = json.load(open(os.path.join(SKILL, "assets", "avatar.json"))); av["src"] = os.path.join(SKILL, "assets", av["src"])
spec["avatar"] = av
spec["sfx"] = [[B["ten"], "pop", -14], [B["month_q"], "riser", -18], [B["chomke"], "ding_hi", -15], [B["shesh"], "heartbeat", -12],
               [B["harabe"], "impact", -11], [B["tg"], "pop", -14], [B["tg1000"], "swoosh_up", -13], [B["kintu"], "glitch", -13],
               [B["risk"], "tick", -15], [B["pct"], "ding", -14], [B["cent"], "drop", -12], [B["labh"], "tick", -15],
               [B["one"], "ding", -14], [B["na"], "drop", -12], [B["tahole"], "glitch", -12], [B["lot"], "impact", -11],
               [B["jua"], "riser", -17], [B["zero"], "impact", -10], [B["q_last"], "heartbeat", -12], [B["shekhar"], "chime", -15],
               [B["bachiye"], "ding_hi", -14], [B["typed"], "click", -12], [B["typed_end"] + 0.5, "pop", -12], [B["j0"], "swoosh_up", -14], [B["j_now"], "ding_hi", -13], [B["j_now"], "impact", -14], [B["j_link"], "pop", -12]]
spec["punches"] = [B["harabe"], B["tg1000"], B["cent"], B["na"], B["zero"], B["shekhar"]]
spec["shakes"] = [B["harabe"], B["tahole"], B["zero"]]
spec["flashes"] = [S[k][0] for k in ("promise", "math", "month", "twist", "truth", "cta", "join")]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print("dur", dur, "flip", flip, "rehook %.0f%%" % (100 * B["tahole"] / dur))
for k, v in S.items(): print(k, [round(x, 2) for x in v], round(v[1] - v[0], 2))
