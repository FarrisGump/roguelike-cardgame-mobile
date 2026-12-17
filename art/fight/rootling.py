"""Rootling: the first root-realm enemy. A cracked boulder with one eye, gold-veined like the stage ground,
walking on four root legs. 64x64 frames: walk x4, idle x2, attack x3 (wind-up, lunge, recover), hurt x1.
Faces left (toward the alien). Usage: python3 rootling.py OUT_SHEET.png [PREVIEW.png]"""
import sys, math, random
from PIL import Image
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
INK = hx("1b1733"); VOID = hx("0d0c1e")
SH, MD, DK, BS, BR, OR, GL, LT = map(hx, ["4a1030", "7a1838", "a01c3c", "e8303a", "ff6a3d", "ff9e4f", "ffd27a", "fff3c4"])
S = 64
rng = random.Random(4)
# rock plates on the body: jittered points (in body-local coords, unit circle)
PTS = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(14)]
def plate(u, v):
    ds = sorted((math.hypot(u - a, (v - b) * 1.2), k) for k, (a, b) in enumerate(PTS))
    return ds[0][1], ds[1][0] - ds[0][0]

def frame(bob=0, legs=(0, 0, 0, 0), lean=0, squash=0.0, eye=1.0, hurt=False, mouth=0):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); px = im.load()
    def put(x, y, c):
        if 0 <= x < S and 0 <= y < S: px[x, y] = c
    cx, cy = 32 + lean, 34 + bob
    rx, ry = 17 + squash * 2, 14 - squash * 2
    # --- root legs (behind body): 4 tendrils from the underside, feet planted at y=61
    roots = []
    for k, (bx, off) in enumerate(zip((-11, -4, 4, 11), legs)):
        sx, sy = cx + bx, cy + ry - 3
        fx, fy = cx + bx * 1.45 + off * 3, 61 - max(0, off) * 2 * (k % 2 == 0) - max(0, -off) * 2 * (k % 2 == 1)
        mid = ((sx + fx) / 2 + ((bx > 0) * 2 - 1) * 5, (sy + fy) / 2 - 5)   # knee arches outward like a root
        pts = []
        for i in range(24):
            t = i / 23
            x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mid[0] + t * t * fx
            y = (1 - t) ** 2 * sy + 2 * (1 - t) * t * mid[1] + t * t * fy
            pts.append((x, y, 2.8 - t * 1.6 + 0.4 * math.sin(t * 9 + k)))
        roots.append(pts)
    for pts in roots:
        for x, y, r in pts:
            for yy in range(int(y - r - 1), int(y + r + 2)):
                for xx in range(int(x - r - 1), int(x + r + 2)):
                    if (xx - x) ** 2 + (yy - y) ** 2 <= (r + 1) ** 2 and px[xx % S, yy % S][3] == 0: put(xx, yy, INK)
    for pts in roots:
        for x, y, r in pts:
            for yy in range(int(y - r), int(y + r + 1)):
                for xx in range(int(x - r), int(x + r + 1)):
                    d = (xx - x) ** 2 + (yy - y) ** 2
                    if d <= r * r: put(xx, yy, BS if (xx - x) + (yy - y) < -r * 0.5 else (DK if (yy + k) % 5 else MD))
        tx, ty, _ = pts[-1]
        put(int(tx) - 1, int(ty) + 1, INK); put(int(tx) + 1, int(ty) + 1, INK)   # little toe roots
    # --- body: lumpy boulder with rock plates, lit top-left, gold veins in the cracks
    lump = [1 + 0.08 * math.sin(a * 3 + 1) + 0.05 * math.sin(a * 5) for a in range(0, 1)]
    body = {}
    for y in range(int(cy - ry - 3), int(cy + ry + 2)):
        for x in range(int(cx - rx - 3), int(cx + rx + 3)):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            a = math.atan2(v, u)
            R = 1 + 0.07 * math.sin(a * 3 + 1) + 0.05 * math.sin(a * 5 + 2)
            if v > 0.55: R *= 0.97                     # flatter belly
            if u * u + v * v <= R * R: body[(x, y)] = (u, v)
    for (x, y), (u, v) in body.items():
        k, gap = plate(u, v)
        lit = -(u * 0.7 + v * 0.8)
        c = BR if lit > 0.75 else BS if lit > 0.2 else DK if lit > -0.45 else MD
        if gap < 0.045: c = GL if lit > -0.2 else OR             # thin glowing vein
        elif plate(u - 1.0 / rx, v - 1.0 / ry)[0] != k: c = {MD: DK, DK: BS, BS: BR, BR: OR}.get(c, c)   # 1px lit bevel
        elif plate(u + 1.0 / rx, v + 1.0 / ry)[0] != k: c = {BR: BS, BS: DK, DK: MD, MD: SH}.get(c, c)   # 1px shade
        if hurt: c = LT if c not in (GL, OR) else LT
        put(x, y, c)
    for (x, y) in body:                                       # outline
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in body and px[(x + dx) % S, (y + dy) % S][3] == 0 or (x + dx, y + dy) not in body and px[(x + dx) % S, (y + dy) % S] in (BS, DK):
                put(x + dx, y + dy, INK)
    # --- crystals growing on top (like the stage's surface crystals)
    for (ox, h, lean_) in ((-6, 7, -1), (-1, 10, 0), (5, 6, 1)):
        bx = int(cx + ox); top_y = min(y for (x, y) in body if x == bx) + 1
        for kk in range(h):
            w = max(0, (h - kk) // 3); xo = bx + (lean_ * kk) // 3
            for dx in range(-w - 1, w + 2):
                put(xo + dx, top_y - kk, INK if abs(dx) == w + 1 else ((LT if dx < 0 else GL) if not hurt else LT))
        put(bx + (lean_ * h) // 3, top_y - h, INK)
    # --- the eye: big, looking left at the alien
    ex, ey = int(cx - 6), int(cy - 2)
    er = 5
    for y in range(ey - er - 1, ey + er + 2):
        for x in range(ex - er - 1, ex + er + 2):
            d = math.hypot((x - ex) / 1.15, y - ey)
            if d <= er + 1: put(x, y, INK)
    hh = max(0.0, eye) * er
    for y in range(ey - er, ey + er + 1):
        for x in range(ex - er, ex + er + 1):
            d = math.hypot((x - ex) / 1.15, y - ey)
            if d <= er and abs(y - ey) <= hh: put(x, y, LT if (x - ex) + (y - ey) < 2 else GL)
    if eye > 0.3:
        for y in range(ey - 3, ey + 4):                         # slit pupil
            put(ex - 2, y, VOID); 
            if abs(y - ey) < 2: put(ex - 3, y, VOID)
        put(ex + 1, ey - 2, (255, 255, 255, 255))
    else:
        for x in range(ex - er, ex + er + 1): put(x, ey, INK)
    # --- mouth crack: a jagged grin that opens to attack
    if mouth:
        for x in range(ex - 3, ex + 9):
            yy = ey + 7 + (x % 2)
            for m in range(mouth + 1): put(x, yy + m, VOID if m else INK)
            if mouth > 1 and x % 3 == 0: put(x, yy + 1, LT)
    return im

frames = []
for i in range(4):                       # walk
    ph = i / 4 * 2 * math.pi
    s = math.sin(ph)
    frames.append(frame(bob=-1 if i % 2 else 0, legs=(s, -s, s, -s), lean=0))
frames.append(frame(bob=0)); frames.append(frame(bob=1, squash=0.4))       # idle
frames.append(frame(bob=1, lean=3, squash=0.8, mouth=1))                     # wind-up (leans back)
frames.append(frame(bob=-2, lean=-5, legs=(-1, 1, -1, 1), squash=-0.3, mouth=3))   # lunge
frames.append(frame(bob=0, lean=-1, mouth=1))                                # recover
frames.append(frame(bob=0, lean=2, eye=0.1, hurt=True))                      # hurt flash
sheet = Image.new('RGBA', (S * len(frames), S))
for i, f in enumerate(frames): sheet.paste(f, (i * S, 0))
sheet.save(sys.argv[1]); print(len(frames), 'frames')
if len(sys.argv) > 2:
    pv = Image.new('RGBA', sheet.size, (122, 24, 56, 255)); pv.alpha_composite(sheet)
    pv.resize((sheet.width * 4, S * 4), Image.NEAREST).save(sys.argv[2])
