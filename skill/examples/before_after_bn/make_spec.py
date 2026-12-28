"""Video 19 (Bangla, light look): FIRST "before/after" format (owner picked it 2026-12-28, idea from a one-change-at-a-time
before/after reel). Rafi's messy chart -> pro chart, one change at a time with a glowing wipe line.
Evidence: format = owner's choice; topic money hook ($500 loss), indicator overload reel did best of our Hindi week on TikTok
(10 indicators, 85 views vs 50-55), stop loss is the core beginner rule. Not posted before in Bangla in this form.
Hooks: (a) "Rafi ei chart dekhe trade nilo... ar harano 500 dollar!" (b) "Ei chart-e ki bhul?" (c) "Before vs After: pro chart"
Picked (a). Scores: hook 8, curiosity 9, clarity 9, example 9, facts 9, retention 8, length 8 (40.5 s + Telegram end), CTA 9."""
import json, os
SKILL = "/root/.claude/skills/trading-reel-video"
d = json.load(open("words.json"))
NUM = {8: "500", 20: "10টা", 66: "500", 72: "20"}
words = [(NUM.get(i, w[0]), round(w[1], 3)) for i, w in enumerate(d["words"])]
VOICE_END = round(d["words"][-1][2], 2)
groups = [(0,6,"Rafi took a trade on this chart..."),(6,10,"and lost $500!"),(10,15,"Let's change one thing at a time..."),
(15,19,"and see the pro chart at the end!"),(19,22,"One: 10 indicators..."),(22,25,"I deleted them all!"),(25,28,"Now the price is clear!"),
(28,32,"Two: one support line..."),(32,36,"price stopped here again and again."),(36,41,"But the real thing is still left..."),
(41,45,"without it, everything is gone!"),(45,49,"Save this!"),(49,54,"Rafi thought a good entry was everything..."),
(54,56,"But actually?"),(56,59,"A stop loss saves you!"),(59,65,"Three: stop loss just below support."),(65,69,"Before: a $500 loss."),
(69,74,"After: a risk of only $20!"),(74,77,"Which one is your chart?"),(77,82,"Comment: Before or After!"),(82,86,"To learn trading with me,"),
(86,90,"and trade together..."),(90,96,"join my Telegram community now!"),(96,100,"The link is in my bio.")]
BLUE_I = [2, 21, 30, 31, 46, 52, 57, 58, 63, 64, 65, 69, 79, 81, 84, 88, 91, 94]
ACC_I = [7, 24, 27, 40, 44, 55, 56, 71, 76]
STYLE = {i: "blue" for i in BLUE_I}; STYLE.update({i: "accent" for i in ACC_I})
chunks = []
for a, b, en in groups:
    toks = []
    for i in range(a, b):
        t = {"text": words[i][0].rstrip(",.:!?।").replace("...", ""), "t": words[i][1]}
        if i in STYLE: t["style"] = STYLE[i]
        toks.append(t)
    chunks.append({"tokens": toks, "en": en, "end": VOICE_END})
T = lambda i: words[i][1]
c = lambda i: T(i) - 0.05
dur = round(VOICE_END + 0.12 + 1.0, 2)
# R1 promise: line 2 "ekta ekta kore bodlai... sheshe dekhben pro-der chart" (paid in the before/after compare at 32-36 s).
# R2 counting 1/3 delete indicators, 2/3 support line, 3/3 stop loss, in the chapter bar and pills.
# R3 best last, teased: rehook "asol jinish-ta ekhono baki... jeta chara sob shesh" = step 3 stop loss.
# R4 new beat every 2-3 s (wipes, line draw, touch marks, slams).
# R5 no intro: line 1 is the hook (Rafi + -$500).
# R6 rehook at 43% of the body: "kintu asol jinish-ta ekhono baki" (lock box + eyes); mid CTA "save kore rakhun";
#    twist at 64%: "Rafi bhabto bhalo entry-i sob... kintu asole? bachay stop loss!" (lime flip, glitch, shake).
# R7 payoff: before/after split ($500 loss vs $20 risk) + CTA "Before na After" within 1 s, then only the Telegram end line
#    with the JOIN card, then stop.
S = {"hook": [0, c(10)], "promise": [c(10), c(19)], "one": [c(19), c(28)], "two": [c(28), c(36)], "rehook": [c(36), c(45)],
     "save": [c(45), c(49)], "twist": [c(49), c(59)], "three": [c(59), c(65)], "compare": [c(65), c(74)],
     "cta": [c(74), c(82)], "join": [c(82), dur]}
B = {"chart": T(2), "trade": T(4), "loss500": T(8), "cholun": T(10), "ekta": T(11), "pro": T(17), "ek": T(19), "das": T(20),
     "mucho": T(23), "clear": T(27), "dui": T(28), "support": T(30), "bar": T(34), "kintu1": T(36), "baki": T(40), "shesh": T(44),
     "save": T(46), "rafi2": T(49), "entry": T(52), "kintu": T(54), "bachay": T(56), "sl": T(57), "tin": T(59), "niche": T(62),
     "sl3": T(63), "before": T(65), "b500": T(66), "after": T(69), "risk": T(70), "r20": T(72), "q": T(74),
     "echo": T(74), "hook_impact": T(8), "typed": T(81) - 0.2, "typed_end": T(81) + 0.4,
     "j0": T(82), "j_now": T(90), "j_tg": T(94), "j_link": T(96)}
flip = [round(B["kintu"] - 0.05, 3), round(B["bachay"] - 0.1, 3)]
spec = {"duration": dur, "voice": "voice.mp3", "voice_delay": 0.12, "chunks": chunks, "scenes": S, "beats": B,
        "cta": {"headline": "কমেন্টে লিখুন", "headline_en": "Comment your answer", "typed": "After", "hint": "কমেন্ট লিখুন..."},
        "flips": [flip],
        "chapters": [[0, "01 · RAFI LOST $500", "HOOK"], [S["promise"][0], "02 · BEFORE → AFTER", ""],
                     [S["one"][0], "03 · DELETE INDICATORS", "1/3"], [S["two"][0], "04 · SUPPORT LINE", "2/3"],
                     [S["rehook"][0], "05 · WAIT", "REHOOK"], [S["save"][0], "06 · SAVE THIS", ""],
                     [S["twist"][0], "07 · THE TRUTH", ""], [S["three"][0], "08 · STOP LOSS", "3/3"],
                     [S["compare"][0], "09 · BEFORE vs AFTER", "PAYOFF"], [S["cta"][0], "10 · YOUR TURN", ""], [S["join"][0], "11 · JOIN", ""]],
        "red_flashes": [B["loss500"]]}
av = json.load(open(os.path.join(SKILL, "assets", "avatar.json"))); av["src"] = os.path.join(SKILL, "assets", av["src"])
spec["avatar"] = av
spec["sfx"] = [[B["chart"], "pop", -15], [B["loss500"], "drop", -11], [B["loss500"], "impact", -13], [B["cholun"], "swoosh_up", -15],
               [B["pro"], "tick", -15], [B["ek"], "ding", -14], [B["mucho"], "swoosh_up", -12], [B["clear"], "chime", -15],
               [B["dui"], "ding", -14], [B["support"], "riser", -18], [B["bar"], "pop", -15], [B["bar"] + 0.3, "pop", -15],
               [B["bar"] + 0.6, "pop", -15], [B["baki"], "heartbeat", -11], [B["shesh"], "drop", -13], [B["save"], "ding_hi", -13],
               [B["entry"], "tick", -15], [B["kintu"], "glitch", -12], [B["kintu"], "drop", -12], [B["sl"], "impact", -12],
               [B["tin"], "ding", -14], [B["sl3"], "swoosh_up", -13], [B["before"], "drop", -13], [B["after"], "swoosh_up", -12],
               [B["r20"], "ding_hi", -13], [B["echo"], "chime", -17], [B["typed"], "click", -12], [B["typed_end"] + 0.3, "pop", -12],
               [B["j0"], "swoosh_up", -14], [B["j_now"], "ding_hi", -13], [B["j_now"], "impact", -14], [B["j_link"], "pop", -12]]
spec["punches"] = [B["loss500"], B["mucho"], B["sl"], B["after"], B["r20"]]
spec["shakes"] = [B["loss500"], B["kintu"], B["before"]]
spec["flashes"] = [S[k][0] for k in ("promise", "one", "two", "rehook", "save", "twist", "three", "compare", "cta", "join")]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
body = T(82)
print("dur", dur, "flip", flip, "rehook %.0f%% twist %.0f%% of body %.1f s" % (100 * B["kintu1"] / body, 100 * B["kintu"] / body, body))
for k, v in S.items(): print(k, [round(x, 2) for x in v], round(v[1] - v[0], 2))
