"""Video 22: Leverage snake, DAY 2/30 (teased in DAY 1). Teaser for DAY 3 (Revenge bull).
Scores: hook 9 (snake bites Rafi's phone + -$100 + 'only 1%' in 1 s), curiosity 9, clarity 9, example 9 ($100 x100 = $10,000, 1% = $100),
facts 9, retention 9, length 9 (40 s body), CTA 9.
# R1 open loop 'ke khelo?' answered by the snake; R2 numbers in every scene; R3 save CTA at 45%; R4 pause before 'matro 1%';
# R5 villain laugh; R6 twist lime flip 'boro position-e' at 55%; R7 payoff (snake can't bite) + comment CTA + next-episode loop."""
import json
d = json.load(open("words.json")); D = 0.12
w = d["words"]; T = lambda i: round(w[i][1] + D, 3)
dur = round(w[-1][2] + D + 1.0, 2)
c = lambda i: T(i) - 0.06
names = ["hook", "name", "offer", "dream", "drop", "liq", "save", "truth", "rule", "shield", "cta", "next", "join"]
cuts = [0, c(10), c(15), c(24), c(32), c(40), c(44), c(49), c(57), c(65), c(75), c(84), c(89), dur]
S = {n: [cuts[i], cuts[i + 1]] for i, n in enumerate(names)}
B = {"pct": T(1), "dam": T(3), "sesh": T(9), "sap": T(13), "ek100": T(17), "das": T(20), "trade": T(22),
     "plus1": T(26), "labh": T(29), "ulto": T(35), "matro": T(37), "liqline": T(39), "liq": T(41), "save": T(44),
     "porer": T(55) - 0.05, "flip_end": T(56) + 0.45, "risk": T(60), "besi": T(62), "lev": T(65), "stop": T(67), "bite": T(70),
     "bounce": T(72), "comment": T(79), "typed": T(81) - 0.1, "typed_end": T(81) + 0.35, "bull": T(87), "j_now": T(97), "j_link": T(103)}
st = lambda n: S[n][0]
R = lambda t, pose, face, x, by, sc, **k: dict(t=round(t, 3), pose=pose, face=face, x=x, by=by, sc=sc, **k)
rafi = [R(0, "phone", "happy", 360, 1880, 1.0), R(0.5, "reach", "shock", 360, 1880, 1.0, shake=True, nophone=True),
        R(T(5), "head", "worried", 360, 1880, 1.0),
        R(st("name"), "head", "worried", 250, 1890, 0.85, tween=False),
        R(st("offer"), "think", "worried", 220, 1900, 0.65, tween=False), R(B["das"], "shrug", "shock", 220, 1900, 0.65),
        R(st("dream"), "cheer", "happy", 540, 1905, 0.7, tween=False),
        dict(t=st("drop"), hide=True),
        R(st("liq"), "head", "shock", 330, 1900, 0.95, tween=False, shake=True), R(T(42), "stand", "sad", 330, 1900, 0.95),
        R(st("save"), "point", "happy", 230, 1890, 0.85, tween=False),
        R(st("truth"), "think", "worried", 230, 1880, 0.8, tween=False), R(B["flip_end"], "cheer", "happy", 230, 1880, 0.8),
        R(st("rule"), "point", "happy", 230, 1905, 0.68, tween=False),
        R(st("shield"), "stand", "normal", 250, 1900, 0.72, tween=False), R(B["bite"], "reach", "shock", 250, 1900, 0.72),
        R(B["bounce"], "cheer", "happy", 250, 1900, 0.72),
        R(st("cta"), "point", "happy", 250, 1890, 0.8, tween=False),
        dict(t=st("next"), hide=True),
        R(st("join"), "point", "happy", 880, 1905, 0.5, tween=False, flip=True)]
cam = {"hook": [[0, 1.4, 600, 1040], [0.9, 1.12, 560, 980], [3.5, 1.2, 540, 960]],
       "name": [[0, 1.1, 560, 960], [1.4, 1.4, 700, 900], [2.8, 1.45, 700, 900]],
       "offer": [[0, 1.1, 540, 980], [8, 1.18, 540, 1000]],
       "dream": [[0, 1.15, 540, 1000], [7, 1.25, 540, 1050]],
       "drop": [[0, 1.0, 540, 960], [8, 1.05, 540, 960]],
       "liq": [[0, 1.05, 540, 1000], [0.6, 1.2, 440, 1150], [3.5, 1.3, 420, 1150]],
       "save": [[0, 1.1, 480, 960], [6, 1.2, 600, 960]],
       "truth": [[0, 1.2, 420, 1100], [8, 1.1, 540, 1000]],
       "rule": [[0, 1.1, 540, 960], [8, 1.15, 540, 980]],
       "shield": [[0, 1.1, 540, 1000], [3, 1.2, 620, 1200], [10, 1.12, 560, 1100]],
       "cta": [[0, 1.1, 540, 960], [9, 1.15, 560, 960]],
       "next": [[0, 1.1, 560, 1050], [5, 1.3, 540, 1050]],
       "join": [[0, 1.1, 540, 960], [8, 1.12, 540, 960]]}
bg = {"hook": "street", "name": "dark", "offer": "street", "dream": "street", "drop": "dark", "liq": "dark", "save": "street",
      "truth": "street", "rule": "street", "shield": "street", "cta": "street", "next": "dark", "join": "street"}
Y1, Y2 = 370, 545
def Hd(t, text, color="yellow", size=150, slot="main", y=None):
    return {"t": round(t, 3), "text": text, "color": color, "size": size, "slot": slot, "y": y or (Y1 if slot == "main" else Y2)}
heads = [Hd(0.0, "-$100!", "red", 270), Hd(T(1), "মাত্র 1%!", "white", 120, "sub"),
         Hd(T(10), "কে খেল?", "white", 170), Hd(T(13), "Leverage সাপ!", "green", 180),
         Hd(T(15), "সাপটা বলল...", "white", 150), Hd(T(17), "$100 দিয়ে", "yellow", 170), Hd(T(20), "$10,000 trade!", "yellow", 170),
         Hd(T(24), "Rafi ভাবল...", "white", 150), Hd(T(26), "+1% উঠলেই", "green", 170), Hd(T(29), "+$100 লাভ!", "green", 190),
         Hd(T(32), "কিন্তু...", "white", 170), Hd(T(35), "উল্টো দিকে!", "red", 180), Hd(T(37), "মাত্র -1%", "red", 200),
         Hd(T(40), "ব্যস!", "white", 190), Hd(T(41), "LIQUIDATION!", "red", 170),
         Hd(T(44), "SAVE করুন!", "yellow", 190), Hd(T(47), "কাজে লাগবে", "white", 100, "sub"),
         Hd(T(49), "আসল সত্য?", "yellow", 180), Hd(T(51), "সাপের বিষ...", "white", 170),
         Hd(B["porer"], "বড় position-এ!", "ink", 150, y=900), Hd(B["flip_end"], "বড় position!", "green", 170),
         Hd(T(57), "প্রতি trade-এ", "white", 150), Hd(T(60), "2%-এর বেশি", "yellow", 170), Hd(T(63), "RISK না!", "red", 200),
         Hd(T(65), "Leverage কম!", "yellow", 170), Hd(T(67), "Stop loss আগে!", "green", 160),
         Hd(T(70), "সাপ আর", "white", 160), Hd(T(72), "কামড়াতে পারবে না!", "green", 130),
         Hd(T(75), "আপনি কি", "white", 150), Hd(T(77), "Liquidation খেয়েছেন?", "yellow", 120),
         Hd(T(79), "কমেন্টে লিখুন!", "yellow", 160), Hd(T(81), "হ্যাঁ অথবা না", "white", 110, "sub"),
         Hd(T(84), "পরের পর্বে...", "white", 160), Hd(T(87), "Revenge ষাঁড়!", "red", 180), Hd(T(87) + 0.3, "DAY 3", "white", 110, "sub"),
         Hd(T(89), "আমার সাথে শিখুন", "white", 140), Hd(T(97), "JOIN করুন!", "yellow", 190)]
spec = {"duration": dur, "voice": "voice.mp3", "voice_delay": D, "scenes": S, "beats": B, "heads": heads, "rafi": rafi, "cam": cam,
        "bg": bg, "rafi_front": ["hook"], "flips": [[B["porer"], B["flip_end"]]], "red_flashes": [0.5, B["liq"]],
        "punches": [0.5, T(13), T(20), T(29), T(37), B["liq"], T(63), B["bounce"], T(87), T(97)],
        "shakes": [0.5, T(9), B["liq"], T(42), B["bite"]],
        "flashes": cuts[1:-1],
        "sfx": [[0.0, "swoosh_up", -10], [0.5, "impact", -10], [T(3), "drop", -12], [T(9), "impact", -12], [T(10), "heartbeat", -12],
                [T(13), "glitch", -12], [B["ek100"], "riser", -16], [B["das"], "ding_hi", -13], [T(22), "pop", -12],
                [B["plus1"], "pop", -12], [B["labh"], "ding", -12], [T(32), "heartbeat", -10], [B["ulto"], "drop", -12],
                [B["matro"], "heartbeat", -10], [B["liqline"], "drop", -11], [B["liq"], "impact", -9], [T(44), "ding_hi", -13],
                [T(49), "chime", -15], [B["porer"], "glitch", -12], [B["porer"], "impact", -13], [B["risk"], "pop", -12],
                [T(63), "impact", -12], [B["lev"], "click", -11], [B["stop"], "pop", -12], [B["bounce"], "impact", -11],
                [B["bounce"] + 0.3, "swoosh_up", -12], [B["comment"], "pop", -13], [B["typed"], "click", -12],
                [B["typed_end"] + 0.2, "pop", -12], [T(84), "heartbeat", -12], [B["bull"], "impact", -12], [T(89), "swoosh_up", -14],
                [B["j_now"], "ding_hi", -13], [B["j_now"], "impact", -14], [B["j_link"], "pop", -12]],
        "sfx2": [[0.25, "rattle", -12], [0.5, "hiss", -10], [T(13) - 0.1, "hiss", -9], [T(13) + 0.5, "rattle", -13],
                 [T(22), "coins", -12], [B["labh"] + 0.1, "coins", -11], [B["liq"], "alarm", -12], [B["liq"] + 0.4, "laugh", -14],
                 [B["bite"] - 0.2, "hiss", -10], [B["bounce"], "clang", -10], [B["bounce"] + 0.3, "laugh_scared", -13],
                 [B["bull"], "snort", -9]]}
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for k, v in S.items(): print(k, [round(x, 2) for x in v])
print("dur", dur)
