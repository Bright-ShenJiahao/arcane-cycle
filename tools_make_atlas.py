# 用法: python3 make_atlas.py <宝可梦素材目录> <图鉴编号> <输出目录>
# 把 Walk.png (40x40 一格, 6列x8行, 行=下/右下/右/右上/上/左上/左/左下) 整格裁出, 不切碎, 按荒野法师 atlas 格式输出
import sys, json
from PIL import Image
src, dex, out = sys.argv[1], sys.argv[2], sys.argv[3]
W = Image.open(f"{src}/{dex}/Walk.png").convert("RGBA")
C = 40
rows = {"front": 0, "side": 2, "back": 4}
# 脚底基线: 取所有帧不透明像素最低处
bot = 0
for r in rows.values():
    for c in range(6):
        bb = W.crop((c*C, r*C, c*C+C, r*C+C)).getbbox()
        if bb: bot = max(bot, bb[3])
anim = {"idle": [0, 0], "run": [0, 1, 2, 3, 4, 5], "cast": [0, 0], "charge": [0, 0], "roll": [1, 3, 5], "hurt": [0], "dead": [0]}
atlas = Image.new("RGBA", (C*6*1, C*3), (0, 0, 0, 0))
j = {"ui": {"portrait": [[0, 0, C, C, 20, bot]]}}
for i, (d, r) in enumerate(rows.items()):
    for c in range(6):
        atlas.paste(W.crop((c*C, r*C, c*C+C, r*C+C)), (c*C, i*C))
    j[d] = {a: [[cols_c*C, i*C, C, C, 20, bot] for cols_c in cols] for a, cols in anim.items()}
atlas.save(f"{out}/atlas.png")
json.dump(j, open(f"{out}/atlas.json", "w"))
print("ok baseline", bot)
