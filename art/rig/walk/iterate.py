"""10 compounding clean-up iterations of the physics walk (option 1: body lean 9, head upright).
Each round adds one fix on top of the last, then a pixel checker scores every frame."""
import sys, math, json
sys.path.insert(0, '/home/user/repo/art/rig')
from PIL import Image, ImageDraw
import alien_rig as AR
INV = {v: k for k, v in AR.RGB.items()}
SRC = open('/home/user/rig/walk_phys.py').read().split("if __name__")[0]
GROUND = 62                                   # lowest foot row of the approved sprite
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]

def to_grid(im):
    return [[(INV.get(im.getpixel((x, y))[:3], '?') if im.getpixel((x, y))[3] else '.') for x in range(64)] for y in range(64)]
def to_img(g):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for y in range(64):
        for x in range(64):
            if g[y][x] != '.': im.putpixel((x, y), AR.RGB[g[y][x]] + (255,))
    return im
def nb(g, x, y, d=N4):
    return [g[y + a][x + b] for a, b in d if 0 <= y + a < 64 and 0 <= x + b < 64]
def enclosed_small(g, maxpx=3):
    """enclosed transparent pockets of at most maxpx pixels (real see-through holes); bigger
    pockets are real negative space, like the gap between an arm and the body"""
    out = outside(g); seen = set(); res = []
    for y in range(64):
        for x in range(64):
            if g[y][x] == '.' and not out[y][x] and (x, y) not in seen:
                comp = []; st = [(x, y)]
                while st:
                    a, b = st.pop()
                    if (a, b) in seen or not (0 <= a < 64 and 0 <= b < 64) or g[b][a] != '.': continue
                    seen.add((a, b)); comp.append((a, b)); st += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
                if len(comp) <= maxpx: res += comp
    return res
def outside(g):
    """transparent pixels connected to the canvas border"""
    seen = [[False] * 64 for _ in range(64)]; st = [(x, y) for x in range(64) for y in (0, 63)] + [(x, y) for y in range(64) for x in (0, 63)]
    while st:
        x, y = st.pop()
        if not (0 <= x < 64 and 0 <= y < 64) or seen[y][x] or g[y][x] != '.': continue
        seen[y][x] = True; st += [(x + b, y + a) for a, b in N4]
    return seen

def check(g):
    small = set(enclosed_small(g)); out = outside(g); c = {'stray': 0, 'hole': 0, 'gap': 0, 'speck': 0, 'offpal': 0, 'below': 0, 'noise': 0}
    for y in range(64):
        for x in range(64):
            ch = g[y][x]
            if ch == '?': c['offpal'] += 1
            if ch == '.':
                if (x, y) in small: c['hole'] += 1
                continue
            if y > GROUND: c['below'] += 1
            n4 = nb(g, x, y)
            if len([n for n in nb(g, x, y, N8) if n != '.']) <= 1: c['stray'] += 1   # floating pixel
            if ch != 'O' and any(n == '.' for n in n4): c['gap'] += 1          # skin touching air
            if ch == 'O' and (x, y) not in PROTECT and '.' not in nb(g, x, y, N8) and all(n not in 'OK' for n in n4): c['speck'] += 1
            if (x, y) not in PROTECT and ch not in 'OK.' and all(n != ch for n in nb(g, x, y, N8)) and len(set(nb(g, x, y, N8)) - {'.', 'O'}) <= 2:
                c['noise'] += 1                                                 # lone tone in a flat area
    c['total'] = sum(v for k, v in c.items())
    return c

def fix_stray(g):
    for y in range(64):
        for x in range(64):
            if g[y][x] != '.' and len([n for n in nb(g, x, y, N8) if n != '.']) <= 1: g[y][x] = '.'
def fix_holes(g):
    for x, y in enclosed_small(g):
            if True:
                ns = [n for n in nb(g, x, y, N8) if n not in '.O']
                g[y][x] = max(set(ns), key=ns.count) if ns else 'O'
def fix_specks(g):
    for y in range(64):
        for x in range(64):
            if g[y][x] == 'O' and (x, y) not in PROTECT and '.' not in nb(g, x, y, N8) and all(n not in 'OK' for n in nb(g, x, y)):
                ns = [n for n in nb(g, x, y, N8) if n not in '.O']; g[y][x] = max(set(ns), key=ns.count)
def fix_outline(g):
    add = [(x, y) for y in range(64) for x in range(64) if g[y][x] == '.' and any(n not in '.O' for n in nb(g, x, y))]
    for x, y in add: g[y][x] = 'O'
    for y in range(64):                       # skin still touching air (edge of canvas) -> outline
        for x in range(64):
            if g[y][x] not in '.O' and any(n == '.' for n in nb(g, x, y)): g[y][x] = 'O'
PROTECT = set()
def fix_noise(g):
    src = [r[:] for r in g]
    for y in range(64):
        for x in range(64):
            ch = src[y][x]
            if ch in 'OK.' or (x, y) in PROTECT: continue
            n8 = nb(src, x, y, N8)
            if all(n != ch for n in n8) and len(set(n8) - {'.', 'O'}) <= 2:
                ns = [n for n in n8 if n not in '.O']
                if ns: g[y][x] = max(set(ns), key=ns.count)
def fix_ground(g):
    """nothing below the ground line: lift any foot pixels that sank (shift the column up)"""
    for x in range(64):
        sunk = [y for y in range(GROUND + 1, 64) if g[y][x] != '.']
        if not sunk: continue
        k = max(sunk) - GROUND
        col = [g[y][x] for y in range(64)]
        for y in range(50, 64): g[y][x] = col[y + k] if y + k < 64 else '.'   # feet only, never the head

# Each round: (label, param overrides, fixes applied). Rounds compound.
ROUNDS = [
    ("1 pace up: 62ms frames", {}, []),
    ("2 remove stray pixels", {}, ['stray']),
    ("3 fill tiny see-through holes", {}, ['stray', 'holes']),
    ("4 clear dark specks in the skin", {}, ['stray', 'holes', 'specks']),
    ("5 seal the outline", {}, ['stray', 'holes', 'specks', 'outline']),
    ("6 smooth lone-pixel noise", {}, ['stray', 'holes', 'specks', 'noise', 'outline']),
    ("7 feet never sink below ground", {}, ['stray', 'holes', 'specks', 'noise', 'ground', 'outline']),
    ("8 longer stride for the faster pace", {'A': 3.9}, ['stray', 'holes', 'specks', 'noise', 'ground', 'outline']),
    ("9 arms swing harder with the pace", {'A': 3.9, 'ARM': 1.2}, ['stray', 'holes', 'specks', 'noise', 'ground', 'outline']),
    ("10 final pass (all fixes, outline last)", {'A': 3.9, 'ARM': 1.2}, ['stray', 'holes', 'specks', 'noise', 'ground', 'outline', 'stray', 'holes', 'specks', 'noise', 'outline', 'stray', 'noise', 'stray']),
]
FIX = {'stray': fix_stray, 'holes': fix_holes, 'specks': fix_specks, 'outline': fix_outline, 'noise': fix_noise, 'ground': fix_ground}

def build(over):
    src = SRC
    if 'LEG' in over: src = src.replace("LEG_LONG = 2.0", f"LEG_LONG = {over['LEG']}")
    if 'FB' in over: src = src.replace("FEET_BACK = 1.25", f"FEET_BACK = {over['FB']}")
    if 'HB' in over: src = src.replace("HIPS_BACK = 2.0", f"HIPS_BACK = {over['HB']}")
    if 'A' in over: src = src.replace("else 3.4      # half stride", f"else {over['A']}      # half stride")
    if 'ARM' in over:
        k = over['ARM']; src = src.replace("phi=min(12, -26 * cN + 2)", f"phi=min(12 * {k}, -26 * {k} * cN + 2)").replace("phi=24 * cN + 4", f"phi=24 * {k} * cN + 4")
    g = {'__name__': 'walk'}; sys.argv = ['x']; exec(src, g)
    poses = [g['frame'](i) for i in range(g['N'])]
    frames = [g['r'].render(p) for p in poses]
    masks = []
    for p in poses:                           # head pixels come straight from the approved sprite: protect them
        nt = g['r'].joints(p)['neck']['tail']; dx = int(round(nt[0] - 30.5)); dy = int(round(nt[1] - 31.0))
        masks.append({(x, y) for y in range(64) for x in range(64) if AR.HEADMASK(x, y, dx, dy)})
    g['masks'] = masks
    return frames, g

results = []
for label, over, fixes in ROUNDS:
    frames, g = build(over)
    grids = [to_grid(f) for f in frames]
    scores = []
    for gr, m in zip(grids, g['masks']):
        PROTECT.clear(); PROTECT.update(m)
        for f in fixes: FIX[f](gr)
        scores.append(check(gr))
    tot = {k: sum(s[k] for s in scores) for k in scores[0]}
    results.append((label, [to_img(gr) for gr in grids], tot, g))
    print(label, tot)
json.dump([(l, t) for l, _, t, _ in results], open('/home/user/shots/iter_scores.json', 'w'), indent=1)

# side by side: 10 columns x 4 key frames, plus a GIF of all 10
bg = (40, 32, 70); S = 3; sel = (0, 3, 6, 9)
W_ = 10 * (64 * S + 4) + 4
sheet = Image.new('RGB', (W_, len(sel) * (64 * S + 4) + 30), (20, 16, 40)); d = ImageDraw.Draw(sheet)
for c, (label, fr, tot, _) in enumerate(results):
    d.text((4 + c * (64 * S + 4), 4), label.split(' ')[0] + f"  issues {tot['total']}", fill=(255, 255, 255))
    for r_, i in enumerate(sel):
        b = Image.new('RGBA', (64, 64), bg + (255,)); b.alpha_composite(fr[i])
        sheet.paste(b.resize((64 * S, 64 * S), Image.NEAREST), (4 + c * (64 * S + 4), 26 + r_ * (64 * S + 4)))
sheet.save('/home/user/shots/iters10.png')
N = len(results[0][1]); gif = []
for i in range(N * 2):
    c = Image.new('RGBA', (10 * 66, 78), bg + (255,)); dd = ImageDraw.Draw(c)
    for k, (label, fr, _, _) in enumerate(results):
        dd.text((k * 66 + 2, 1), str(k + 1), fill=(255, 255, 255)); c.alpha_composite(fr[i % N], (k * 66 + 1, 12))
    gif.append(c.resize((c.width * 3, c.height * 3), Image.NEAREST).convert('P'))
gif[0].save('/home/user/shots/iters10.gif', save_all=True, append_images=gif[1:], duration=62, loop=0)

# clean final
label, fr, tot, g = results[-1]
raw = Image.new('RGBA', (64 * N, 64)); [raw.paste(f, (i * 64, 0)) for i, f in enumerate(fr)]
raw.save('/home/user/shots/alien_walk_clean_sheet.png')
A = 3.9; step = 2 * A * 0.92 / (N / 2); g2 = []
for k in range(N * 4):
    c = Image.new('RGBA', (96, 72), bg + (255,)); dd = ImageDraw.Draw(c)
    dd.rectangle([0, 62, 96, 72], fill=(58, 46, 96)); off = (k * step) % 12
    for gx in range(-12, 108, 12): dd.rectangle([int(gx + off), 63, int(gx + off) + 5, 63], fill=(90, 74, 140))
    c.alpha_composite(fr[k % N], (16, 2)); g2.append(c.resize((96 * 6, 72 * 6), Image.NEAREST).convert('P'))
g2[0].save('/home/user/shots/alien_walk_clean.gif', save_all=True, append_images=g2[1:], duration=62, loop=0)
