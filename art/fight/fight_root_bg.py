"""Root chakra FIGHT background, built from the approved stage bg v7 (stages/root-chakra/depth.py, round 25).
Same layers, any width: x positions scale with SX = W/360, then the frame is cropped around the floor line.
Usage: python3 fight_root_bg.py OUT.png WIDTH OUT_HEIGHT FLOOR_IN_OUTPUT
  portrait:  270 640 404   landscape: 600 300 180"""
import sys, math, random
from PIL import Image
OUT = sys.argv[1]; W, HOUT, FLOUT = map(int, sys.argv[2:5]); ROUND = 25
VAR, SEED = "plates", 3
H = 640
SX = W / 360
def X(v): return int(round(v * SX))
random.seed(SEED)
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
INK = hx("1b1733")
SH, MD, DK, BS, BR, OR, GL, LT = map(hx, ["4a1030", "7a1838", "a01c3c", "e8303a", "ff6a3d", "ff9e4f", "ffd27a", "fff3c4"])
RAMP = [SH, MD, DK, BS, BR, OR, GL, LT]
# haze ramp (far -> shifts toward the sky's peach and the alien's lavender)
HZ0, HZ1, HZ2, HZ3, VL, FG = map(hx, ["ffe6b8", "f9b892", "e8959a", "c47a9f", "8a4f8f", "2a0c24"])
B4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
img = Image.new("RGB", (W, H), SH); px = img.load()
def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: px[x, y] = c
def dith(x, y, t): return t * 16 > B4[y % 4][x % 4]
def up(c, n=1):
    i = RAMP.index(c) if c in RAMP else 0
    return RAMP[min(len(RAMP) - 1, i + n)]
def down(c, n=1):
    i = RAMP.index(c) if c in RAMP else 0
    return RAMP[max(0, i - n)]
def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: put(x, y, c)
def bnoise(seed, sc):
    g = {}
    def lat(i, j):
        k = (i, j)
        if k not in g: g[k] = random.Random(hash((seed, i, j, 99))).random()
        return g[k]
    def f(x, y):
        x /= sc; y /= sc; i, j = math.floor(x), math.floor(y); u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        a, b, c, d = lat(i, j), lat(i + 1, j), lat(i, j + 1), lat(i + 1, j + 1)
        return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v
    return f
BRN = random.Random(SEED * 13 + 5)
b1, b2, b3 = bnoise(SEED + 20, 40), bnoise(SEED + 21, 13), bnoise(SEED + 22, 5)
def bfbm(x, y): return 0.55 * b1(x, y) + 0.3 * b2(x, y) + 0.15 * b3(x, y)
CX, CY, HOR, FL = W // 2, 300, 330, 404
SUNY = 292 if ROUND >= 6 else 300

# ---------- SKY ----------
if ROUND >= 5:   # stronger value gradient: deep top, blazing horizon band
    sky = [SH, MD, DK, BS, BR, OR, GL, HZ0, LT]
    for y in range(HOR + 40):
        f = min(0.999, (y / (HOR + 4))) ** 1.15 * (len(sky) - 1)
        i = int(f); t = f - i
        for x in range(W):
            px[x, y] = sky[i + 1] if (i + 1 < len(sky) and dith(x, y, t)) else sky[i]
else:
    sky = [MD, DK, BS, BR, OR, GL]
    for y in range(HOR + 40):
        f = min(0.999, (y / (HOR + 10))) ** 0.9 * (len(sky) - 1)
        i = int(f); t = f - i
        for x in range(W):
            px[x, y] = sky[i + 1] if (i + 1 < len(sky) and dith(x, y, t)) else sky[i]
SKYL = sky
def lift(c, n=1):
    if c in SKYL: return SKYL[min(len(SKYL) - 1, SKYL.index(c) + n)]
    return up(c, n)
for y in range(HOR + 20):
    for x in range(W):
        a = math.atan2(y - SUNY, x - CX); d = math.hypot(x - CX, y - SUNY)
        wob = (b2(a * 40, 0) - 0.5) * 0.5
        if d > 40 and int((a + math.pi + wob) / (2 * math.pi) * 22) % 2 == 0:
            fade = max(0.0, 1 - (d - 40) / 300)
            if dith(x, y, fade * (0.6 if ROUND >= 5 else 0.8)): px[x, y] = lift(px[x, y])
for y in range(SUNY - 90, SUNY + 40):
    for x in range(CX - 90, CX + 90):
        d = math.hypot(x - CX, (y - SUNY) * 1.1)
        if d < 90 and 0 <= x < W and 0 <= y < H and dith(x, y, (1 - d / 90) * 0.9): px[x, y] = lift(px[x, y])
disc(CX, SUNY, 30, GL if ROUND < 5 else HZ0); disc(CX, SUNY, 24, LT)

# clouds: far ones merge into the sky (low contrast), nearer high ones get contrast (round 13)
for y in range(20, 280):
    for x in range(W):
        v = bfbm(x * 0.35, y * 2.2)
        band = math.sin(y / 23 + b1(x, y) * 3)
        if v > 0.60 and band > 0.1:
            c = px[x, y]
            if ROUND >= 13:
                near = y < 140
                if v > 0.66: c = (lift(c, 2) if near else lift(c))
                elif dith(x, y, (v - 0.60) / 0.06) and near: c = lift(c)
                if near and v > 0.7 and bfbm(x * 0.35, (y + 2) * 2.2) <= 0.62: c = down(c) if c in RAMP else DK   # dark cloud bellies up high
            else:
                if v > 0.66: c = lift(c, 2) if (y > 150 and b3(x, y) > 0.45) else lift(c)
                elif dith(x, y, (v - 0.60) / 0.06): c = lift(c)
            px[x, y] = c

# far birds (round 18)
if ROUND >= 18:
    for (bx, by, s) in [(X(a), b, c) for a, b, c in [(70, 150, 1), (84, 158, 1), (250, 120, 2), (262, 128, 1), (230, 180, 1)]]:
        c = HZ3 if s == 1 else VL
        put(bx, by, c); put(bx - 1, by - 1, c); put(bx + 1, by - 1, c)
        if s == 2: put(bx - 2, by - 1, c); put(bx + 2, by - 1, c); put(bx - 3, by, c); put(bx + 3, by, c)

# ---------- DISTANT PEAKS (round 6): palest, one dominant peak ----------
def haze_fade(tops, ybot, col_to, depth=16):
    # base of a layer dissolves into haze (round 4)
    for x in range(W):
        for y in range(max(tops[x], ybot - depth), ybot):
            t = 1 - (ybot - y) / depth
            if dith(x, y, t * 0.9): put(x, y, col_to)
if ROUND >= 6:
    nz = bnoise(SEED + 80, 26); tops = []
    for x in range(W):
        peak = max(0, 1 - abs(x - X(262)) / 70) ** 1.6 * 44 + max(0, 1 - abs(x - X(70)) / 50) ** 1.5 * 20
        tops.append(int(312 - peak - nz(x, 0) * 14))
    for x in range(W):
        for y in range(tops[x], 334):
            slope = tops[min(W - 1, x + 1)] - tops[max(0, x - 1)]
            c = HZ0
            if slope < 0 and y < tops[x] + 40 and dith(x, y, 0.6): c = HZ1   # shade side away from the sun... light from centre
            put(x, y, c)
        put(x, tops[x], LT)
    haze_fade(tops, 334, LT, 12)

# ---------- MESA LAYERS ----------
def mesa(base, amp, sc, seed, cols, plateau=0.0, strata=True, gullies=True, rimc=None, ybot=FL + 4, cut=None):
    nz = bnoise(seed, sc); nz2 = bnoise(seed + 1, sc / 3); nz3 = bnoise(seed + 2, 3)
    tops = []
    for x in range(W):
        v = nz(x, 0) * 0.85 + nz2(x, 0) * 0.15
        if plateau and v > plateau: v = plateau + (v - plateau) * 0.25
        tt = int(base - v * amp + (nz3(x, 0) - 0.5) * 1.5)
        if cut is not None and v < cut: tt = ybot + 1      # isolated buttes only
        tops.append(tt)
    fill, lit, dark, rim = cols
    for x in range(W):
        t = tops[x]
        slope = tops[min(W - 1, x + 2)] - tops[max(0, x - 2)]
        sunward = (x < CX and slope > 0) or (x >= CX and slope < 0)   # faces toward the sun (backlit scene)
        if t > ybot: continue
        for y in range(t, ybot):
            c = fill; dd = y - t
            if ROUND >= 8:
                if sunward and dd < 20 and dith(x, y, 0.9 - dd / 24): c = lit
                elif not sunward and abs(slope) > 1 and dd < 26:
                    if ROUND >= 25 and rimc in (LT, HZ0):   # far layers: flat shade, no streaky dither
                        if dd < 10: c = dark
                    elif dith(x, y, 0.8 - dd / 34): c = dark
            else:
                if slope > 1 and dd < 26 and dith(x, y, 0.85 - dd / 40): c = lit
                elif slope < -1 and dd < 26 and dith(x, y, 0.75 - dd / 40): c = dark
            if gullies and nz3(x * 2.2, y * 0.15) > 0.72 and dd > 2: c = dark
            if strata:
                sy = y + (nz2(x, y * 3) - 0.5) * 14
                if abs((sy % 13) - 6) < 0.5 and dd > 5 and nz(x * 3, y) > 0.4: c = dark
            put(x, y, c)
        if t > ybot: continue
        put(x, t, rimc or rim)
        if ROUND >= 8 and rimc and (sunward or abs(x - CX) < 60): put(x, t + 1, rimc)   # backlit rim glow
    return tops

if ROUND >= 1:   # far mesas in haze colours
    far_cols = (HZ1, HZ0, HZ2, HZ0)
else:
    far_cols = (OR, GL, BR, GL)
if ROUND >= 2: mid_cols = (HZ2, HZ1, HZ3, HZ0)
else: mid_cols = (BR, OR, BS, GL)
if ROUND >= 3: near_cols = (DK, BS, VL if ROUND >= 8 else MD, OR)
else: near_cols = (BS, BR, DK, OR)
detail = ROUND < 7
t_far = mesa(318, 70, 70, SEED + 30, far_cols, plateau=0.62, strata=False, gullies=detail, rimc=LT if ROUND >= 8 else None, ybot=346)
if ROUND >= 4: haze_fade(t_far, 346, HZ0, 18)
t_mid = mesa(334, 46, 44, SEED + 31, mid_cols, plateau=0.6, strata=detail, gullies=detail, rimc=HZ0 if ROUND >= 8 else None, ybot=362)
if ROUND >= 4: haze_fade(t_mid, 362, HZ1, 16)

# ---------- RECEDING GROUND PLANES (round 9-10) between mid mesas and near band ----------
plane_rows = []
if ROUND >= 9:
    planes = [(346, 356, HZ1, HZ0, 1), (356, 368, HZ2, HZ1, 2), (368, 384, BS if ROUND >= 3 else BR, BR, 3)]
    for (y0, y1, c, cl, sc) in planes:
        for y in range(y0, y1 + 1):
            for x in range(W):
                if dith(x, y, 0.15 if y == y0 else 0): put(x, y, cl)
                else: put(x, y, c)
        for x in range(W): put(x, y0, cl)
        plane_rows.append((y0, y1, c, sc))
    # tiny rock spires on far planes, bigger on near planes (round 10)
    if ROUND >= 10:
        for (y0, y1, c, sc) in plane_rows:
            for k in range(6 + sc * 2):
                x = BRN.randrange(W); hgt = BRN.randint(1, 2) * sc + sc; w = max(1, sc // 2 + BRN.randint(0, sc - 1))
                base = BRN.randint(y0 + 1, y1)
                dcol = {1: HZ2, 2: HZ3, 3: VL}[sc]
                lcol = {1: HZ0, 2: HZ1, 3: BR}[sc]
                for yy in range(base - hgt, base + 1):
                    ww = int(w * (yy - (base - hgt)) / max(1, hgt)) + 0
                    for xx in range(x - ww, x + ww + 1): put(xx, yy, lcol if xx < x else dcol)
            if ROUND >= 19:   # long shadows toward the viewer (backlit)
                pass

if ROUND >= 9:
    mesa(386, 44, 36, SEED + 32, near_cols, strata=True, gullies=True, rimc=GL if ROUND >= 8 else None, ybot=390, cut=0.55)
else:
    mesa(348, 34, 30, SEED + 32, near_cols, rimc=GL if ROUND >= 8 else None)

# ---------- MONOLITHS: scale by depth (round 11) ----------
def stone(x0, top, w, slant, base, cols, glyph=True):
    fill, lit, ink = cols
    for x in range(x0, x0 + w):
        t = top + (x - x0) * slant // w
        for y in range(t, base):
            put(x, y, ink if x in (x0, x0 + w - 1) or y == t else (lit if x < x0 + max(1, w // 4) else fill))
    if glyph:
        rs = random.Random(x0)
        for gy in range(top + 6, base - 10, 6):
            g = rs.choice([[(0,0),(1,0),(0,1)], [(0,0),(0,1),(0,2)], [(0,0),(1,1)], [(1,0),(0,1),(1,2)], [(0,0),(1,0),(1,1),(0,2)]])
            for dx, dy in g: put(x0 + w // 2 - 1 + dx, gy + dy, GL)
    return (x0, base, w, top)
mono = []
if ROUND >= 11:
    mono.append(stone(X(132), 330, 3, 1, 350, (HZ2, HZ0, HZ3), glyph=False))
    mono.append(stone(X(140), 338, 2, 0, 352, (HZ2, HZ0, HZ3), glyph=False))
    mono.append(stone(X(226), 324, 5, -1, 364, (HZ3, HZ1, VL), glyph=False))
    mono.append(stone(X(232), 334, 3, 1, 365, (HZ3, HZ1, VL), glyph=False))
    mono.append(stone(X(286), 296, 10, -4, 388, (DK, BR, INK)))
    mono.append(stone(X(300), 316, 6, 3, 388, (DK, BR, INK)))
else:
    for (x0, top, w, sl) in [(104, 300, 9, 4), (118, 320, 5, -3), (240, 294, 10, -5), (256, 314, 6, 3)]:
        stone(x0, top, w, sl, FL, (DK, BR, INK))
if ROUND >= 19:   # long cast shadows from monoliths toward the viewer
    for (x0, base, w, top) in mono:
        L = (base - top) // 3
        for k in range(L):
            for xx in range(x0 + k // 3, x0 + w + k // 3):
                y = base + k // 2
                c = px[max(0,min(W-1,xx)), min(H-1,y)]
                sh = {HZ1: HZ2, HZ2: HZ3, BS: DK, BR: BS, HZ0: HZ1, DK: MD}.get(c)
                if sh and dith(xx, y, 0.75): put(xx, y, sh)

# ---------- NEAR BAND / FOOTHILLS ----------
nb = bnoise(SEED + 40, 28)
ntop = [int((378 if ROUND >= 9 else 366) - nb(x, 0) * (14 if ROUND >= 9 else 22) - b3(x, 9) * 4) for x in range(W)]
pts = [(BRN.uniform(0, W), BRN.uniform(340, FL)) for _ in range(70)]
for x in range(W):
    for y in range(ntop[x], FL + 4):
        wx, wy = x + (b3(x, y) - 0.5) * 5, y + (b3(y, x) - 0.5) * 5
        ds = sorted((math.hypot(wx - p[0], (wy - p[1]) * 1.6), k) for k, p in enumerate(pts))[:2]
        if ROUND >= 20:   # two tones by distance: upper part hazier
            c = (DK if bfbm(x, y) > 0.45 else MD) if y > ntop[x] + 8 else (BS if bfbm(x, y) > 0.5 else DK)
        else:
            c = DK if bfbm(x, y) > 0.45 else MD
        if ds[1][0] - ds[0][0] < 1.3: c = down(c) if c != MD else SH
        elif y < ntop[x] + 3: c = BS
        put(x, y, c)
    put(x, ntop[x], INK); put(x, ntop[x] + 1, GL if ROUND >= 8 else BR)
def boulder(cx, cy, r, seed):
    rr = random.Random(seed); n = 9
    rad = [r * rr.uniform(0.75, 1.15) for _ in range(n)]
    for y in range(cy - r - 2, cy + 1):
        for x in range(cx - r - 3, cx + r + 4):
            a = math.atan2(y - cy, (x - cx) / 1.3) % (2 * math.pi)
            i = int(a / (2 * math.pi) * n); t = a / (2 * math.pi) * n - i
            R0 = rad[i] * (1 - t) + rad[(i + 1) % n] * t
            d = math.hypot((x - cx) / 1.3, y - cy)
            if d <= R0:
                if ROUND >= 8:   # backlit: rim on the sun side top, body in shadow
                    sun_dx = 1 if cx < CX else -1
                    lit = ((x - cx) / 1.3 * sun_dx - (y - cy)) / (R0 + 0.01)
                    c = INK if d > R0 - 1 or y == cy else (GL if lit > 0.85 else BR if lit > 0.55 else DK if lit > -0.2 else MD)
                else:
                    lit = -((x - cx) / 1.3 + (y - cy)) / (R0 + 0.01)
                    c = INK if d > R0 - 1 or y == cy else (GL if lit > 0.75 else BR if lit > 0.2 else BS if lit > -0.4 else DK)
                put(x, y, c)
for k in range(6):
    bx = BRN.choice([BRN.randrange(8, 40), BRN.randrange(X(120), W - 8)])
    boulder(bx, ntop[bx] + BRN.randint(6, 18), BRN.randint(6, 11), SEED + k)

# ---------- FLOATING ISLANDS: far ones hazed and smaller (round 12) ----------
def island(cx, cy, w, h, seed, far=False):
    rr = random.Random(seed); nz = bnoise(seed, 6)
    cA, cB, cTop, cTop2, cInk = (HZ2, HZ3, HZ0, HZ1, VL) if far else (BS, DK, GL, OR, INK)
    for x in range(cx - w, cx + w + 1):
        u = (x - cx) / w
        depth = int(h * (1 - abs(u) ** 1.6) * (0.75 + nz(x, 0) * 0.5))
        top = cy + int((nz(x, 5) - 0.5) * 2)
        for y in range(top, cy + max(2, depth)):
            c = cA if x < cx - w // 3 else cB
            if y < top + 3: c = cTop if y == top + 1 else cTop2
            elif not far and (y + int(nz(x, y) * 6)) % 5 == 0: c = down(c)
            put(x, y, c)
        put(x, top, cInk); put(x, cy + max(2, depth), cInk)
    for _ in range(rr.randint(3, 5)):
        x, y = cx + rr.randint(-w // 2, w // 2), cy + h - 3
        L = rr.randint(10, 34) // (2 if far else 1); a = math.pi / 2
        for k in range(L):
            put(int(x), int(y), cB); put(int(x) + 1, int(y), cInk)
            a += rr.gauss(0, 0.2); a = a * 0.8 + math.pi / 2 * 0.2
            x += math.cos(a) * 0.6; y += 1
if ROUND >= 12:
    island(X(298), 236, 10, 7, SEED + 63, far=True)
    island(X(84), 214, 8, 6, SEED + 64, far=True)
    island(X(46), 250, 26, 18, SEED + 61); island(X(318), 170, 30, 20, SEED + 62)
else:
    island(52, 236, 22, 16, SEED + 61); island(312, 200, 26, 18, SEED + 62); island(298, 286, 12, 9, SEED + 63)

# ---------- LIGHT SHAFTS (round 14) ----------
if ROUND >= 14:
    for (ax, w_) in [(150, 10), (205, 14), (118, 6)]:
        for y in range(SUNY, FL):
            for x in range(W):
                # shaft fans from the sun downward/outward
                t = (y - SUNY) / (FL - SUNY)
                cxs = CX + (ax - 180) * SX * t * 3.2
                if abs(x - cxs) < w_ * (0.4 + t) and dith(x, y, 0.35 * (1 - t)):
                    c = px[x, y]
                    if c in RAMP and c not in (INK,): px[x, y] = up(c)
                    elif c in (HZ2, HZ3): px[x, y] = HZ1
                    elif c == HZ1: px[x, y] = HZ0

# ---------- ARCH ROOTS: nearest plane -> darkest, highest contrast (round 16) ----------
def root(x0, y0, x1, y1, bend, thick, seed):
    rr = random.Random(seed)
    pts = []
    n = 500
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * bend[0] + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * bend[1] + t * t * y1
        pts.append((x, y, max(1.5, thick * (1 - t * 0.85)), t))
    for x, y, r, t in pts: disc(int(x), int(y), int(r) + 1, INK)
    near = ROUND >= 16
    for x, y, r, t in pts:
        ri = int(r)
        for yy in range(int(y) - ri, int(y) + ri + 1):
            for xx in range(int(x) - ri, int(x) + ri + 1):
                dx, dy = xx - x, yy - y
                if dx * dx + dy * dy <= r * r:
                    if near:   # backlit: dark body, hot rim on the side facing the sun
                        sx = 1 if x < CX else -1
                        l = (dx * sx - dy * 0.3) / (r + 0.01)
                        c = GL if l > 0.75 else (BS if l > 0.45 else (MD if l > -0.4 else SH))
                    else:
                        l = -(dx + dy) / (r + 0.01)
                        c = BR if l > 0.6 else (BS if l > -0.3 else DK)
                    if r > 3 and abs(round(dx + dy) % 4) == 0 and b3(xx * 2, yy * 2) > 0.45: c = down(c) if c in RAMP else c
                    put(xx, yy, c)
    for k in range(rr.randint(4, 6)):
        x, y, r, t = pts[rr.randrange(40, n - 120)]
        disc(int(x), int(y), max(1, int(r * 0.35)), INK); disc(int(x), int(y), max(1, int(r * 0.35)) - 1 if r > 5 else 0, OR)
    for k in range(rr.randint(4, 7)):
        x, y, r, t = pts[rr.randrange(60, n - 60)]
        a = math.pi / 2 + rr.uniform(-0.5, 0.5); L = rr.randint(8, 26)
        for i in range(L):
            put(int(x), int(y), SH if near else DK); put(int(x) + 1, int(y), INK)
            a += rr.gauss(0, 0.25); a = a * 0.85 + math.pi / 2 * 0.15
            x += math.cos(a) * 0.7; y += 1
th = 1.35 if ROUND >= 16 else 1.0
root(-14, FL + 6, X(150), -6, (-10, 120), int(11 * th), SEED + 70)
root(W + 14, FL + 6, X(210), -6, (W + 10, 110), int(12 * th), SEED + 71)

# ================= GROUND (randomized) =================
R = random.Random(SEED * 7 + 1)
def vnoise(seed, sc):
    g = {}
    def lat(i, j):
        k = (i, j)
        if k not in g: g[k] = random.Random(hash((seed, i, j))).random()
        return g[k]
    def f(x, y):
        x /= sc; y /= sc; i, j = math.floor(x), math.floor(y); u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        a, b, c, d = lat(i, j), lat(i + 1, j), lat(i, j + 1), lat(i + 1, j + 1)
        return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v
    return f
n1, n2, n3 = vnoise(SEED, 23), vnoise(SEED + 1, 9), vnoise(SEED + 2, 4)
def fbm(x, y): return 0.55 * n1(x, y) + 0.3 * n2(x, y) + 0.15 * n3(x, y)

# surface line: irregular, with small bumps and dips
surf = []
for x in range(W):
    surf.append(FL + int(round((n1(x, 0) - 0.5) * 6 + (n3(x, 3) - 0.5) * 2)))

# depth ramp: base color by depth + noise (no straight bands)
DEPTH = [BS, DK, MD, SH]
def base_col(x, y):
    d = (y - surf[x]) / (H - FL)
    v = d * 3.2 + (fbm(x, y) - 0.5) * 0.9
    i = max(0, min(3, int(v)))
    t = v - int(v)
    if i < 3 and t > 0.82 and dith(x, y, (t - 0.82) / 0.18): i += 1
    return DEPTH[i]

plate = {}
if VAR == "plates":
    # jittered Voronoi rock plates, bigger near the top, smaller deeper
    pts = []
    y = FL + 4
    while y < H + 20:
        sz = 34 - (y - FL) * 0.06 + R.random() * 10
        x = R.uniform(-10, 10)
        while x < W + 20:
            pts.append((x + R.uniform(-sz * 0.4, sz * 0.4), y + R.uniform(-sz * 0.35, sz * 0.35)))
            x += sz * R.uniform(0.7, 1.4)
        y += sz * R.uniform(0.55, 0.9)
    grid = {}
    for k, (px_, py_) in enumerate(pts): grid.setdefault((int(px_ // 32), int(py_ // 32)), []).append(k)
    def nearest(x, y):
        best = [(1e9, -1), (1e9, -1)]
        gx, gy = int(x // 32), int(y // 32)
        for i in range(gx - 2, gx + 3):
            for j in range(gy - 2, gy + 3):
                for k in grid.get((i, j), []):
                    # warp distance with noise so edges wobble
                    d = math.hypot(x - pts[k][0], (y - pts[k][1]) * 1.25)
                    if d < best[0][0]: best = [(d, k), best[0]]
                    elif d < best[1][0]: best[1] = (d, k)
        return best
    for y in range(FL - 4, H):
        for x in range(W):
            if y < surf[x]: continue
            wx = x + (n2(x, y) - 0.5) * 6; wy = y + (n2(y, x) - 0.5) * 6
            (d1, k1), (d2, k2) = nearest(wx, wy)
            plate[(x, y)] = (k1, d2 - d1)

glow = vnoise(SEED + 9, 14)
for x in range(W):
    put(x, surf[x] - 1, INK)
    for y in range(surf[x], H):
        d = y - surf[x]
        c = base_col(x, y)
        if d < 2: c = GL
        elif d < 3: c = OR
        elif d < 5 + int(n3(x, 0) * 4): c = BR
        if VAR == "plates" and d >= 3:
            k, gap = plate[(x, y)]
            if gap < 1.6:   # crack
                thr = 0.86 - (d / (H - FL)) * 0.22
                c = GL if glow(x, y) > thr else (SH if c in (MD, SH) else MD)
                if c == GL and glow(x, y) > thr + 0.08: c = LT
            else:
                kul = plate.get((x - 1, y - 1), (k, 9))[0]
                kdr = plate.get((x + 1, y + 1), (k, 9))[0]
                if kul != k and d > 5: c = up(c)            # lit top-left bevel
                elif kdr != k: c = RAMP[max(0, RAMP.index(c) - 1)]  # shaded bottom-right
        px[x, y] = c

# pebbles and embedded stones
for _ in range(38 if VAR == "plates" else 60):
    x, y = R.randrange(W), R.randrange(FL + 8, H - 4)
    r = R.choice([1, 1, 2, 2, 3])
    c = px[x, y]
    for yy in range(y - r, y + r + 1):
        for xx in range(x - r - 1, x + r + 2):
            if ((xx - x) / (r + 1)) ** 2 + ((yy - y) / max(r, 1)) ** 2 <= 1:
                put(xx, yy, up(c) if yy < y else c if yy == y else RAMP[max(0, RAMP.index(c) - 1)])

# meandering roots: random walk with angle drift, branching, tapering
def grow(x, y, ang, th, life, depth):
    for i in range(life):
        r = th * (1 - i / life) ** 0.8
        if r < 0.9: return
        ri = int(math.ceil(r))
        for yy in range(int(y) - ri - 1, int(y) + ri + 2):
            for xx in range(int(x) - ri - 1, int(x) + ri + 2):
                dd = math.hypot(xx - x, yy - y)
                if dd <= r + 0.7 and dd > r - 0.2 and px[min(W-1,max(0,xx)), min(H-1,max(0,yy))] not in (BR, BS, DK, MD, OR) or False: pass
        # outline then fill
        for yy in range(int(y) - ri - 1, int(y) + ri + 2):
            for xx in range(int(x) - ri - 1, int(x) + ri + 2):
                dd = math.hypot(xx - x, yy - y)
                if dd <= r + 1 and 0 <= yy < H and yy >= surf[max(0, min(W - 1, xx))]:
                    if dd <= r: put(xx, yy, BR if (xx - x) + (yy - y) < -r * 0.3 else DK)
                    elif px[max(0,min(W-1,xx)), yy] not in (BR, DK): put(xx, yy, INK)
        ang += R.gauss(0, 0.18)
        ang = ang * 0.92 + (math.pi / 2) * 0.08          # gravity: drift toward down
        x += math.cos(ang); y += math.sin(ang) * 0.9
        if y >= H or x < -5 or x > W + 5: return
        if depth < 2 and R.random() < 0.03 and r > 1.8:
            grow(x, y, ang + R.choice([-1, 1]) * R.uniform(0.5, 1.1), r * 0.7, int(life * R.uniform(0.3, 0.6)), depth + 1)
        
n_roots = 6 if VAR == "plates" else 11
for i in range(n_roots):
    x0 = (i + R.random()) * W / n_roots
    grow(x0, surf[int(min(W - 1, x0))] + 2, math.pi / 2 + R.uniform(-0.9, 0.9), R.uniform(2.5, 4.2), R.randint(120, 260), 0)

if VAR == "strata":
    # fossils: spirals (ammonite) and a ribcage, one ramp step lighter than surroundings
    for _ in range(3):
        cx, cy = R.randrange(30, W - 30), R.randrange(FL + 50, H - 30)
        for i in range(140):
            t = i / 140 * 2.6 * 2 * math.pi; rr = 1 + i / 140 * 8
            x, y = int(cx + math.cos(t) * rr), int(cy + math.sin(t) * rr)
            put(x, y, up(px[x, y]) if 0 <= x < W and 0 <= y < H else GL)
    # glowing crystal clusters embedded
    for _ in range(5):
        cx, cy = R.randrange(20, W - 20), R.randrange(FL + 30, H - 20)
        for k in range(R.randint(2, 4)):
            a = R.uniform(-2.4, -0.7); L = R.randint(5, 11)
            for s_ in range(L):
                w_ = max(0, int((L - s_) / 4))
                for o in range(-w_ - 1, w_ + 2):
                    x = int(cx + math.cos(a) * s_ - math.sin(a) * o); y = int(cy + math.sin(a) * s_ + math.cos(a) * o)
                    put(x, y, INK if abs(o) == w_ + 1 else (LT if o < 0 else GL))
    # warm glow seeping from below at random spots (soft dithered halos)
    for _ in range(4):
        cx, cy = R.randrange(W), R.randrange(FL + 60, H)
        for y in range(cy - 22, cy + 22):
            for x in range(cx - 22, cx + 22):
                if 0 <= x < W and 0 <= y < H:
                    dd = math.hypot(x - cx, y - cy) / 22
                    if dd < 1 and dith(x, y, (1 - dd) * 0.5) and px[x, y] in (MD, SH, DK): px[x, y] = up(px[x, y])

# surface details: crystals and grass-like root hairs, randomized
for _ in range(R.randint(4, 7)):
    x, h = R.randrange(80, W - 40), R.randint(4, 12)
    lean = R.choice([-1, 0, 1])
    for k in range(h):
        w = max(0, (h - k) // 3); xo = x + (lean * k) // 4
        for dx in range(-w - 1, w + 2):
            put(xo + dx, surf[x] - k, INK if abs(dx) == w + 1 else (LT if dx < 0 else GL))
    put(x + (lean * h) // 4, surf[x] - h, INK)
for x in range(W):
    if R.random() < 0.08:
        for k in range(R.randint(1, 3)): put(x, surf[x] - 1 - k, DK if k else INK)


if ROUND < 17:
    for _ in range(60):
        x, y = random.randrange(W), random.randrange(10, FL - 10)
        put(x, y, random.choice([LT, GL, LT]))

# ---------- FOREGROUND FRAMING (round 15): big dark outcrops cut by the frame ----------
if ROUND >= 15:
    def outcrop(side, seed):
        nz = bnoise(seed, 20); nz2 = bnoise(seed + 1, 6)
        top = FL - 34
        for y in range(top, H):
            ramp_in = min(1.0, (y - top) / 30)              # rounded top
            w = (20 + nz(0, y) * 14 + nz2(0, y) * 4) * (ramp_in ** 0.5)
            for d in range(0, int(w) + 2):
                x = d if side == 0 else W - 1 - d
                if d < w - 1:
                    rim = (w - d) < 3 and y < FL + 24       # sun-facing rim
                    c = (OR if side == 1 else BS) if rim else ((FG if (ROUND < 25 or dith(x, y, (nz(x, y) - 0.5) * 3)) else SH) if nz(x, y) > 0.55 else SH)
                    put(x, y, c)
                elif d < w: put(x, y, INK)
    outcrop(0, SEED + 90); outcrop(1, SEED + 91)

# contact shadow under the alien (round 21)
SHADOW = ROUND >= 21

# dust motes scaled by depth (round 17)
if ROUND >= 17:
    rr = random.Random(SEED + 95)
    for _ in range(40):   # far: 1px pale
        put(rr.randrange(W), rr.randrange(250, 380), HZ0)
    for _ in range(14):   # near: 2x2 bright with dim halo
        x, y = rr.randrange(20, W - 20), rr.randrange(150, FL - 10)
        for dx, dy in ((0,0),(1,0),(0,1),(1,1)): put(x + dx, y + dy, LT)
        for dx, dy in ((-1,0),(2,0),(0,-1),(1,-1),(0,2),(1,2),(-1,1),(2,1)): put(x + dx, y + dy, GL)

# vignette: darken the top corners to pull focus to the middle (round 24)
if ROUND >= 24:
    for y in range(0, 200):
        for x in range(W):
            d = min(x, W - 1 - x)
            t = (1 - y / 200) * max(0, 1 - d / 120)
            if dith(x, y, t * 0.9):
                c = px[x, y]
                if c in RAMP: px[x, y] = down(c)


top = FL - FLOUT
assert 0 <= top and top + HOUT <= H, "crop out of range"
img.crop((0, top, W, top + HOUT)).save(OUT)
print(OUT, W, "x", HOUT, "floor", FLOUT, "colors", len(set(img.get_flattened_data())))
