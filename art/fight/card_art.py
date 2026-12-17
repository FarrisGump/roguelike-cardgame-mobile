"""Card frames (one per card type) and card art windows for the root class starter deck.
Frame 64x88 at 1x: cost orb top-left, type-coloured name banner, art window, pale text box.
Art 54x30, painted with the root stage ramp. Usage: python3 card_art.py OUT_DIR"""
import sys, os, math, random
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
INK, VOID = hx("1b1733"), hx("0d0c1e")
LAV = [hx(c) for c in ("3c3a6c", "6d6aa4", "9d9ac8", "c8c4e0", "e6e1ec", "f6f2f1", "ffffff")]
TYPES = {"attack": ("6b2042", "d9577a", "ffb3c1"), "skill": ("24447a", "5f9ee8", "bfe0ff"), "power": ("5a3a7a", "b07ae8", "e8ccff")}
MINT = [hx("1f6b5c"), hx("4fd6a8"), hx("b8ffe0")]
SH, MD, DK, BS, BR, OR, GL, LT = map(hx, ["4a1030", "7a1838", "a01c3c", "e8303a", "ff6a3d", "ff9e4f", "ffd27a", "fff3c4"])
W, H = 64, 88

def frame(kind):
    d, b, l = map(hx, TYPES[kind])
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load()
    def inside(x, y, c=2):
        return not ((x < c and y < c - x) or (x > W - 1 - c and y < c - (W - 1 - x)) or
                    (x < c and H - 1 - y < c - x) or (x > W - 1 - c and H - 1 - y < c - (W - 1 - x)))
    for y in range(H):
        for x in range(W):
            if not inside(x, y): continue
            edge = not (inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1)) or x in (0, W - 1) or y in (0, H - 1)
            if edge: px[x, y] = INK; continue
            c = LAV[3]
            if x == 1 or y == 1: c = LAV[5]                       # lit top-left rim
            elif x == W - 2 or y == H - 2: c = LAV[1]             # shade bottom-right
            elif (x + y) % 2 == 0 and (x < 4 or x > W - 5): c = LAV[2]   # dithered side trim
            px[x, y] = c
    # name banner
    for y in range(4, 15):
        for x in range(3, W - 3):
            px[x, y] = INK if y in (4, 14) or x in (3, W - 4) else (l if y == 5 else d if y == 13 else b)
    # art window
    for y in range(16, 48):
        for x in range(4, W - 4):
            px[x, y] = INK if y in (16, 47) or x in (4, W - 5) else SH
    # type gems between art and text
    for i, x in enumerate((W // 2 - 4, W // 2, W // 2 + 4)):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1: px[x + dx, 49 + dy] = l if (dx, dy) == (0, -1) else b
    # text box
    for y in range(51, 84):
        for x in range(4, W - 4):
            px[x, y] = INK if y in (51, 83) or x in (4, W - 5) else (LAV[5] if y == 52 or x == 5 else LAV[4])
    # cost orb, sits on the corner
    cx, cy, r = 7, 7, 7
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dd = math.hypot(x - cx, y - cy)
            if 0 <= x < W and 0 <= y < H:
                if dd <= r: px[x, y] = MINT[2] if (x - cx) + (y - cy) < -r * 0.8 else MINT[1] if (x - cx) + (y - cy) < r * 0.5 else MINT[0]
                elif dd <= r + 1: px[x, y] = INK
    return im

# ---------- art windows: 54x30 ----------
AW, AH = 54, 30
def canvas():
    im = Image.new("RGBA", (AW, AH), SH); px = im.load()
    B4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    ramp = [MD, DK, BS, BR, OR]
    for y in range(AH):
        f = (1 - y / AH) * (len(ramp) - 1); i = int(f); t = f - i
        for x in range(AW):
            px[x, y] = ramp[min(len(ramp) - 1, i + (1 if t * 16 > B4[y % 4][x % 4] else 0))]
    return im, px
def put(px, x, y, c):
    if 0 <= x < AW and 0 <= y < AH: px[x, y] = c
def disc(px, cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: put(px, x, y, c)
def ground(px, top, cracks=True, seed=1):
    rr = random.Random(seed)
    for x in range(AW):
        t = top + (1 if (x // 7) % 2 else 0)
        for y in range(t, AH):
            put(px, x, y, INK if y == t else (GL if y == t + 1 else DK if (x + y) % 9 else MD))
def outline(px, fillset):
    pts = [(x, y) for y in range(AH) for x in range(AW) if px[x, y] in fillset]
    s = set(pts)
    for x, y in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in s and 0 <= x + dx < AW and 0 <= y + dy < AH and px[x + dx, y + dy] not in fillset: px[x + dx, y + dy] = INK

def art_stomp():
    """A lavender alien foot slamming down, rock chips flying."""
    im, px = canvas(); ground(px, 23)
    FOOT = [LAV[5], LAV[4], LAV[3], LAV[2], LAV[1]]
    for y in range(2, 22):                         # leg capsule
        for x in range(24, 32):
            l = (x - 24) / 8
            put(px, x, y, FOOT[0] if l < 0.25 else FOOT[2] if l < 0.7 else FOOT[3])
    for y in range(16, 23):                        # foot pointing right
        for x in range(22, 40):
            if (x - 31) ** 2 / 81 + (y - 21) ** 2 / 16 <= 1: put(px, x, y, FOOT[1] if y < 19 else FOOT[3])
    outline(px, set(FOOT))
    for i, (dx, dy, s) in enumerate(((-14, -6, 2), (-9, -10, 1), (13, -8, 2), (18, -4, 1), (-18, -2, 1), (20, -11, 1))):
        disc(px, 31 + dx, 22 + dy, s, INK); disc(px, 31 + dx, 22 + dy, max(0, s - 1), OR if i % 2 else GL)
    for x in (12, 14, 46, 48): put(px, x, 19, LT)   # impact lines
    for x in range(8, 48, 6): put(px, x, 24, LT)
    return im
def art_bedrock():
    """Three stacked stone slabs, gold veins, a shield of earth."""
    im, px = canvas(); ground(px, 26)
    slabs = [(13, 19, 41, 25, BS), (15, 12, 39, 18, BR), (18, 5, 36, 11, OR)]
    for x0, y0, x1, y1, c in slabs:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                edge = x in (x0, x1) or y in (y0, y1)
                put(px, x, y, INK if edge else (GL if y == y0 + 1 else c if x < x1 - 3 else DK))
        put(px, (x0 + x1) // 2, y0 + 3, GL); put(px, (x0 + x1) // 2 + 1, y0 + 4, GL)
    for y in range(3, 27):                         # mint shield shimmer either side
        if y % 3: put(px, 9, y, MINT[2]); put(px, 45, y, MINT[2])
    return im
def art_quake():
    """The ground splits; gold light bursts out of a jagged crack."""
    im, px = canvas()
    ground(px, 15)
    x = 4; y = 22; pts = []
    rr = random.Random(3)
    while x < AW - 3:
        pts.append((x, y)); x += 1; y = max(17, min(28, y + rr.choice((-1, 0, 1, 0))))
    for x, y in pts:
        for k in range(-2, 3): put(px, x, y + k, INK if abs(k) == 2 else LT if k == 0 else GL)
        if x % 9 == 0:
            for k in range(1, 7): put(px, x + (k % 2), y - k - 2, GL if k < 4 else OR)
    for (x, y) in ((10, 8), (22, 5), (35, 9), (44, 4)):   # flung boulders
        disc(px, x, y, 2, INK); disc(px, x, y, 1, BR); put(px, x - 1, y - 1, OR)
    return im
def art_stillness():
    """A small seated alien silhouette under a root lotus, rings of calm."""
    im, px = canvas()
    for r, c in ((13, DK), (10, BS), (7, BR)):
        for a in range(0, 360, 4):
            put(px, int(27 + r * math.cos(math.radians(a)) * 1.3), int(16 + r * math.sin(math.radians(a))), c)
    ground(px, 25)
    body = set()
    for y in range(9, 25):
        for x in range(18, 37):
            hd = ((x - 27) / 4.2) ** 2 + ((y - 12) / 3.6) ** 2 <= 1
            tor = 15 <= y <= 21 and abs(x - 27) <= 2 + (y - 15) // 3
            legs = 21 <= y <= 24 and abs(x - 27) <= 8 - (y - 21)
            if hd or tor or legs: body.add((x, y))
    for (x, y) in body: put(px, x, y, LAV[5] if (x - 27) + (y - 12) < -2 else LAV[3])
    put(px, 25, 12, VOID); put(px, 24, 12, VOID); put(px, 29, 12, VOID); put(px, 30, 12, VOID)
    outline(px, {LAV[5], LAV[3], VOID})
    for x in (27,): put(px, x, 4, GL); put(px, x, 3, LT)
    return im

for k in TYPES: frame(k).save(f"{OUT}/card_frame_{k}.png")
for name, fn in (("stomp", art_stomp), ("bedrock", art_bedrock), ("quake", art_quake), ("stillness", art_stillness)):
    fn().save(f"{OUT}/card_art_{name}.png")
# preview
pv = Image.new("RGBA", (4 * (W + 6), H), (40, 30, 70, 255))
for i, (k, a) in enumerate((("attack", "stomp"), ("skill", "bedrock"), ("attack", "quake"), ("skill", "stillness"))):
    f = frame(k); f.alpha_composite(Image.open(f"{OUT}/card_art_{a}.png"), (5, 17)); pv.alpha_composite(f, (i * (W + 6), 0))
pv.resize((pv.width * 5, H * 5), Image.NEAREST).save("/home/user/shots/cards.png")
print("ok")
