"""Video 21 spec: FOMO ghost v2. Story format, DAY 1/30, teaser for DAY 2 (Leverage snake).
Scores: hook 9 (ghost snatches phone + -$300 in 1 s), curiosity 9, clarity 9, example 9, facts 9, retention 9, length 9 (38 s body), CTA 9.
R1 promise "ei bhut-ta..." paid when it flees; R3 save CTA at 50%; R6 twist lime flip at 63%; R7 payoff + comment CTA + next-episode loop."""
import json
d = json.load(open("words.json")); D = 0.12
w = d["words"]; T = lambda i: round(w[i][1] + D, 3)
dur = round(w[-1][2] + D + 1.0, 2)
c = lambda i: T(i) - 0.06
names = ["hook", "name", "group", "whisper", "peak", "crash", "save", "train", "question", "noanswer", "cta", "next", "join"]
cuts = [0, c(9), c(13), c(19), c(26), c(30), c(36), c(42), c(50), c(58), c(64), c(73), c(78), dur]
S = {n: [cuts[i], cuts[i + 1]] for i, n in enumerate(names)}
B = {"tin": T(5), "fomo": T(11), "bubbles": [T(13), T(14) + 0.15, T(16), T(18)], "dabol": T(18) + 0.15, "kane": T(20), "ekhoni": T(22),
     "chura": T(29), "dam": T(31), "aro": T(34), "close": T(35) + 0.35, "save": T(36), "tren": T(44), "porer": T(47) - 0.05,
     "flip_end": T(49) + 0.3, "stop": T(55), "kinben": T(60), "bhut": T(62), "comment": T(68), "typed": T(70) - 0.1,
     "typed_end": T(70) + 0.35, "lev": T(76), "j_now": T(86), "j_link": T(92), "hook_impact": T(5)}
st = lambda n: S[n][0]
R = lambda t, pose, face, x, by, sc, **k: dict(t=round(t, 3), pose=pose, face=face, x=x, by=by, sc=sc, **k)
rafi = [R(0, "phone", "happy", 420, 1880, 1.0), R(0.5, "reach", "shock", 420, 1880, 1.0, shake=True, nophone=True),
        R(st("name"), "head", "worried", 250, 1890, 0.85, tween=False),
        dict(t=st("group"), hide=True),
        R(st("whisper"), "think", "worried", 360, 1890, 1.0, tween=False), R(T(22), "reach", "shock", 360, 1890, 1.0),
        R(T(24), "phone", "happy", 360, 1890, 1.0),
        R(st("peak"), "cheer", "happy", 900, 1915, 0.48, tween=False),
        R(st("crash"), "stand", "worried", 160, 1915, 0.48, tween=False),
        R(B["close"], "stand", "sad", 540, 1900, 1.0, tween=False),
        R(st("save"), "point", "happy", 230, 1890, 0.85, tween=False),
        R(st("train"), "think", "worried", 230, 1880, 0.8, tween=False), R(T(44), "shrug", "normal", 230, 1880, 0.8),
        R(B["flip_end"], "cheer", "happy", 230, 1880, 0.8),
        R(st("question"), "think", "worried", 540, 1900, 0.95, tween=False),
        R(B["stop"] - 0.1, "shrug", "normal", 850, 1915, 0.55, tween=False),
        R(st("noanswer"), "stand", "normal", 220, 1905, 0.6, tween=False), R(T(60), "point", "happy", 220, 1905, 0.6),
        R(T(62), "cheer", "happy", 330, 1900, 0.9),
        R(st("cta"), "point", "happy", 250, 1890, 0.8, tween=False),
        dict(t=st("next"), hide=True),
        R(st("join"), "point", "happy", 880, 1905, 0.5, tween=False, flip=True)]
close_rel = B["close"] - st("crash")
cam = {"hook": [[0, 1.45, 640, 1020], [1.0, 1.15, 560, 980], [3.0, 1.2, 540, 960]],
       "name": [[0, 1.15, 560, 960], [1.4, 1.45, 720, 820], [3.5, 1.5, 720, 820]],
       "group": [[0, 1.1, 540, 960], [6, 1.18, 540, 980]],
       "whisper": [[0, 1.25, 560, 1000], [7, 1.4, 560, 960]],
       "peak": [[0, 1.1, 540, 960], [4, 1.12, 540, 960]],
       "crash": [[0, 1.1, 540, 960], [close_rel - 0.01, 1.1, 540, 960], [close_rel, 1.2, 540, 1130], [close_rel + 1.2, 1.55, 540, 1130]],
       "save": [[0, 1.1, 480, 960], [6, 1.2, 600, 960]],
       "train": [[0, 1.15, 540, 1000], [8, 1.1, 540, 960]],
       "question": [[0, 1.15, 540, 1000], [8, 1.1, 540, 960]],
       "noanswer": [[0, 1.1, 540, 960], [6, 1.15, 540, 900]],
       "cta": [[0, 1.1, 540, 960], [9, 1.15, 560, 960]],
       "next": [[0, 1.1, 600, 1100], [5, 1.3, 560, 1100]],
       "join": [[0, 1.1, 540, 960], [8, 1.12, 540, 960]]}
bg = {"hook": "street", "name": "street", "group": "dark", "whisper": "street", "peak": "dark", "crash": "dark", "save": "street",
      "train": "station", "question": "dark", "noanswer": "street", "cta": "street", "next": "dark", "join": "street"}
Y1, Y2 = 370, 545
def Hd(t, text, color="yellow", size=150, slot="main", y=None):
    return {"t": round(t, 3), "text": text, "color": color, "size": size, "slot": slot, "y": y or (Y1 if slot == "main" else Y2)}
heads = [Hd(0.0, "-$300!", "red", 270), Hd(T(2), "এক রাতে!", "white", 110, "sub"),
         Hd(T(9), "নাম তার...", "white", 150), Hd(T(11), "FOMO ভূত!", "green", 200),
         Hd(T(13), "সবাই বলছে...", "white", 150), Hd(T(17), "ডাবল হবে!", "yellow", 180),
         Hd(T(19), "কানে কানে...", "white", 150), Hd(T(22), "এখনই কেনো!", "yellow", 180), Hd(T(24), "নাহলে মিস!", "red", 190),
         Hd(T(26), "Rafi কিনল...", "white", 150), Hd(T(28), "একদম চূড়ায়!", "yellow", 180),
         Hd(T(30), "তারপর?", "white", 180), Hd(T(32), "পড়ল...", "red", 170), Hd(T(33), "পড়ল...", "red", 200), Hd(T(34), "আরো পড়ল!", "red", 210),
         Hd(T(36), "SAVE করুন!", "yellow", 190), Hd(T(39), "আপনাকেও বাঁচাবে", "white", 100, "sub"),
         Hd(T(42), "আসল সত্য?", "yellow", 180), Hd(T(44), "ট্রেন মিস?", "white", 180),
         Hd(B["porer"], "পরের ট্রেন আসে!", "ink", 170, y=900), Hd(B["flip_end"], "পরের ট্রেন আসে!", "green", 150),
         Hd(T(50), "কেনার আগে...", "white", 150), Hd(T(53), "জিজ্ঞেস করুন", "yellow", 170),
         Hd(T(58), "উত্তর নেই?", "red", 180), Hd(T(60), "কিনবেন না!", "red", 200), Hd(T(62), "ভূত পালাবে!", "green", 190),
         Hd(T(64), "আপনিও কি", "white", 150), Hd(T(66), "FOMO-তে কিনেছেন?", "yellow", 150),
         Hd(T(68), "কমেন্টে লিখুন!", "yellow", 160), Hd(T(70), "হ্যাঁ অথবা না", "white", 110, "sub"),
         Hd(T(73), "পরের পর্বে...", "white", 160), Hd(T(76), "Leverage সাপ!", "red", 180), Hd(T(76) + 0.3, "DAY 2", "white", 110, "sub"),
         Hd(T(78), "আমার সাথে শিখুন", "white", 140), Hd(T(86), "JOIN করুন!", "yellow", 190)]
spec = {"duration": dur, "voice": "voice.mp3", "voice_delay": D, "scenes": S, "beats": B, "heads": heads, "rafi": rafi, "cam": cam,
        "bg": bg, "rafi_front": ["hook"], "flips": [[B["porer"], B["flip_end"]]], "red_flashes": [T(5), T(34)],
        "punches": [0.5, T(11), T(22), T(29), T(32), T(33), T(60), T(76), T(86)],
        "shakes": [0.5, T(5), T(24), T(32), T(33), T(34), T(60)],
        "flashes": cuts[1:-1],
        "sfx": [[0.0, "swoosh_up", -10], [0.5, "impact", -11], [T(5), "drop", -12], [T(9), "heartbeat", -13], [T(11), "glitch", -12],
                [B["bubbles"][0], "pop", -12], [B["bubbles"][1], "pop", -12], [B["bubbles"][2], "pop", -12], [B["bubbles"][3], "pop", -12],
                [T(20), "riser", -17], [T(22), "ding_hi", -14], [T(22) + 0.4, "tick", -13], [T(22) + 0.8, "tick", -13],
                [T(22) + 1.2, "tick", -13], [T(22) + 1.6, "tick", -13], [T(24), "impact", -12], [T(29), "ding", -13],
                [T(30), "heartbeat", -10], [T(32), "drop", -12], [T(33), "drop", -11], [T(34), "impact", -10], [T(36), "ding_hi", -13],
                [T(42), "chime", -15], [B["porer"], "glitch", -12], [B["porer"], "impact", -13], [T(55), "pop", -12],
                [T(60), "impact", -10], [T(62), "swoosh_up", -12], [T(68), "pop", -13], [B["typed"], "click", -12],
                [B["typed_end"] + 0.2, "pop", -12], [T(73), "heartbeat", -12], [T(76), "impact", -12], [T(78), "swoosh_up", -14],
                [T(86), "ding_hi", -13], [T(86), "impact", -14], [T(92), "pop", -12]],
        "sfx2": [[0.7, "laugh", -9], [T(5) + 0.1, "coins", -11], [T(11) - 0.3, "laugh", -12], [T(24) + 0.3, "laugh", -13],
                 [T(44), "train", -10], [B["flip_end"] - 0.2, "horn", -12], [T(62), "laugh_scared", -12], [T(76), "hiss", -9]]}
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for k, v in S.items(): print(k, [round(x, 2) for x in v])
print("dur", dur)
