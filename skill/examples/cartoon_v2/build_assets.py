"""Run once in the work folder (after copying this example there): draws the street layers (L_far/mid/near/vig.png),
ghost frames (ghost/<mood>_<phase>.png), bg_street.png, ghost_evil.png, ghost_scared.png and an empty sprites/ dir."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import art2
L = art2.LAYERS
for k, im in L.items():
    im.resize((1620, 2880), Image.LANCZOS).save(f"L_{k}.png")
comp = L["far"].copy(); comp.alpha_composite(L["mid"]); comp.alpha_composite(L["near"]); comp.alpha_composite(L["vig"])
comp.convert("RGB").resize((1080, 1920), Image.LANCZOS).save("bg_street.png")
os.makedirs("ghost", exist_ok=True); os.makedirs("sprites", exist_ok=True)
for m in ("evil", "laugh", "scared"):
    for p in range(8):
        g = art2.ghost(m, p * 2 * math.pi / 8); g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(f"ghost/{m}_{p}.png")
Image.open("ghost/evil_0.png").save("ghost_evil.png"); Image.open("ghost/scared_0.png").save("ghost_scared.png")
print("assets ok")
