"""ep2_screens.py 결과로 노트북용 야간투시 타임랩스 프레임(nv_00..nv_15.png) 생성. 시스템 python3 + PIL."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageEnhance, ImageOps
D = "/home/user/dejalal/build/ep2/tex"
night = Image.open(f"{D}/nv_night_A.png").convert("RGB")
day = Image.open(f"{D}/nv_day_B.png").convert("RGB")
W, H = night.size
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)
big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 26)


def nv(im, seed):
    g = ImageOps.grayscale(im)
    g = ImageEnhance.Brightness(g).enhance(2.2)
    g = ImageEnhance.Contrast(g).enhance(1.3)
    rnd = random.Random(seed)
    noise = Image.effect_noise((W, H), 40).point(lambda v: v // 3)
    g = ImageChops.add(g, noise, 1.0, -14)
    return Image.merge("RGB", (g.point(lambda v: int(v * 0.35)), g, g.point(lambda v: int(v * 0.45))))


times = ["23:02", "23:48", "00:31", "01:15", "01:58", "02:44", "03:27", "04:09", "04:51", "05:30",
         "05:58", "06:14", "06:31", "06:52", "07:13", "07:35"]
for i, ts in enumerate(times):
    if i < 10:
        im = nv(night, i)
    elif i < 13:
        k = (i - 9) / 4.0
        im = Image.blend(nv(night, i), day, k)
    else:
        im = day.copy()
    # 주사선
    sl = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(sl)
    for y in range(0, H, 3):
        d.line([(0, y), (W, y)], fill=30)
    im = ImageChops.subtract(im, Image.merge("RGB", (sl, sl, sl)))
    d = ImageDraw.Draw(im)
    d.text((14, 10), "CAM-1  STOOP", font=font, fill=(235, 235, 235))
    d.text((W - 150, 10), "● REC", font=font, fill=(255, 40, 30) if i % 2 == 0 else (120, 20, 15))
    d.text((14, H - 34), f"11/03  {ts}:{(i * 17) % 60:02d}", font=font, fill=(235, 235, 235))
    d.text((W - 90, H - 40), "x16", font=big, fill=(255, 230, 80))
    im.save(f"{D}/nv_{i:02d}.png")
print("ok")
