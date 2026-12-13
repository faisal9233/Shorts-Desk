"""Painted backgrounds for the kids studio. Each background is (far layer RGB, near layer RGBA); the far layer moves slower."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from .rig import OUTL

W, H = 1920, 1080
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONT = os.path.join(HERE, "Fredoka.ttf")
FONT2 = FONT
_fc = {}
random.seed(11)

def font(sz, f=FONT):
    if (sz, f) not in _fc: _fc[(sz, f)] = ImageFont.truetype(f, sz)
    return _fc[(sz, f)]
def grad(top, bot, w, h):
    g = np.linspace(0, 1, h)[:, None]; arr = (np.array(top) * (1 - g) + np.array(bot) * g).astype(np.uint8)
    return Image.fromarray(np.repeat(arr[:, None, :], w, 1).reshape(h, w, 3))
def flower(dr, x, y, col, r=9):
    for a in range(5):
        ang = a * 2 * math.pi / 5 + r; dr.ellipse((x + r * 1.1 * math.cos(ang) - r, y + r * 1.1 * math.sin(ang) - r, x + r * 1.1 * math.cos(ang) + r, y + r * 1.1 * math.sin(ang) + r), fill=col)
    dr.ellipse((x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7), fill=(255, 190, 40))
def cloud_img(sc):
    im = Image.new("RGBA", (int(440 * sc), int(240 * sc)), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    blobs = [(110, 140, 80), (210, 105, 100), (310, 140, 75), (200, 160, 80)]
    for (cx, cy, r) in blobs: dr.ellipse(((cx - r) * sc, (cy - r + 8) * sc, (cx + r) * sc, (cy + r + 8) * sc), fill=(205, 225, 245, 255))
    for (cx, cy, r) in blobs: dr.ellipse(((cx - r) * sc, (cy - r) * sc, (cx + r) * sc, (cy + r) * sc), fill=(255, 255, 255, 255))
    return im
CLOUDS = [cloud_img(s_) for s_ in (0.5, 0.65, 0.8)]
def shade_ground(im, y0, top, bot):
    g = grad(top, bot, im.width, im.height - y0); im.paste(g, (0, y0))
def soft_shadow(im, box, a=60):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse(box, fill=(30, 50, 20, a))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
def tree(im, x, top, col=(85, 170, 85), r=140, trunk_bot=800, fruit=None, nf=0):
    soft_shadow(im, (x - r * 1.2, trunk_bot - 25, x + r * 1.2, trunk_bot + 25))
    dr = ImageDraw.Draw(im)
    dr.polygon([(x - 34, trunk_bot), (x - 24, top + r * 0.5), (x + 24, top + r * 0.5), (x + 34, trunk_bot)], fill=(150, 100, 62), outline=OUTL, width=5)
    dr.line((x + 8, trunk_bot - 30, x + 12, top + r * 0.8), fill=(125, 82, 50), width=6)
    blobs = [(0, 0, r), (-r * 0.75, r * 0.45, r * 0.8), (r * 0.75, r * 0.45, r * 0.8), (0, r * 0.7, r * 0.85), (-r * 0.4, -r * 0.35, r * 0.7), (r * 0.45, -r * 0.3, r * 0.7)]
    for (dx, dy, rr) in blobs: dr.ellipse((x + dx - rr - 5, top + dy - rr - 5, x + dx + rr + 5, top + dy + rr + 5), fill=OUTL)
    dk = tuple(int(v * 0.8) for v in col)
    for (dx, dy, rr) in blobs: dr.ellipse((x + dx - rr, top + dy - rr, x + dx + rr, top + dy + rr), fill=dk)
    for (dx, dy, rr) in blobs: dr.ellipse((x + dx - rr * 0.92 - rr * 0.08, top + dy - rr * 0.95 - rr * 0.08, x + dx + rr * 0.85, top + dy + rr * 0.8), fill=col)
    for (dx, dy, rr) in blobs[:3]: dr.ellipse((x + dx - rr * 0.55, top + dy - rr * 0.65, x + dx, top + dy - rr * 0.2), fill=tuple(min(255, v + 35) for v in col))
    rnd = random.Random(x)
    for _ in range(nf):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, r * 1.25); fx, fy = x + rr * math.cos(a), top + r * 0.3 + rr * 0.75 * math.sin(a)
        dr.ellipse((fx - 24, fy - 22, fx + 24, fy + 24), fill=fruit, outline=OUTL, width=4); dr.ellipse((fx - 13, fy - 12, fx - 3, fy - 2), fill=(255, 220, 220))
        dr.line((fx, fy - 22, fx + 4, fy - 34), fill=(110, 70, 40), width=5)
def hills(dr, ww, y, cols, n=8, seed=0):
    rnd = random.Random(y + seed)
    for i in range(n):
        cx = i * ww / (n - 1) + rnd.randint(-120, 120); r = rnd.randint(450, 700)
        dr.ellipse((cx - r, y, cx + r, y + r * 0.9), fill=rnd.choice(cols), outline=tuple(max(0, v - 25) for v in cols[0]), width=4)
def grass_tufts(dr, x0, x1, y0, y1, n, col):
    for _ in range(n):
        x, y = random.randint(x0, x1), random.randint(y0, y1)
        for a in (-1, 0, 1): dr.line((x, y, x + a * 9, y - 16 - abs(a) * -4), fill=col, width=4)
WS = 2400

# Each background = (far layer RGB, near layer RGBA). Far moves slower (parallax).
def far_sky(sky, hc, horizon, seed=0):
    im = grad(sky[0], sky[1], WS, H); dr = ImageDraw.Draw(im)
    hills(dr, WS, horizon - 250, [tint(c_, 0.25) for c_ in hc], 7, seed + 1)
    hills(dr, WS, horizon - 200, list(hc), 8, seed)
    return im
def tint(c_, k): return tuple(int(v + (255 - v) * k) for v in c_)
def near_ground(grass, horizon):
    im = Image.new("RGBA", (WS, H), (0, 0, 0, 0))
    g = grad(tuple(min(255, v + 18) for v in grass), tuple(int(v * 0.82) for v in grass), WS, H - horizon).convert("RGBA")
    im.paste(g, (0, horizon)); dr = ImageDraw.Draw(im); dr.line((0, horizon, WS, horizon), fill=tuple(max(0, v - 35) for v in grass), width=5)
    return im, dr

def bg_bed():
    im = Image.new("RGB", (WS, H), (205, 228, 255)); dr = ImageDraw.Draw(im)
    for x in range(0, WS, 90): dr.rectangle((x, 0, x + 40, 760), fill=(214, 234, 255))
    dr.rectangle((0, 760, WS, H), fill=(215, 165, 115))
    g = grad((225, 178, 128), (185, 135, 92), WS, H - 780); im.paste(g, (0, 780)); dr = ImageDraw.Draw(im)
    for x in range(0, WS, 160): dr.line((x, 780, x, H), fill=(180, 130, 88), width=4)
    dr.rectangle((0, 755, WS, 790), fill=(250, 250, 255), outline=OUTL, width=3)
    # window with curtains
    dr.rounded_rectangle((900, 140, 1340, 500), 24, fill=(160, 215, 255), outline="white", width=18)
    dr.ellipse((1160, 180, 1260, 280), fill=(255, 225, 80)); im.paste(CLOUDS[0].convert("RGB"), (930, 280), CLOUDS[0])
    dr.line((1120, 140, 1120, 500), fill="white", width=12); dr.line((900, 320, 1340, 320), fill="white", width=12)
    dr.rounded_rectangle((880, 120, 1360, 520), 30, outline=OUTL, width=5)
    for xa, xb, xc in ((830, 960, 880), (1410, 1280, 1360)):
        dr.polygon([(xa, 100), (xb, 100), (xc, 300), (xa + (40 if xa < 1000 else -40), 560)], fill=(255, 140, 160), outline=OUTL)
    dr.rounded_rectangle((800, 88, 1440, 112), 10, fill=(170, 110, 70), outline=OUTL, width=3)
    # bed
    dr.rounded_rectangle((120, 470, 700, 820), 60, fill=(120, 170, 230), outline=OUTL, width=6)
    dr.ellipse((170, 600, 420, 700), fill="white", outline=OUTL, width=4)
    dr.rounded_rectangle((100, 700, 760, 900), 40, fill=(255, 170, 60), outline=OUTL, width=6)
    for x in range(160, 740, 90):
        for y in range(735, 890, 70): dr.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 220, 150))
    # shelf with toys and a framed picture
    dr.rectangle((1500, 300, 1900, 320), fill=(160, 100, 70), outline=OUTL, width=3)
    for i, col in enumerate([(240, 90, 90), (90, 160, 240), (250, 200, 70), (120, 200, 120), (190, 130, 230)]):
        dr.rectangle((1520 + i * 55, 200 + (i % 2) * 15, 1565 + i * 55, 300), fill=col, outline=OUTL, width=3)
    dr.rounded_rectangle((1520, 420, 1700, 560), 10, fill=(255, 250, 235), outline=(160, 100, 70), width=12)
    dr.polygon([(1545, 540), (1600, 470), (1650, 540)], fill=(110, 190, 110)); dr.ellipse((1640, 445, 1675, 480), fill=(255, 210, 60))
    # easel with white paper
    dr.line((1880, 420, 1790, 900), fill=(160, 100, 70), width=22); dr.line((2120, 420, 2210, 900), fill=(160, 100, 70), width=22)
    dr.line((2000, 420, 2000, 880), fill=(140, 90, 60), width=18)
    dr.rounded_rectangle((1810, 380, 2190, 700), 10, fill=(255, 255, 255), outline=OUTL, width=6)
    dr.rectangle((1800, 700, 2200, 725), fill=(160, 100, 70), outline=OUTL, width=3)
    dr.polygon([(2230, 960), (2360, 960), (2340, 1040), (2250, 1040)], fill=(250, 210, 60), outline=OUTL)
    dr.text((2295, 1000), "TOYS", font=font(26), anchor="mm", fill=OUTL)
    dr.ellipse((900, 900, 1700, 1060), fill=(250, 200, 120), outline=OUTL, width=4); dr.ellipse((980, 925, 1620, 1035), fill=(245, 180, 100))
    # warm window light
    lt = Image.new("RGBA", (WS, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lt)
    ld.polygon([(900, 500), (1340, 500), (1700, 1080), (700, 1080)], fill=(255, 250, 220, 45))
    im = Image.alpha_composite(im.convert("RGBA"), lt.filter(ImageFilter.GaussianBlur(30))).convert("RGB")
    return im, None

def bg_orchard():
    far = far_sky(((110, 190, 255), (215, 240, 255)), ((150, 210, 130), (135, 200, 115)), 780)
    im, dr = near_ground((115, 195, 95), 780)
    for x in range(0, WS, 140): dr.rectangle((x, 690, x + 18, 800), fill=(170, 115, 75), outline=OUTL, width=2)
    dr.rectangle((0, 715, WS, 732), fill=(190, 135, 90), outline=OUTL, width=2); dr.rectangle((0, 760, WS, 777), fill=(190, 135, 90), outline=OUTL, width=2)
    tree(im, 150, 380, r=110, fruit=(230, 50, 50), nf=8)
    tree(im, 2300, 400, r=110, fruit=(230, 50, 50), nf=8)
    tree(im, 1350, 330, r=230, trunk_bot=850, fruit=(235, 45, 45), nf=22)
    dr = ImageDraw.Draw(im)
    for k in range(4): dr.ellipse((1180 + k * 60, 880 + (k % 2) * 15, 1220 + k * 60, 918 + (k % 2) * 15), fill=(235, 45, 45), outline=OUTL, width=3)
    grass_tufts(dr, 0, WS, 820, 1070, 160, (90, 165, 75))
    for _ in range(90): flower(dr, random.randint(0, WS), random.randint(810, 1060), random.choice([(255, 255, 255), (255, 200, 220), (255, 120, 120)]), 8)
    return far, im

def bg_carrot():
    far = far_sky(((110, 190, 255), (215, 240, 255)), ((160, 215, 120), (145, 205, 110)), 780, 3)
    fd = ImageDraw.Draw(far)
    fd.rectangle((300, 520, 620, 780), fill=(250, 230, 200), outline=OUTL, width=5); fd.polygon([(270, 530), (460, 400), (650, 530)], fill=(230, 120, 60), outline=OUTL)
    fd.rectangle((420, 650, 500, 780), fill=(150, 95, 60), outline=OUTL, width=3); fd.rectangle((340, 580, 400, 630), fill=(170, 220, 255), outline=OUTL, width=3)
    im, dr = near_ground((125, 198, 100), 780)
    for row in range(4):
        y = 830 + row * 60
        dr.rounded_rectangle((950 - row * 30, y - 18, WS + 50, y + 22), 20, fill=(150, 100, 60), outline=(110, 70, 40), width=4)
        for x in range(1000 - row * 30, WS, 110):
            if abs(x - 1700) < 40 and row == 1: continue
            dr.polygon([(x - 16, y - 2), (x + 16, y - 2), (x, y + 18)], fill=(255, 140, 40), outline=OUTL)
            for a in (-30, 0, 30): dr.line((x, y - 4, x + a * 0.8, y - 50), fill=(70, 160, 60), width=8)
    dr.rounded_rectangle((60, 880, 360, 960), 20, fill=(250, 170, 60), outline=OUTL, width=5)
    dr.rectangle((200, 960, 220, 1040), fill=(150, 100, 60), outline=OUTL, width=3)
    dr.text((210, 920), "CARROTS", font=font(40), anchor="mm", fill=(255, 255, 255))
    grass_tufts(dr, 0, 900, 800, 1070, 70, (95, 170, 80))
    return far, im

def sunflower_head(dr, x, y, r):
    for a in range(14):
        ang = a * 2 * math.pi / 14
        px, py = x + r * 1.15 * math.cos(ang), y + r * 1.15 * math.sin(ang)
        dr.ellipse((px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42), fill=(255, 205, 25), outline=OUTL, width=3)
    dr.ellipse((x - r * 0.75, y - r * 0.75, x + r * 0.75, y + r * 0.75), fill=(140, 85, 40), outline=OUTL, width=4)
    for k in range(12):
        a = k * 2.4; rr = r * 0.55 * math.sqrt(k / 12); dr.ellipse((x + rr * math.cos(a) - 4, y + rr * math.sin(a) - 4, x + rr * math.cos(a) + 4, y + rr * math.sin(a) + 4), fill=(100, 60, 30))
def bg_sun():
    far = far_sky(((105, 190, 255), (255, 245, 205)), ((170, 215, 110), (150, 205, 100)), 780, 5)
    im, dr = near_ground((130, 200, 95), 780)
    for x in (120, 300, 2250):
        dr.line((x, 600, x, 900), fill=(80, 165, 60), width=12); sunflower_head(dr, x, 600, 40)
    dr.rectangle((2050, 560, 2350, 790), fill=(250, 210, 120), outline=OUTL, width=6)
    dr.polygon([(2020, 570), (2200, 450), (2380, 570)], fill=(200, 80, 70), outline=OUTL); dr.rounded_rectangle((2150, 660, 2250, 790), 40, fill=(120, 80, 50))
    for _ in range(50):
        gx, gy = random.randint(1700, 2300), random.randint(950, 1020); dr.ellipse((gx - 4, gy - 3, gx + 4, gy + 3), fill=(230, 190, 90))
    for _ in range(60): flower(dr, random.randint(0, 900), random.randint(820, 1060), random.choice([(255, 230, 90), (255, 255, 255)]), 8)
    grass_tufts(dr, 0, WS, 820, 1070, 140, (105, 175, 75))
    return far, im
SUNFLOWERS = [(x, 330 + (k % 3) * 45) for k, x in enumerate(range(980, 1720, 120))]
_sf = {}
def sunflower_sprite(ang):
    ang = round(ang)
    if ang not in _sf:
        im = Image.new("RGBA", (200, 700), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.line((100, 100, 104, 700), fill=OUTL, width=20); dr.line((100, 100, 104, 700), fill=(80, 165, 60), width=12)
        dr.ellipse((30, 360, 105, 400), fill=(90, 180, 70), outline=OUTL, width=3); dr.ellipse((108, 430, 183, 470), fill=(90, 180, 70), outline=OUTL, width=3)
        sunflower_head(dr, 100, 100, 62)
        _sf[ang] = im.rotate(ang, center=(102, 700), resample=Image.BICUBIC)
    return _sf[ang]

def bg_meadow():
    far = far_sky(((100, 185, 255), (215, 240, 255)), ((110, 200, 95), (95, 185, 85)), 780, 7)
    im, dr = near_ground((100, 195, 80), 780)
    tree(im, 2200, 330, col=(70, 175, 75), r=210, trunk_bot=830)
    tree(im, 200, 420, col=(80, 180, 85), r=130)
    dr = ImageDraw.Draw(im)
    grass_tufts(dr, 0, WS, 800, 1070, 320, (70, 160, 60))
    for _ in range(40): flower(dr, random.randint(0, WS), random.randint(820, 1060), random.choice([(255, 255, 255), (255, 230, 90)]), 7)
    return far, im

def bg_pond():
    far = far_sky(((60, 150, 250), (190, 230, 255)), ((150, 210, 130), (135, 200, 115)), 780, 9)
    im, dr = near_ground((115, 195, 95), 780)
    dr.ellipse((950, 800, 2500, 1060), fill=(60, 140, 225), outline=OUTL, width=6)
    g = Image.new("RGBA", (WS, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse((1050, 830, 2400, 1030), fill=(95, 175, 245, 255)); gd.ellipse((1200, 840, 2250, 930), fill=(140, 200, 250, 255))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    dr = ImageDraw.Draw(im)
    for (lx, ly) in [(1100, 960), (2150, 880), (2250, 990)]: dr.ellipse((lx - 50, ly - 18, lx + 50, ly + 18), fill=(90, 180, 90), outline=OUTL, width=3)
    dr.ellipse((2130, 862, 2160, 885), fill=(255, 150, 190))
    for rx in range(930, 1050, 25):
        dr.line((rx, 900, rx - 10, 740), fill=(90, 150, 70), width=8); dr.rounded_rectangle((rx - 18, 740, rx - 2, 800), 8, fill=(140, 95, 60))
    for _ in range(30): flower(dr, random.randint(0, 880), random.randint(820, 1060), random.choice([(255, 255, 255), (180, 210, 255)]), 8)
    grass_tufts(dr, 0, 900, 800, 1070, 80, (95, 170, 80))
    return far, im

def palm(dr, x, base, hgt):
    for k in range(10):
        y = base - k * hgt / 10; xx = x + math.sin(k / 10 * 1.2) * 60
        dr.ellipse((xx - 30, y - 30, xx + 30, y + 10), fill=(170, 120, 70), outline=OUTL, width=3)
    tx, ty = x + math.sin(1.2) * 60, base - hgt
    for a in (-160, -125, -90, -55, -20):
        ang = math.radians(a); pts = [(tx, ty)]
        for j in range(1, 6):
            r = j * 45; pts.append((tx + r * math.cos(ang), ty + r * math.sin(ang) * 0.6 + j * j * 6))
        dr.line(pts, fill=OUTL, width=34, joint="curve"); dr.line(pts, fill=(60, 170, 80), width=24, joint="curve")
    for a in (-1, 1): dr.ellipse((tx + a * 20 - 18, ty, tx + a * 20 + 18, ty + 36), fill=(140, 90, 40), outline=OUTL, width=3)
def bg_desert():
    far = grad((255, 180, 130), (255, 235, 190), WS, H); fd = ImageDraw.Draw(far)
    fd.ellipse((300, 120, 520, 340), fill=(255, 240, 150))
    for i, (cx, col) in enumerate([(300, (240, 200, 130)), (1100, (235, 190, 120)), (1900, (240, 200, 130)), (2500, (235, 190, 120))]):
        fd.ellipse((cx - 700, 560, cx + 700, 1200), fill=col, outline=(200, 155, 95), width=4)
    fd.polygon([(1500, 640), (1620, 480), (1740, 640)], fill=(225, 175, 110), outline=(190, 145, 90))
    im, dr = near_ground((245, 210, 140), 800)
    for k in range(12):
        x = random.randint(0, WS); y = random.randint(840, 1060); dr.arc((x - 80, y - 10, x + 80, y + 10), 200, 340, fill=(220, 180, 115), width=4)
    dr.ellipse((1000, 860, 1500, 990), fill=(70, 160, 225), outline=OUTL, width=5); dr.ellipse((1050, 880, 1450, 970), fill=(110, 190, 245))
    palm(dr, 950, 900, 430); palm(dr, 1560, 880, 380); palm(dr, 2250, 860, 420)
    for _ in range(40):
        a = random.uniform(0, 2 * math.pi); x, y = 1250 + 300 * math.cos(a), 925 + 95 * math.sin(a)
        if y < 905: flower(dr, x, y - 10, random.choice([(160, 90, 220), (190, 120, 240), (130, 70, 200)]), 11)
    for _ in range(14): flower(dr, random.randint(1050, 1450), random.randint(990, 1050), random.choice([(160, 90, 220), (190, 120, 240)]), 11)
    for x in (300, 600):
        dr.rounded_rectangle((x - 18, 760, x + 18, 900), 16, fill=(90, 170, 90), outline=OUTL, width=4)
        dr.rounded_rectangle((x - 60, 800, x - 30, 860), 12, fill=(90, 170, 90), outline=OUTL, width=4); dr.line((x - 30, 845, x - 18, 845), fill=(90, 170, 90), width=10)
    return far, im

EASEL_X = 1420
def bg_hill():
    far = grad((110, 195, 255), (225, 245, 255), W, H); fd = ImageDraw.Draw(far)
    hills(fd, W, 560, [(170, 225, 150), (160, 220, 140)], 6, 11)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse((-500, 640, 1100, 1350), fill=(150, 215, 125), outline=OUTL, width=4); dr.ellipse((700, 600, 2500, 1350), fill=(130, 205, 110), outline=OUTL, width=4)
    dr.rectangle((0, 900, W, H), fill=(120, 200, 100))
    grass_tufts(dr, 0, W, 760, 1070, 160, (100, 180, 85))
    for _ in range(70): flower(dr, random.randint(0, W), random.randint(760, 1070), random.choice([(255, 255, 255), (255, 200, 220), (255, 230, 90), (190, 130, 240), (255, 120, 120)]), 8)
    return far, im
