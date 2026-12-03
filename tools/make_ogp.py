import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
W, H, LEFT = 1200, 630, 500
paper, ink, sub, suou, rule = "#F6F1E6", "#2B2620", "#6E6455", "#8E354A", "#D8CDB8"
im = Image.new("RGB", (W, H), paper)
b = Image.open(src).convert("RGB")
# 右側に絵（高さ630に合わせて中央を切り出す）
s = H / b.height
b = b.resize((round(b.width * s), H), Image.LANCZOS)
cw = W - LEFT
x0 = (b.width - cw) // 2
im.paste(b.crop((x0, 0, x0 + cw, H)), (LEFT, 0))
d = ImageDraw.Draw(im)
d.line([(LEFT, 0), (LEFT, H)], fill=rule, width=2)
def f(path, size, idx):
    return ImageFont.truetype(path, size, index=idx)
serif = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
sans = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
# ttc の中の JP を探す
def jp(path, size):
    for i in range(10):
        try:
            ft = ImageFont.truetype(path, size, index=i)
        except OSError:
            break
        if "JP" in ft.getname()[0]:
            return ft
    return ImageFont.truetype(path, size)
x = 56
d.text((x, 150), "Sarashina", font=jp(serif, 66), fill=ink)
d.text((x, 232), "帖", font=jp(serif, 110), fill=suou)
d.line([(x, 382), (x + 60, 382)], fill=suou, width=3)
for i, t in enumerate(["国産AI「Sarashina」を", "知るための帖"]):
    d.text((x, 404 + i * 44), t, font=jp(sans, 30), fill=ink)
d.text((x, 548), "個人の情報サイト（非公式）", font=jp(sans, 22), fill=sub)
im.save(out, quality=88, optimize=True, progressive=True)  # 出力は .jpg にする
print(im.size)
