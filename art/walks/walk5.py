"""Five alien walk cycles (64x64 frames, facing right), built on a side-view capsule rig.
Walk keys from real gait: contact -> down -> passing -> up, each foot on the ground ~60% of the cycle,
pelvis lowest just after contact and highest as the free leg passes, arms swing opposite the legs.
The stance foot slides back at a constant speed, so on ground scrolling at that speed it never skates.
Head is the approved v2 head (rows 0-30 of the base charmap). Far limbs are a shade darker and drawn behind.
Frames face LEFT (like the approved head); flip the sprite to walk right. Previews are flipped to walk right.
Usage: python3 walk5.py OUTDIR"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
P = {'W': 'ffffff', 'L': 'f6f2f1', 'B': 'e6e1ec', 'M': 'c8c4e0', 'S': '9d9ac8', 'D': '6d6aa4', 'E': '3c3a6c', 'K': '0d0c1e', 'O': '1b1733'}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in P.items()}
C = 64
BASE = [l.rstrip('\n') for l in open(os.path.join(HERE, '..', 'alien_base_64_charmap.txt'))]
HEAD_END = 30
Lv = np.array([-0.5, -0.35, 0.8]); Lv /= np.linalg.norm(Lv)
GROUND = 61.5
def q(s): return 'W' if s > 0.97 else 'L' if s > 0.85 else 'B' if s > 0.68 else 'M' if s > 0.45 else 'S' if s > 0.2 else 'D'

# ---------------- rig ----------------
def ik(hx, hy, fx, fy, a, b, d=1):
    """Knee/elbow for a two-bone limb. d=1 bends forward (+x)."""
    dx, dy = fx - hx, fy - hy
    L = max(1e-3, min(math.hypot(dx, dy), a + b - 1e-3))
    ca = (a * a + L * L - b * b) / (2 * a * L)
    ang = math.atan2(dy, dx) - d * math.acos(max(-1, min(1, ca)))
    return hx + math.cos(ang) * a, hy + math.sin(ang) * a

def leg_target(p, s):
    """foot (x offset, lift, toe pitch) for leg phase p in [0,1). p=0 heel strike at the front."""
    st = s['duty']
    if p < st:                       # stance: foot planted, slides back at constant speed
        u = p / st
        x = s['stride'] * (0.5 - u)
        pitch = max(0.0, (u - 0.85) / 0.15) * 0.6       # heel peels up just before toe-off
        return x, 0.0, pitch
    u = (p - st) / (1 - st)          # swing: accelerate through, lift peaks early
    e = u * u * (3 - 2 * u)
    x = s['stride'] * (-0.5 + e)
    lift = s['lift'] * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8
    pitch = 0.6 * (1 - u) - 0.25 * math.sin(math.pi * u)  # toe down at push off, toe up to reach
    return x, lift, pitch

def pose(t, s):
    """Parts for cycle time t in [0,1). Returns list of (limb_id, depth, a, b, ra, rb) and head dy."""
    cx = 31.5 + s.get('shift', 0)
    bob = s['bob'] * math.cos(2 * math.pi * 2 * (t - s['down']))       # + = lower; two dips per cycle
    if s.get('bounce'):
        bob = -s['bounce'] * abs(math.sin(2 * math.pi * (t - s['down'] + 0.25))) + s['bounce'] * 0.5
    hy = 46.5 + s['crouch'] + bob
    lean = s['lean']
    parts = []
    legs = {}
    for name, ph, hipdx, far in (('Lfar', 0.5, -1.5, True), ('Rnear', 0.0, 1.8, False)):
        fxo, lift, pitch = leg_target((t + ph) % 1, s)
        hxp, hyp = cx + hipdx + lean * 0.3, hy
        ax, ay = cx + fxo + hipdx * 0.4, GROUND - 1.2 - lift
        th, sh = s['thigh'], s['shin']
        kx, ky = ik(hxp, hyp, ax, ay, th, sh, 1)
        toe = (ax + 3.6 * math.cos(pitch), ay + 0.6 + 3.6 * math.sin(pitch) * 0.6)
        legs[name] = ((hxp, hyp), (kx, ky), (ax, ay), toe, far)
    # torso leans forward from the hips; shoulders ride the bob, with a slight delayed sway
    shx = cx + lean * 1.0
    shy = 35 + s['crouch'] * 0.85 + bob * 0.9
    arms = {}
    for name, ph, sdx, far in (('Lfar', 0.0, -3.2, True), ('Rnear', 0.5, 4.6, False)):
        # arm swings opposite its own-side leg: far arm forward when near leg is forward
        sw = math.sin(2 * math.pi * (t + ph + 0.25))   # +1 forward
        a = s['arm_amp'] * sw + s.get('arm_rest', 0.0)
        sx, sy = shx + sdx, shy + 0.8
        ua, fa = s['uarm'], s['farm']
        ex, ey = sx + math.sin(a) * ua, sy + math.cos(a) * ua
        bend = s['elbow'] + max(0.0, sw) * s['elbow_swing']           # elbow bends more on the forward swing
        b2 = a + bend
        wx, wy = ex + math.sin(b2) * fa, ey + math.cos(b2) * fa
        if s.get('arms_fixed'):                                       # sneaking: claws held up in front
            wx, wy = sx + s['arms_fixed'][0] + sw * 0.8, sy + s['arms_fixed'][1]
            ex, ey = ik(sx, sy, wx, wy, ua, fa, -1)
        arms[name] = ((sx, sy), (ex, ey), (wx, wy), far)
    def add(limb, far, a, b, ra, rb, order):
        parts.append((limb, far, a, b, ra, rb, order))
    o = 0
    for name in ('Lfar', 'Rnear'):
        h, k, an, toe, far = legs[name]
        base = 0 if far else 20
        add(name + 'leg', far, h, k, 3.9, 3.3, base + 1)
        add(name + 'leg', far, k, an, 3.1, 2.5, base + 2)
        add(name + 'leg', far, (an[0] - 0.6, an[1] + 0.4), toe, 2.2, 1.7, base + 3)
    for name in ('Lfar', 'Rnear'):
        sh_, el, wr, far = arms[name]
        base = -10 if far else 30
        add(name + 'arm', far, sh_, el, 2.5, 2.2, base + 1)
        add(name + 'arm', far, el, wr, 2.2, 2.0, base + 2)
        r = 2.6 if s.get('fists') else 2.7
        add(name + 'arm', far, wr, (wr[0] + 0.4, wr[1] + 0.6), r, r * 0.95, base + 3)
    add('body', False, (cx + lean * 0.35, 44 + s['crouch'] + bob), (cx + lean * 0.3, 46.5 + s['crouch'] + bob), 5.4, 5.0, 10)
    add('body', False, (shx, shy), (cx + lean * 0.4, 43.5 + s['crouch'] + bob), 5.2, 5.0, 11)
    add('body', False, (shx - 0.3, 30 + bob * 0.9 + s['crouch'] * 0.85), (shx, shy), 2.2, 2.6, 12)
    parts.sort(key=lambda p: p[6])
    # The approved head looks toward screen-left, so the body is built facing left too (mirror x around
    # the sprite centre, light stays top-left). The game flips the whole sprite to walk right.
    M = lambda pt: (63.0 - pt[0], pt[1])
    parts = [(l, f, M(a), M(b), ra, rb, o) for (l, f, a, b, ra, rb, o) in parts]
    head_dy = int(round(bob * 0.9 + s['crouch'] * 0.85 + s.get('head_extra', 0) * math.cos(2 * math.pi * 2 * (t - s['down'] - 0.08))))
    head_dx = -int(round(lean))
    return parts, head_dy, head_dx, arms, legs

ATTACH = {'Lfarleg': 'hip', 'Rnearleg': 'hip', 'Lfararm': 'sh', 'Rneararm': 'sh'}
def render(parts, head_dy, head_dx, s):
    ys, xs = np.mgrid[0:C, 0:C]; p = np.stack([xs + .5, ys + .5], -1)
    owner = np.full((C, C), '', dtype=object); shade = np.zeros((C, C)); farm = np.zeros((C, C), bool)
    joints = {}
    for limb, far, a, b, ra, rb, _ in parts:
        a = np.array(a, float); b = np.array(b, float); ab = b - a
        den = max(ab @ ab, 1e-6); t = np.clip(((p - a) @ ab) / den, 0, 1)
        qq = a + t[..., None] * ab; r = ra + (rb - ra) * t
        dv = p - qq; d = np.linalg.norm(dv, axis=-1); m = d <= r
        nxy = dv / np.maximum(r, 1e-6)[..., None]; nz = np.sqrt(np.clip(1 - (nxy ** 2).sum(-1), 0, 1))
        sh = nxy[..., 0] * Lv[0] + nxy[..., 1] * Lv[1] + nz * Lv[2]
        lift_ = 0.06 if ('near' in limb and 'arm' in limb) else 0.0
        owner[m] = limb; shade[m] = sh[m] * (0.72 if far else 1.0) - (0.08 if far else 0.0) + lift_; farm[m] = far
        if limb not in joints: joints[limb] = tuple(a)          # first segment start = attach point
    can = [['.'] * C for _ in range(C)]
    for y in range(C):
        for x in range(C):
            if owner[y, x]: can[y][x] = q(shade[y, x])
    # seams: outline where two different limbs touch, except right at the attach point (skin is continuous)
    sep = [r[:] for r in can]
    for y in range(1, C - 1):
        for x in range(1, C - 1):
            o = owner[y, x]
            if not o: continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o2 = owner[y + dy, x + dx]
                if o2 and o2 != o:
                    near_attach = False
                    for L_ in (o, o2):
                        if L_ in joints and 'body' in (o, o2):
                            jx, jy = joints[L_]
                            rad = 5.0 if 'leg' in L_ else 2.6
                            if (x + .5 - jx) ** 2 + (y + .5 - jy) ** 2 <= rad ** 2: near_attach = True
                    if near_attach: continue
                    # the part drawn later (in front) keeps its pixels; outline goes on the one behind
                    if not farm[y, x] and farm[y + dy, x + dx] or (o == 'body' and 'far' in o2):
                        sep[y + dy][x + dx] = 'O'
                    elif o2 == 'body' and 'near' in o and 'arm' in o:
                        sep[y + dy][x + dx] = 'O'
    can = sep
    # claws: dark crease on each hand
    for y in range(HEAD_END + 1):
        yy = y + head_dy
        if not 0 <= yy < C: continue
        for x, ch in enumerate(BASE[y]):
            xx = x + head_dx
            if ch != '.' and 0 <= xx < C: can[yy][xx] = ch
    out = [r[:] for r in can]
    for y in range(C):
        for x in range(C):
            if can[y][x] == '.':
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < C and 0 <= xx < C and can[yy][xx] not in '.O': out[y][x] = 'O'; break
    im = Image.new('RGBA', (C, C), (0, 0, 0, 0))
    for y in range(C):
        for x in range(C):
            k = out[y][x]
            if k != '.': im.putpixel((x, y), RGB[k] + (255,))
    return im

base = dict(stride=10.0, lift=2.5, duty=0.6, bob=0.6, down=0.1, crouch=0.0, lean=0.0, thigh=8.2, shin=8.0,
            uarm=7.0, farm=6.0, arm_amp=0.35, elbow=0.15, elbow_swing=0.25, frames=8, delay=110)
STYLES = [
    ("1_drift", "Drift: the calm default. Short gliding steps, head level, arms held a little forward and out.",
     dict(stride=7.0, lift=1.4, bob=0.35, arm_amp=0.16, arm_rest=0.45, elbow=0.35, elbow_swing=0.1, delay=125)),
    ("2_stride", "Stride: confident walk. Longer steps, clear up and down, full arm swing.",
     dict(stride=12.0, lift=3.0, bob=0.9, lean=0.6, arm_amp=0.55, arm_rest=0.12, elbow=0.2, elbow_swing=0.45, delay=100)),
    ("3_sneak", "Sneak: crouched and careful, claws up, long slow reaching steps.",
     dict(stride=11.0, lift=2.2, bob=0.5, crouch=2.6, lean=1.6, thigh=7.6, shin=7.6, arms_fixed=(6.5, 5.0), delay=140, frames=10)),
    ("4_bounce", "Bounce: cute and curious. Springy steps with the whole body hopping.",
     dict(stride=9.0, lift=4.0, bounce=2.6, bob=0.0, head_extra=1.0, arm_amp=0.35, arm_rest=0.35, elbow=1.1, elbow_swing=0.2, delay=95)),
    ("5_march", "March: awakened power. Heavy planted steps, chest forward, fists pumping.",
     dict(stride=11.0, lift=3.4, duty=0.62, bob=1.1, lean=1.0, arm_amp=0.55, elbow=0.9, elbow_swing=0.5, fists=True, delay=105)),
]

GROUND_COLS = [(160, 28, 60), (232, 48, 58), (255, 210, 122), (27, 23, 51)]
def preview(frames, s, scale=4, loops=3):
    """GIF frames: sprite walking in place over ground scrolling at the stance-foot speed (no foot skating)."""
    n = len(frames)
    speed = s['stride'] / (s['duty'] * n)     # px per frame the planted foot slides back
    out = []
    W, H = 96, 72
    for i in range(n * loops):
        im = Image.new('RGB', (W, H), (255, 158, 79))
        d = ImageDraw.Draw(im)
        for y in range(H):
            if y < 30: c = (255, 210, 122) if (y > 18) else (255, 158, 79)
            else: c = (255, 106, 61)
            d.line([(0, y), (W, y)], fill=c)
        gy = 56 + 4                             # sprite y offset 4 so feet land on 60
        d.rectangle([0, gy + 1, W, H], fill=GROUND_COLS[0]); d.line([(0, gy), (W, gy)], fill=GROUND_COLS[2])
        d.line([(0, gy - 1), (W, gy - 1)], fill=GROUND_COLS[3])
        off = (i * speed) % 12
        for k in range(-1, W // 12 + 2):
            x = int(round(k * 12 - off))
            d.rectangle([x, gy + 3, x + 2, gy + 3], fill=GROUND_COLS[1]); d.point((x + 5, gy + 7), fill=GROUND_COLS[2])
        fr_ = frames[i % n].transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(fr_, (16, 0 + 0), fr_)
        out.append(im.resize((W * scale, H * scale), Image.NEAREST))
    return out

summary = []
for key, desc, over in STYLES:
    s = dict(base); s.update(over)
    n = s['frames']
    frames = []
    for i in range(n):
        parts, hd, hdx, *_ = pose(i / n, s)
        frames.append(render(parts, hd, hdx, s))
    sheet = Image.new('RGBA', (C * n, C))
    for i, f in enumerate(frames): sheet.paste(f, (i * C, 0))
    sheet.save(f"{OUT}/alien_walk_{key}.png")
    g = preview(frames, s)
    g[0].save(f"{OUT}/alien_walk_{key}.gif", save_all=True, append_images=g[1:], duration=s['delay'], loop=0, disposal=1)
    # numbered check sheet x6 on a mid tone + first frame again at the end (loop check)
    cs = Image.new('RGB', (C * 6 * (n + 1), C * 6 + 30), (60, 50, 90)); d = ImageDraw.Draw(cs)
    for i, f in enumerate(frames + [frames[0]]):
        bg = Image.new('RGBA', (C, C), (160, 28, 60, 255)); bg.alpha_composite(f)
        cs.paste(bg.convert('RGB').resize((C * 6, C * 6), Image.NEAREST), (i * C * 6, 30))
        d.text((i * C * 6 + 6, 8), str(i if i < n else '0 again'), fill=(255, 255, 255))
    cs.save(f"/home/user/shots/walks/check_{key}.png")
    summary.append((key, desc, n, s['delay']))
    print(key, n, 'frames', s['delay'], 'ms')

# ---------- combined preview: all five side by side, each at its own speed ----------
def combined(seconds=4.8, step=20, scale=3):
    from PIL import ImageFont
    font = ImageFont.load_default()
    sheets = []
    for key, desc, n, delay in summary:
        s = dict(base); s.update(dict(STYLES[[k for k, *_ in STYLES].index(key)][2]))
        sh = Image.open(f"{OUT}/alien_walk_{key}.png")
        fr = [sh.crop((i * C, 0, (i + 1) * C, C)).transpose(Image.FLIP_LEFT_RIGHT) for i in range(n)]
        sheets.append((key, fr, s))
    W, H = 80, 80
    out = []
    for k in range(int(seconds * 1000 / step)):
        t = k * step
        row = Image.new('RGB', (W * 5, H), (255, 158, 79))
        for j, (key, fr, s) in enumerate(sheets):
            n = len(fr); f = (t / s['delay'])
            cell = Image.new('RGB', (W, H), (255, 158, 79)); d = ImageDraw.Draw(cell)
            for y in range(H):
                d.line([(0, y), (W, y)], fill=(255, 210, 122) if 26 < y < 40 else (255, 158, 79) if y < 40 else (255, 106, 61))
            gy = 70
            d.rectangle([0, gy + 1, W, H], fill=GROUND_COLS[0]); d.line([(0, gy), (W, gy)], fill=GROUND_COLS[2])
            d.line([(0, gy - 1), (W, gy - 1)], fill=GROUND_COLS[3])
            speed = s['stride'] / (s['duty'] * n)
            off = (int(f) * speed) % 10
            for m in range(-1, W // 10 + 2):
                x = int(round(m * 10 - off))
                d.rectangle([x, gy + 3, x + 2, gy + 3], fill=GROUND_COLS[1]); d.point((x + 5, gy + 6), fill=GROUND_COLS[2])
            cell.paste(fr[int(f) % n], (8, gy - 60), fr[int(f) % n])
            d.text((3, 2), str(j + 1), fill=(27, 23, 51), font=font)
            row.paste(cell, (j * W, 0))
        out.append(row.resize((W * 5 * scale, H * scale), Image.NEAREST))
    out[0].save(f"{OUT}/alien_walks_all5.gif", save_all=True, append_images=out[1:], duration=step, loop=0)
combined()
