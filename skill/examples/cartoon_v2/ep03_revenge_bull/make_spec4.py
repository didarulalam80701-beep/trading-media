"""Video 23: Revenge bull, DAY 3/30 (teased in DAY 2). Teaser for DAY 4 (Signal fox).
Scores: hook 9 (-$350 + angry Rafi in fire in 1 s), curiosity 9 ('ke korallo?'), clarity 9 (-50, -100, -200 ladder), example 9,
facts 9 (stop after 2 losses, journal, normal size), retention 9, length 9 (~37 s story), CTA 9.
# R1 open loop 'ke korallo?' answered by the bull; R2 a number in every scene (500 -> 150); R3 save CTA at ~40%;
# R4 pause before the truth; R5 villain grows angrier each loss; R6 twist lime flip 'shudhu taka ney!' at ~57%;
# R7 payoff (bull falls asleep) + comment CTA + next-episode loop (Signal fox)."""
import json
d = json.load(open("words.json")); D = 0.12
w = d["words"]; T = lambda i: round(w[i][1] + D, 3)
dur = round(w[-1][2] + D + 1.0, 2)
c = lambda i: T(i) - 0.06
names = ["hook", "name", "offer", "trade1", "quad", "loss2", "save", "truth", "rule", "calm", "cta", "next", "join"]
cuts = [0, c(10), c(15), c(23), c(28), c(35), c(39), c(46), c(56), c(65), c(75), c(85), c(90), dur]
S = {n: [cuts[i], cuts[i + 1]] for i, n in enumerate(names)}
B = {"b50": T(1), "agun": T(5), "tinsho": T(9), "rev": T(13), "ekhoni": T(17), "dabol": T(20), "dhukl": T(24), "ek100": T(25),
     "rage": T(30), "char": T(33), "loss": T(36), "dui": T(37), "save": T(39), "market": T(48), "rag": T(50),
     "porer": T(53) - 0.05, "flip_end": T(55) + 0.45, "x1": T(57), "x2": T(59), "bondho": T(64), "cha": T(65), "journal": T(67),
     "normal": T(70), "thanda": T(74), "comment": T(80), "typed": T(82) - 0.1, "typed_end": T(82) + 0.35, "fox": T(88),
     "j_now": T(98), "j_link": T(104)}
st = lambda n: S[n][0]
R = lambda t, pose, face, x, by, sc, **k: dict(t=round(t, 3), pose=pose, face=face, x=x, by=by, sc=sc, **k)
rafi = [R(0, "phone", "angry", 330, 1880, 1.0), R(T(6), "reach", "angry", 330, 1880, 1.0, nophone=True),
        R(T(9), "head", "shock", 330, 1880, 1.0, shake=True),
        R(st("name"), "head", "worried", 250, 1890, 0.85, tween=False),
        R(st("offer"), "point", "angry", 230, 1900, 0.68, tween=False),
        R(st("trade1"), "phone", "angry", 260, 1900, 0.8, tween=False), R(B["ek100"], "head", "shock", 260, 1900, 0.8, shake=True),
        R(st("quad"), "reach", "angry", 230, 1900, 0.65, tween=False, nophone=True),
        R(st("loss2"), "head", "shock", 240, 1900, 0.8, tween=False, shake=True), R(T(38) + 0.2, "stand", "sad", 240, 1900, 0.8),
        R(st("save"), "point", "happy", 230, 1890, 0.85, tween=False),
        R(st("truth"), "think", "worried", 230, 1880, 0.8, tween=False), R(B["flip_end"], "cheer", "happy", 230, 1880, 0.8),
        R(st("rule"), "point", "happy", 230, 1905, 0.68, tween=False),
        R(st("calm"), "stand", "happy", 250, 1900, 0.72, tween=False), R(B["thanda"], "cheer", "happy", 250, 1900, 0.72),
        R(st("cta"), "point", "happy", 250, 1890, 0.8, tween=False),
        dict(t=st("next"), hide=True),
        R(st("join"), "point", "happy", 880, 1905, 0.5, tween=False, flip=True)]
cam = {"hook": [[0, 1.4, 560, 1060], [0.9, 1.12, 540, 980], [4.5, 1.2, 540, 960]],
       "name": [[0, 1.1, 560, 960], [1.4, 1.4, 700, 900], [2.8, 1.45, 700, 900]],
       "offer": [[0, 1.1, 540, 980], [4, 1.2, 620, 1000]],
       "trade1": [[0, 1.05, 540, 1000], [0.8, 1.1, 500, 1050], [3.5, 1.12, 500, 1050]],
       "quad": [[0, 1.1, 600, 1000], [3.5, 1.25, 600, 1100]],
       "loss2": [[0, 1.05, 540, 1000], [0.6, 1.1, 500, 1050], [3.5, 1.14, 500, 1050]],
       "save": [[0, 1.1, 480, 960], [6, 1.2, 600, 960]],
       "truth": [[0, 1.2, 420, 1100], [8, 1.1, 540, 1000]],
       "rule": [[0, 1.1, 540, 960], [8, 1.15, 540, 980]],
       "calm": [[0, 1.1, 540, 1000], [10, 1.18, 560, 1050]],
       "cta": [[0, 1.1, 540, 960], [9, 1.15, 560, 960]],
       "next": [[0, 1.1, 560, 1050], [5, 1.3, 540, 1050]],
       "join": [[0, 1.1, 540, 960], [8, 1.12, 540, 960]]}
bg = {"hook": "street", "name": "dark", "offer": "street", "trade1": "dark", "quad": "street", "loss2": "dark", "save": "street",
      "truth": "street", "rule": "street", "calm": "street", "cta": "street", "next": "dark", "join": "street"}
Y1, Y2 = 370, 545
def Hd(t, text, color="yellow", size=150, slot="main", y=None):
    return {"t": round(t, 3), "text": text, "color": color, "size": size, "slot": slot, "y": y or (Y1 if slot == "main" else Y2)}
heads = [Hd(0.0, "-$350!", "red", 270), Hd(T(1), "-$50 থেকে শুরু", "white", 105, "sub"),
         Hd(T(3), "রেগে আগুন!", "red", 190), Hd(T(6), "তারপর...", "white", 170), Hd(T(8), "আরো -$300!", "red", 200),
         Hd(T(10), "কে করাল?", "white", 170), Hd(T(13), "Revenge ষাঁড়!", "red", 180),
         Hd(T(15), "ষাঁড়টা বলল...", "white", 150), Hd(T(17), "এখনই আবার!", "yellow", 170), Hd(T(20), "ডাবল LOT!", "red", 190),
         Hd(T(23), "Rafi ঢুকল...", "white", 150), Hd(T(25), "-$100!", "red", 230),
         Hd(T(28), "আরো রাগ!", "red", 190), Hd(T(32), "এবার 4 গুণ!", "yellow", 180),
         Hd(T(35), "আবার loss!", "red", 180), Hd(T(37), "-$200!", "red", 240),
         Hd(T(39), "SAVE করুন!", "yellow", 190), Hd(T(42), "রাগের দিনে কাজে লাগবে", "white", 90, "sub"),
         Hd(T(46), "আসল সত্য?", "yellow", 180), Hd(T(48), "Market আপনার রাগ", "white", 120), Hd(T(51), "চেনে না...", "white", 170),
         Hd(B["porer"], "শুধু টাকা নেয়!", "ink", 150, y=900), Hd(B["flip_end"], "শুধু টাকা নেয়!", "green", 150),
         Hd(T(56), "নিয়ম:", "yellow", 170), Hd(T(57), "পরপর 2 loss?", "white", 160), Hd(T(61), "আজ trading বন্ধ!", "red", 150),
         Hd(T(65), "চা খান", "yellow", 180), Hd(T(67), "Journal লিখুন", "white", 150), Hd(T(69), "কাল normal size", "green", 140),
         Hd(T(73), "ষাঁড় ঠান্ডা!", "green", 170),
         Hd(T(75), "আপনি কি", "white", 150), Hd(T(77), "Revenge trade করেছেন?", "yellow", 110),
         Hd(T(80), "কমেন্টে লিখুন!", "yellow", 160), Hd(T(82), "হ্যাঁ অথবা না", "white", 110, "sub"),
         Hd(T(85), "পরের পর্বে...", "white", 160), Hd(T(88), "Signal শেয়াল!", "red", 180), Hd(T(88) + 0.3, "DAY 4", "white", 110, "sub"),
         Hd(T(90), "আমার সাথে শিখুন", "white", 140), Hd(T(98), "JOIN করুন!", "yellow", 190)]
spec = {"duration": dur, "voice": "voice.mp3", "voice_delay": D, "scenes": S, "beats": B, "heads": heads, "rafi": rafi, "cam": cam,
        "bg": bg, "rafi_front": ["hook"], "flips": [[B["porer"], B["flip_end"]]], "red_flashes": [B["tinsho"], B["ek100"], B["dui"]],
        "punches": [0.3, T(9), T(13), T(20), T(25), B["char"], T(37), T(64), B["thanda"], T(88), T(98)],
        "shakes": [B["tinsho"], B["ek100"], B["char"], B["dui"]],
        "flashes": cuts[1:-1],
        "sfx": [[0.0, "swoosh_up", -10], [0.3, "impact", -10], [T(1), "drop", -12], [T(9), "impact", -11], [T(10), "heartbeat", -12],
                [T(13), "glitch", -12], [B["ekhoni"], "riser", -16], [B["dabol"], "impact", -12], [T(24), "pop", -12],
                [B["ek100"], "drop", -11], [B["rage"], "heartbeat", -11], [B["char"], "impact", -10],
                [T(35), "heartbeat", -10], [B["dui"], "impact", -9], [T(39), "ding_hi", -13],
                [T(46), "chime", -15], [B["porer"], "glitch", -12], [B["porer"], "impact", -13], [B["x1"], "pop", -12],
                [B["x2"], "pop", -12], [B["bondho"], "impact", -12], [B["cha"], "pop", -13], [B["journal"], "click", -11],
                [B["normal"], "ding", -13], [B["thanda"], "chime", -13], [B["comment"], "pop", -13], [B["typed"], "click", -12],
                [B["typed_end"] + 0.2, "pop", -12], [T(85), "heartbeat", -12], [B["fox"], "impact", -12], [T(90), "swoosh_up", -14],
                [B["j_now"], "ding_hi", -13], [B["j_now"], "impact", -14], [B["j_link"], "pop", -12]],
        "sfx2": [[0.1, "fire", -14], [T(9), "coins", -13], [T(13) - 0.1, "snort", -8], [T(14), "stomp", -10],
                 [B["dabol"] + 0.1, "snort", -11], [B["ek100"] + 0.2, "alarm", -15], [B["rage"] - 0.1, "snort", -9],
                 [B["char"] - 0.5, "stomp", -10], [B["char"] - 0.25, "stomp", -9], [B["char"], "fire", -13],
                 [B["dui"], "alarm", -13], [B["dui"] + 0.4, "laugh", -15], [B["thanda"] + 0.1, "snore", -12], [B["fox"], "laugh", -16]]}
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for k, v in S.items(): print(k, [round(x, 2) for x in v])
print("dur", dur)
