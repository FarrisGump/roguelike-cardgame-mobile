"""Alien skeleton + rig (v1). One source of truth for every body animation.

Skeleton: 15 bones, FK hierarchy, joint positions measured off the approved 64x64 sprite
(alien_base_64.png). The body is a cut-out rig: every bone owns its own shaded capsule, so a limb
can swing in front of the torso without leaving holes (rotating the bitmap itself breaks lines and
opens holes where parts used to overlap). The head is the approved pixel head, unchanged.

Near side = screen-right (lit), far side = screen-left (shadow), matching the sprite.
Joints are skin: segments of one limb fuse; a limb fuses into the torso around its socket;
anywhere else two parts touch, the part behind gets a 1px seam.

Facing: screen-left, like the head. Flip the frame to face right.
API:   rig = Rig();  img = rig.render(pose)  where pose = {bone: degrees, 'root': (dx, dy)}
       rig.joints(pose) -> world joint positions, rig.overlay(pose, scale) -> bones drawn on top."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
P = {'W': 'ffffff', 'L': 'f6f2f1', 'B': 'e6e1ec', 'M': 'c8c4e0', 'S': '9d9ac8', 'D': '6d6aa4', 'E': '3c3a6c', 'K': '0d0c1e', 'O': '1b1733'}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in P.items()}
C = 64
SPRITE = [l.rstrip('\n') for l in open(os.path.join(HERE, '..', 'alien_base_64_charmap.txt'))]
# the head stamp includes the chin's flat underside and the shadow under it (rows 31-33), so the
# chin keeps its blunt base when the body moves under it (without these rows it reads as a sharp V)
HEAD = SPRITE[:31] + [''.join(ch if x <= 34 else '.' for x, ch in enumerate(SPRITE[y])) for y in (31, 32)] \
       + [''.join(ch if 29 <= x <= 32 else '.' for x, ch in enumerate(SPRITE[33]))]
# Collar: the dark wedge under the chin and the top of the neck/shoulders, rows 31-34. Stamped with
# the head when COLLAR is on, so the chin's shadow area never gets scrambled by a leaning chest.
COLLAR_ROWS = {31: (26, 40), 32: (26, 40), 33: (27, 40), 34: (27, 39)}
HEAD_COLLAR = SPRITE[:31] + [''.join(ch if COLLAR_ROWS[y][0] <= x <= COLLAR_ROWS[y][1] else '.'
                                     for x, ch in enumerate(SPRITE[y])) for y in (31, 32, 33, 34)]
LEG_SCALE = [1.0]
LIGHT = np.array([-0.5, -0.35, 0.8]); LIGHT /= np.linalg.norm(LIGHT)
def tone(s): return 'W' if s > 0.97 else 'L' if s > 0.85 else 'B' if s > 0.68 else 'M' if s > 0.45 else 'S' if s > 0.2 else 'D'

# name: (parent, head joint, tail joint, radius at head, radius at tail, z, side)
# side: 'n' near (screen-left, in front), 'f' far (behind the body), 'c' centre
BONES = {
    # Fitted to the approved sprite (art/rig/fit: joints shared parent->child, hill-climbed so the
    # rendered silhouette matches alien_base_64.png). Near side = screen-right, far = screen-left.
    'pelvis': (None, (31.50, 49.25), (30.55, 43.05), 3.40, 3.20, 10, 'c'),
    'spine': ('pelvis', (30.55, 43.05), (33.15, 35.50), 2.40, 4.60, 11, 'c'),
    'neck': ('spine', (31.00, 32.75), (30.50, 31.00), 1.80, 4.00, 12, 'c'),
    'thighF': ('pelvis', (28.90, 49.00), (27.50, 54.40), 3.00, 2.40, 2, 'f'),   # hip moved off the belly, down into the pelvis
    'shinF': ('thighF', (27.50, 54.40), (25.55, 58.75), 2.10, 2.00, 3, 'f'),
    'footF': ('shinF', (25.55, 58.75), (22.45, 59.80), 1.40, 1.40, 4, 'f'),
    'armF': ('spine', (29.70, 36.05), (22.15, 45.50), 1.30, 1.20, 1, 'f'),
    'foreF': ('armF', (22.15, 45.50), (18.80, 49.65), 1.40, 1.20, 1, 'f'),
    'handF': ('foreF', (18.80, 49.65), (18.40, 49.85), 2.40, 2.20, 1, 'f'),
    'thighN': ('pelvis', (34.30, 50.00), (36.80, 55.10), 2.70, 2.20, 20, 'n'),
    'shinN': ('thighN', (36.80, 55.10), (38.80, 60.00), 2.10, 1.80, 21, 'n'),
    'footN': ('shinN', (38.80, 60.00), (41.75, 60.80), 2.10, 1.70, 22, 'n'),
    'armN': ('spine', (37.30, 34.20), (41.85, 41.20), 2.60, 1.70, 30, 'n'),
    'foreN': ('armN', (41.85, 41.20), (45.25, 46.40), 1.70, 1.50, 31, 'n'),
    'handN': ('foreN', (45.25, 46.40), (44.70, 51.10), 2.10, 2.90, 32, 'n'),
}
CLIP = {'thighN', 'shinN', 'footN', 'thighF', 'shinF', 'footF'}
ORDER = list(BONES)                       # parents come first
FREE_HEAD = {'pelvis'}                    # ends that do not join another part
FREE_TAIL = {'footF', 'footN', 'handF', 'handN'}
SOCKET = {'thighF': 'pelvis', 'thighN': 'pelvis', 'armF': 'spine', 'armN': 'spine', 'neck': 'spine'}
LIMB = {b: (b[-1] if b[-1] in 'FN' and b not in ('spine',) else 'body') for b in BONES}

_CUR_HEAD = [None]
def HEADMASK(x, y, dx, dy):
    """Is (x, y) a head pixel when the head is stamped with offset (dx, dy)?"""
    H_ = _CUR_HEAD[0] or HEAD
    hy, hx = y - dy, x - dx
    return 0 <= hy < len(H_) and 0 <= hx < len(H_[hy]) and H_[hy][hx] != '.'

_HEAD_ROT = {}
def head_rotated(deg, pivot=(30.5, 31.0)):
    """The head turned by `deg` (+ = clockwise, - = tipping forward/left) about the chin, RotSprite
    style: every output pixel takes a 4x4 supersample vote of the source, so clusters stay solid;
    then the outer outline is rebuilt 1px all round so the edge stays clean."""
    key = round(deg * 2) / 2
    if key in _HEAD_ROT: return _HEAD_ROT[key]
    a = math.radians(-key); ca, sa = math.cos(a), math.sin(a)
    H = len(HEAD); Wd = max(len(r) for r in HEAD)
    src = [r.ljust(Wd, '.') for r in HEAD]
    out = [['.'] * Wd for _ in range(H + 2)]
    for y in range(-2, H + 2):
        for x in range(Wd):
            votes = {}
            for sy in range(4):
                for sx in range(4):
                    px, py = x + (sx + .5) / 4 - pivot[0], y + (sy + .5) / 4 - pivot[1]
                    qx, qy = pivot[0] + px * ca - py * sa, pivot[1] + px * sa + py * ca
                    ix, iy = int(math.floor(qx)), int(math.floor(qy))
                    ch = src[iy][ix] if 0 <= iy < H and 0 <= ix < Wd else '.'
                    if ch == 'O' and (iy < 30):            # outer outline is rebuilt below
                        ch = '.' if _outer(src, ix, iy) else ch
                    votes[ch] = votes.get(ch, 0) + 1
            ch = max(votes, key=votes.get)
            if 0 <= y < H + 2 and ch != '.': out[y][x] = ch
    # drop stray outline specks (an outline pixel must touch skin)
    for y in range(len(out)):
        for x in range(Wd):
            if out[y][x] == 'O' and not any(0 <= y + dy_ < len(out) and 0 <= x + dx_ < Wd and out[y + dy_][x + dx_] not in '.O'
                                           for dy_ in (-1, 0, 1) for dx_ in (-1, 0, 1)):
                out[y][x] = '.'
    grid = [r[:] for r in out]
    for y in range(len(out)):
        for x in range(Wd):
            if out[y][x] == '.' and y < 31:
                if any(0 <= y + dy_ < len(out) and 0 <= x + dx_ < Wd and out[y + dy_][x + dx_] not in '.O'
                       for dy_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    grid[y][x] = 'O'
    res = [''.join(r) for r in grid]
    _HEAD_ROT[key] = res
    return res

def _outer(src, x, y):
    H = len(src); Wd = len(src[0])
    return any(not (0 <= y + dy_ < H and 0 <= x + dx_ < Wd) or src[y + dy_][x + dx_] == '.'
               for dy_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))

def rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)

class Rig:
    def _skin(self):
        """Which bone owns each pixel of the approved sprite in the rest pose (for texture skinning)."""
        if getattr(self, '_own', None) is not None: return
        W = self.joints({})
        own = [[None] * C for _ in range(C)]
        for y in range(29, C):
            for x in range(C):
                if SPRITE[y][x] == '.': continue
                best, bz, bd = None, -1e9, 1e9
                for b in ORDER:
                    _, _, _, ra, rb, z, _ = BONES[b]
                    a = np.array(W[b]['head']); e = np.array(W[b]['tail']); ab = e - a
                    q = np.array([x + .5, y + .5]); t = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-6), 0, 1)
                    d = np.linalg.norm(q - (a + t * ab)) - (ra + (rb - ra) * t)
                    if d <= 0.5 and z > bz: best, bz = b, z          # inside: front-most part wins
                    if bz == -1e9 and d < bd: bd, nb = d, b
                own[y][x] = best if best else nb
        edge = [[False] * C for _ in range(C)]
        for y in range(C):
            for x in range(C):
                if SPRITE[y][x] == 'O':
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if not (0 <= yy < C and 0 <= xx < C) or SPRITE[yy][xx] == '.': edge[y][x] = True
        self._own, self._edge = own, edge
        fam = {}
        for b in ORDER:
            f = {b}
            par = BONES[b][0]
            if par: f.add(par)
            f |= {c for c in ORDER if BONES[c][0] == b}
            fam[b] = f
        self._fam = fam

    def joints(self, pose=None):
        """World positions of every bone's head and tail for a pose (degrees, + = clockwise on screen)."""
        pose = pose or {}
        root = pose.get('root', (0.0, 0.0))
        W = {}
        for b in ORDER:
            par, h, t, *_ = BONES[b]
            a = pose.get(b, 0.0)
            if par is None:
                hw = (h[0] + root[0], h[1] + root[1]); acc = a
            else:
                ph, pacc = W[par]['head'], W[par]['acc']
                prh, prt = BONES[par][1], BONES[par][2]
                ux, uy = prt[0] - prh[0], prt[1] - prh[1]; ul = math.hypot(ux, uy); ux, uy = ux / ul, uy / ul
                ox, oy = h[0] - prh[0], h[1] - prh[1]; al = ox * ux + oy * uy
                k = (W[par]['s'] - 1.0) * al            # stretch the offset along the (foreshortened) parent
                off = rot((ox + ux * k, oy + uy * k), pacc)
                hw = (ph[0] + off[0], ph[1] + off[1]); acc = pacc + a
                o = pose.get(b + '_off')            # small joint shift (e.g. raise a shoulder)
                if o: hw = (hw[0] + o[0], hw[1] + o[1])
            sc = pose.get(b + '_s', 1.0)          # 3/4 foreshortening: length along the bone
            tv = rot(((t[0] - h[0]) * sc, (t[1] - h[1]) * sc), acc)
            W[b] = {'head': hw, 'tail': (hw[0] + tv[0], hw[1] + tv[1]), 'acc': acc, 's': sc}
        return W

    def render(self, pose=None, head=True, texture=True):
        W = self.joints(pose)
        ys, xs = np.mgrid[0:C, 0:C]; p = np.stack([xs + .5, ys + .5], -1)
        owner = np.full((C, C), -1); shade = np.zeros((C, C))
        names = sorted(ORDER, key=lambda b: BONES[b][5])
        for b in names:
            _, _, _, ra, rb, z, side = BONES[b]
            a = np.array(W[b]['head']); e = np.array(W[b]['tail']); ab = e - a
            den = max(ab @ ab, 1e-6); tu = ((p - a) @ ab) / den; t = np.clip(tu, 0, 1)
            r = ra + (rb - ra) * t; dv = p - (a + t[..., None] * ab); d = np.linalg.norm(dv, axis=-1); m = d <= r
            # shading: an end that joins another part is shaded like a tube running on (no dark cap rim),
            # so joints read as one continuous piece of skin; only free ends (feet, hands) get a round cap
            lo = 0.0 if b in FREE_HEAD else -9.0; hi = 1.0 if b in FREE_TAIL else 9.0
            ts = np.clip(tu, lo, hi); rs = ra + (rb - ra) * np.clip(ts, 0, 1)
            dvs = p - (a + ts[..., None] * ab)
            nxy = dvs / np.maximum(rs, 1e-6)[..., None]; nz = np.sqrt(np.clip(1 - (nxy ** 2).sum(-1), 0, 1))
            s = nxy[..., 0] * LIGHT[0] + nxy[..., 1] * LIGHT[1] + nz * LIGHT[2]
            if side == 'f': s = s * 0.74 - 0.06          # far side sits in shadow
            owner[m] = ORDER.index(b); shade[m] = s[m]
        can = [['.'] * C for _ in range(C)]
        for y in range(C):
            for x in range(C):
                if owner[y, x] >= 0: can[y][x] = tone(shade[y, x])
        if texture:
            # Skin: each posed pixel looks up where it came from in the approved sprite (undo its bone's
            # rotation) and takes that pixel, so the sprite's own shading, creases and highlights travel
            # with the bone. Only where the sprite has nothing for that bone (parts that were hidden)
            # does the shaded capsule show through.
            self._skin()
            W0 = self.joints({})
            for y in range(C):
                for x in range(C):
                    i = owner[y, x]
                    if i < 0: continue
                    b = ORDER[i]; acc = math.radians(W[b]['acc'])
                    hx, hy = W[b]['head']; h0x, h0y = W0[b]['head']
                    vx, vy = x + .5 - hx, y + .5 - hy
                    c_, s_ = math.cos(-acc), math.sin(-acc)
                    rx, ry = vx * c_ - vy * s_, vx * s_ + vy * c_
                    sc = W[b]['s']
                    if sc != 1.0:                          # undo foreshortening along the bone
                        _, bh, bt, *_ = BONES[b]; ux, uy = bt[0] - bh[0], bt[1] - bh[1]
                        ul = math.hypot(ux, uy); ux, uy = ux / ul, uy / ul
                        al = rx * ux + ry * uy; k = al / max(sc, 0.2) - al
                        rx, ry = rx + ux * k, ry + uy * k
                    if pose and pose.get(b + '_flip'):      # mirrored part (e.g. a foot turned to the facing)
                        _, bh, bt, *_ = BONES[b]; ux, uy = bt[0] - bh[0], bt[1] - bh[1]
                        ul = math.hypot(ux, uy); ux, uy = ux / ul, uy / ul
                        al = rx * ux + ry * uy; px_, py_ = rx - al * ux, ry - al * uy
                        rx, ry = rx - 2 * px_, ry - 2 * py_
                    sx = int(math.floor(h0x + rx)); sy = int(math.floor(h0y + ry))
                    if 0 <= sx < C and 29 <= sy < C and SPRITE[sy][sx] != '.' and not self._edge[sy][sx] \
                            and self._own[sy][sx] in self._fam[b]:
                        can[y][x] = SPRITE[sy][sx]
                    elif b in CLIP and 0 <= sx < C and 29 <= sy < C and (SPRITE[sy][sx] == '.' or self._edge[sy][sx]):
                        # the capsule is only a carrier: where the sprite has no skin there, the limb
                        # keeps the sprite's own silhouette instead of the capsule's
                        can[y][x] = '.'; owner[y, x] = -1
        def fused(i, j, x, y):
            bi, bj = ORDER[i], ORDER[j]
            if LIMB[bi] == LIMB[bj] and LIMB[bi] != 'body' and (BONES[bi][0] == bj or BONES[bj][0] == bi): return True
            if LIMB[bi] == 'body' and LIMB[bj] == 'body': return True
            for c, par in SOCKET.items():               # a limb melts into the torso around its socket only
                if {bi, bj} == {c, par} or (c in (bi, bj) and LIMB[bi if bi != c else bj] == 'body'):
                    jx, jy = W[c]['head']
                    if (x + .5 - jx) ** 2 + (y + .5 - jy) ** 2 <= (BONES[c][3] + 1.6) ** 2: return True
            return False
        seam = [r[:] for r in can]
        for y in range(1, C - 1):
            for x in range(1, C - 1):
                i = owner[y, x]
                if i < 0: continue
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    j = owner[y + dy, x + dx]
                    if j >= 0 and j != i and BONES[ORDER[i]][5] > BONES[ORDER[j]][5] and not fused(i, j, x + dx, y + dy):
                        seam[y + dy][x + dx] = 'O'     # seam goes on the part behind
        can = seam
        for b in (() if texture else ('handN', 'handF')):   # claw crease (the skin already has claws)
            hx, hy = W[b]['head']; hx, hy = int(hx), int(hy)
            if 0 <= hy + 1 < C and can[hy + 1][hx] not in '.O': can[hy + 1][hx] = 'D'
        if texture and pose and pose.get('foot_stamp'):
            # Feet are stamped, not skinned: the sprite's own foot pixels, the same size every frame
            # (a rotated, clipped capsule made the feet grow and shrink between frames). The patch
            # turns only by the foot's small roll, snapped per pixel around the ankle.
            for b in ('footF', 'footN'):
                i = ORDER.index(b)
                for y in range(C):
                    for x in range(C):
                        if owner[y, x] == i: can[y][x] = '.'; owner[y, x] = -1
            for b in ('footF', 'footN'):
                flip = bool(pose.get(b + '_flip')); hx0, hy0 = BONES[b][1]
                nat = (180 - _rest_dir(b)) if flip else _rest_dir(b)
                d = (_rest_dir(b) + W[b]['acc']) - nat
                d = (d + 180) % 360 - 180; d = max(-25.0, min(25.0, d)) * pose.get('foot_roll', 1.0)
                ca, sa = math.cos(math.radians(d)), math.sin(math.radians(d))
                ax, ay = W[b]['head']; i = ORDER.index(b)
                for y in range(int(ay) - 7, int(ay) + 8):
                    for x in range(int(ax) - 9, int(ax) + 10):
                        if not (0 <= x < C and 0 <= y < C): continue
                        vx, vy = x + .5 - ax, y + .5 - ay
                        rx, ry = vx * ca + vy * sa, -vx * sa + vy * ca      # undo the roll
                        if flip: rx = -rx
                        sx, sy = int(math.floor(hx0 + rx)), int(math.floor(hy0 + ry))
                        if not (0 <= sx < C and 29 <= sy < C): continue
                        if self._own[sy][sx] != b or SPRITE[sy][sx] == '.' or self._edge[sy][sx]: continue
                        if b == 'footF' and can[y][x] not in '.O': continue     # far foot sits behind
                        can[y][x] = SPRITE[sy][sx]; owner[y, x] = i
        pre = [r[:] for r in can]
        if head:
            nt = W['neck']['tail']; dx = int(round(nt[0] - 30.5)); dy = int(round(nt[1] - 31.0))
            hr = (pose or {}).get('head_rot', 0.0)
            HG = head_rotated(hr) if abs(hr) >= 0.5 else (HEAD_COLLAR if (pose or {}).get('collar') else HEAD)
            _CUR_HEAD[0] = HG
            for y, row in enumerate(HG):
                for x, ch in enumerate(row):
                    if ch != '.' and 0 <= y + dy < C and 0 <= x + dx < C: can[y + dy][x + dx] = ch
            if HG is HEAD_COLLAR:
                # nothing of the body may poke up beside the chin above the collar line (a leaning
                # chest lifts the near shoulder there)
                for y in range(26, 32):
                    for x in range(33 if y < 31 else 38, 45):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < C and 0 <= xx < C and not HEADMASK(xx, yy, dx, dy) and can[yy][xx] != '.':
                            can[yy][xx] = '.'
            # the near arm is closer to the camera than the head: when it crosses the chin or rises
            # beside the face it is drawn in front, with a 1px seam on the head behind it
            near = {ORDER.index(b) for b in ('armN', 'foreN', 'handN')}
            # only when the arm is actually raised in front (hand above the shoulder): in a walk the
            # shoulder sits under the chin and must stay behind it, or the chin gets seams
            raised = W['handN']['head'][1] < W['armN']['head'][1] + 2
            front = [[raised and owner[y, x] in near and pre[y][x] not in '.O' for x in range(C)] for y in range(C)]
            for y in range(C):
                for x in range(C):
                    if front[y][x]: can[y][x] = pre[y][x]
            for y in range(C):
                for x in range(C):
                    if not front[y][x] and can[y][x] not in '.' and owner[y, x] not in near:
                        if any(0 <= y + a < C and 0 <= x + b_ < C and front[y + a][x + b_]
                               for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) and HEADMASK(x, y, dx, dy):
                            can[y][x] = 'O'
        out = [r[:] for r in can]
        for y in range(C):
            for x in range(C):
                if can[y][x] == '.':
                    for ddy, ddx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + ddy, x + ddx
                        if 0 <= yy < C and 0 <= xx < C and can[yy][xx] not in '.O': out[y][x] = 'O'; break
        im = Image.new('RGBA', (C, C), (0, 0, 0, 0))
        for y in range(C):
            for x in range(C):
                if out[y][x] != '.': im.putpixel((x, y), RGB[out[y][x]] + (255,))
        return im

    def overlay(self, img, pose=None, scale=8, bg=(40, 32, 70)):
        W = self.joints(pose)
        base = Image.new('RGBA', img.size, bg + (255,)); base.alpha_composite(img)
        big = base.resize((C * scale, C * scale), Image.NEAREST); d = ImageDraw.Draw(big)
        for b in ORDER:
            h, t = W[b]['head'], W[b]['tail']
            col = (80, 220, 255) if BONES[b][6] == 'n' else (255, 120, 200) if BONES[b][6] == 'f' else (255, 220, 90)
            d.line([(h[0] * scale, h[1] * scale), (t[0] * scale, t[1] * scale)], fill=col, width=3)
            d.ellipse([h[0] * scale - 5, h[1] * scale - 5, h[0] * scale + 5, h[1] * scale + 5], outline=(255, 255, 255), width=2)
        return big

def _ang(v): return math.degrees(math.atan2(v[1], v[0]))
def _rest_dir(b):
    _, h, t, *_ = BONES[b]; return _ang((t[0] - h[0], t[1] - h[1]))
def _len(b):
    _, h, t, *_ = BONES[b]; return math.hypot(t[0] - h[0], t[1] - h[1])

def leg_ik(rig, pose, side, ankle, foot_deg=0.0, knee='fwd'):
    """Set thigh/shin/foot angles in `pose` so the ankle lands on `ankle` (world px).
    The knee bends forward (toward screen-left, the facing). foot_deg tilts the foot from flat
    (+ = toe down, for push-off)."""
    th, sh, ft = 'thigh' + side, 'shin' + side, 'foot' + side
    for b in (th, sh, ft): pose[b] = 0.0
    W = rig.joints(pose)
    hip = W[th]['head']; par = W['pelvis']['acc']
    a, b_ = _len(th), _len(sh)
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]
    L = max(1e-3, math.hypot(dx, dy))
    # 3/4 view: the knee bends toward the facing (screen-left), foreshortened, so it travels less
    # sideways than in a true side view. Knee = midpoint pushed out along the side of the leg facing -x.
    slack = math.sqrt(max(0.0, ((a + b_) / 2) ** 2 - (L / 2) ** 2))
    nx, ny = dy / L, -dx / L                          # a perpendicular to hip->ankle
    if nx > 0: nx, ny = -nx, -ny                      # make it point toward the facing (-x)
    kx = hip[0] + dx * 0.5 + nx * slack * 0.8
    ky = hip[1] + dy * 0.5 + ny * slack * 0.8
    k = math.atan2(ky - hip[1], kx - hip[0])
    thigh_abs = math.degrees(k); shin_abs = _ang((ankle[0] - kx, ankle[1] - ky))
    pose[th] = thigh_abs - _rest_dir(th) - par
    pose[sh] = shin_abs - _rest_dir(sh) - (par + pose[th])
    # keep the foot level with the ground (plus any requested tilt)
    pose[ft] = -(par + pose[th] + pose[sh]) + (foot_deg if side == 'F' or True else 0) * (-1 if BONES[ft][2][0] > BONES[ft][1][0] else 1)
    return pose

def arm_swing(pose, side, swing, elbow=0.0):
    """Swing an arm from the shoulder (+ = forward, toward screen-left) and bend the elbow forward."""
    pose['arm' + side] = swing
    pose['fore' + side] = elbow
    return pose

# ---------------------------------------------------------------------------------------------
# Arm posing in facing terms, with real joint limits, so forward/back never flips between arms.
#   phi   : where the upper arm points, measured from hanging straight down toward the FACING
#           (screen-left): 0 down, 90 straight forward, 180 straight up, -45 swung back.
#   out   : lift the arm out to its own side (near arm toward screen-right, far arm toward
#           screen-left). The sprite's natural splay is built in and fades as the arm rises.
#   bend  : elbow, 0..145. Folds toward the front of the arm (forward/up), or toward the head
#           when inward=True (fists over the head). Never bends backward.
#   wrist : hand tilt, -40..40.
# A forward-reaching arm also comes toward the camera, so it is foreshortened a little.
ARM_LIMITS = {'phi': (-60, 190), 'out': (-0.3, 1.5), 'bend': (0, 145), 'wrist': (-40, 40)}
def _clamp(v, lo_hi): return max(lo_hi[0], min(lo_hi[1], v))
def _splay(side):
    d = _rest_dir('arm' + side); r = math.radians(d)
    return math.cos(r) / math.sin(r)               # rest x-offset relative to straight down

def arm(rig, pose, side, phi=None, out=0.0, bend=0.0, wrist=0.0, inward=False):
    """Pose arm `side` ('N' near / 'F' far). phi=None keeps the sprite's rest arm."""
    sx = 1 if side == 'N' else -1
    up, lo, en = 'arm' + side, 'fore' + side, 'hand' + side
    for b in (up, lo, en): pose[b] = 0.0; pose.pop(b + '_s', None)
    bend = _clamp(bend, ARM_LIMITS['bend']); wrist = _clamp(wrist, ARM_LIMITS['wrist'])
    if phi is None:
        a_up = _rest_dir(up); s_up = 1.0
    else:
        phi = _clamp(phi, ARM_LIMITS['phi']); out = _clamp(out, ARM_LIMITS['out'])
        r = math.radians(phi)
        v = (-math.sin(r), math.cos(r))
        k = _splay(side) * max(0.0, math.cos(r)) + sx * out
        v = (v[0] + k, v[1]); a_up = _ang(v)
        s_up = 1.0 - 0.22 * max(0.0, math.sin(r)) * (1 if phi < 150 else 0.5)
    # elbow: fold toward the arm's front (screen clockwise = toward the facing for a hanging arm),
    # or toward the head's centre line for fists overhead
    fold = 1 if not inward else (1 if side == 'F' else -1)
    a_lo = a_up + fold * bend
    W = rig.joints(pose)
    pose[up] = a_up - _rest_dir(up) - W['spine']['acc']; pose[up + '_s'] = s_up
    W = rig.joints(pose)
    pose[lo] = a_lo - _rest_dir(lo) - W[up]['acc']
    pose[lo + '_s'] = 1.0 - 0.25 * math.sin(math.radians(bend)) * (0.6 if not inward else 1.0)
    # the sprite's hands hang bent at the wrist; as the arm rises the wrist straightens so the
    # hand carries on the line of the forearm instead of curling back toward the body
    rel = (_rest_dir(en) - _rest_dir(lo) + 180) % 360 - 180
    lift = 0.0 if phi is None else min(1.0, max(0.0, phi / 80.0))
    pose[en] = fold * wrist - rel * lift
    return pose

KNEE_FLAT = 0.6
def leg_ik2(rig, pose, side, ankle, foot_deg=0.0, max_bend=25.0):
    """Leg IK made for 64px: the knee may bend at most `max_bend` degrees (always forward, toward
    the facing). If the ankle is closer than that bend allows, the leg shortens a little instead
    (3/4 foreshortening, down to 80%) so a 1px bob never turns into a sharp zigzag knee."""
    th, sh, ft = 'thigh' + side, 'shin' + side, 'foot' + side
    for b in (th, sh, ft): pose[b] = 0.0; pose.pop(b + '_s', None)
    W = rig.joints(pose)
    hip = W[th]['head']; par = W['pelvis']['acc']
    a, b_ = _len(th) * LEG_SCALE[0], _len(sh) * LEG_SCALE[0]
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]; L = max(1e-3, math.hypot(dx, dy))
    def reach(beta):
        return math.sqrt(a * a + b_ * b_ + 2 * a * b_ * math.cos(math.radians(beta)))
    k = 1.0
    if L > a + b_: k = L / (a + b_); beta = 0.0          # stretch a hair rather than float the foot
    elif reach(max_bend) > L:
        lo, hi = 0.0, max_bend                               # bend just enough
        for _ in range(40):
            mid = (lo + hi) / 2
            if reach(mid) > L: lo = mid
            else: hi = mid
        beta = (lo + hi) / 2
        if reach(beta) > L + 0.05: k = max(0.8, L / reach(beta))
    else:
        beta = max_bend; k = max(0.8, L / reach(beta))
    A, B = a * k, b_ * k
    # angle at the hip between hip->ankle and hip->knee
    c = (A * A + L * L - B * B) / (2 * A * L); c = max(-1.0, min(1.0, c)); alpha = math.degrees(math.acos(c))
    base = _ang((dx, dy))
    # the knee goes toward the facing (screen-left): pick the side of hip->ankle that has smaller x
    cand = [base + alpha, base - alpha]
    th_abs = min(cand, key=lambda g: math.cos(math.radians(g)))
    kx, ky = hip[0] + A * math.cos(math.radians(th_abs)), hip[1] + A * math.sin(math.radians(th_abs))
    # 3/4 view: the knee comes forward AND toward the camera, so on screen it moves sideways less
    # than in a side view. Pull it back toward the hip-ankle line (KNEE_FLAT) and let the bones
    # foreshorten to fit.
    ux, uy = dx / L, dy / L; t = (kx - hip[0]) * ux + (ky - hip[1]) * uy
    px, py = hip[0] + ux * t, hip[1] + uy * t
    kx, ky = px + (kx - px) * KNEE_FLAT, py + (ky - py) * KNEE_FLAT
    th_abs = _ang((kx - hip[0], ky - hip[1])); sh_abs = _ang((ankle[0] - kx, ankle[1] - ky))
    pose[th] = th_abs - _rest_dir(th) - par; pose[th + '_s'] = math.hypot(kx - hip[0], ky - hip[1]) / _len(th)
    pose[sh] = sh_abs - _rest_dir(sh) - (par + pose[th]); pose[sh + '_s'] = math.hypot(ankle[0] - kx, ankle[1] - ky) / _len(sh)
    pose[ft] = -(par + pose[th] + pose[sh]) + foot_deg * (-1 if BONES[ft][2][0] > BONES[ft][1][0] else 1)
    return pose

def set_spine(points, names=None):
    """Rebuild the torso as a chain of spine bones through `points` (pelvis top first, chest top last).
    The last bone keeps the name 'spine' so the neck and arms stay attached to it. Radii run from
    the waist (2.4) to the chest (4.6) along the chain. Call before Rig()."""
    global ORDER, LIMB
    for b in [b for b in BONES if b.startswith('spine')]: del BONES[b]
    n = len(points) - 1
    names = names or [f'spine{i + 1}' for i in range(n - 1)] + ['spine']
    segs = [math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]) for i in range(n)]
    tot = sum(segs); acc = 0.0; par = 'pelvis'
    for i in range(n):
        r0 = 2.4 + 2.2 * (acc / tot); acc += segs[i]; r1 = 2.4 + 2.2 * (acc / tot)
        BONES[names[i]] = (par, tuple(points[i]), tuple(points[i + 1]), r0, r1, 11, 'c'); par = names[i]
    order = ['pelvis'] + names + [b for b in BONES if b != 'pelvis' and b not in names]
    ORDER[:] = order
    LIMB.clear(); LIMB.update({b: (b[-1] if b[-1] in 'FN' and not b.startswith('spine') else 'body') for b in BONES})
    _REST3.clear() if '_REST3' in globals() else None
