"""Alien walk cycle (8 frames) + idle (2) + cast (3) for the fight scene, 64x64 each.
Reuses the capsule rig and head from art/awaken.py so the body shading and seamless joints match.
Usage: python3 alien_walk.py OUT_SHEET.png [PREVIEW.png]"""
import sys, math, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'awaken.py')).read()
src = src[:src.index('def lerp')].replace("/mnt/project-files/art/main-character/alien_base_64_charmap.txt",
                                          os.path.join(HERE, '..', 'alien_base_64_charmap.txt'))
exec(src)   # defines P, C, render(), cx ...

GROUND = 61.5
def leg(hipx, hipy, phase, stride=5.0, lift=2.6):
    """phase 0..1. Foot slides back on the ground for the first half, swings forward lifted in the second."""
    if phase < 0.5:
        u = phase / 0.5; fx = hipx + stride * (1 - 2 * u); fy = GROUND
    else:
        u = (phase - 0.5) / 0.5; fx = hipx + stride * (2 * u - 1); fy = GROUND - lift * math.sin(u * math.pi)
    ax, ay = fx - 1.0, fy - 1.0
    # knee: halfway, pushed forward (+x) so it bends like a knee
    L = math.hypot(ax - hipx, ay - hipy); bend = max(0.0, 15.5 - L) * 0.9 + 0.6
    kx, ky = (hipx + ax) / 2 + bend, (hipy + ay) / 2
    return ((hipx, hipy), (kx, ky)), ((kx, ky), (ax, ay)), ((ax, ay + 0.5), (ax + 3.5, ay + 0.8))

def pose(phase, bob, arm_swing, cast=0.0):
    hy = 46.5 + bob
    lt, ls, lf = leg(cx - 3.5, hy, phase % 1)
    rt, rs, rf = leg(cx + 3.5, hy, (phase + 0.5) % 1)
    parts = [None] * 15
    parts[0] = (lt[0], lt[1], 4.0, 3.4); parts[1] = (rt[0], rt[1], 4.0, 3.4)
    parts[2] = ((cx, 44 + bob), (cx, 46.5 + bob), 5.6, 5.2)
    parts[3] = (ls[0], ls[1], 3.1, 2.6); parts[4] = (rs[0], rs[1], 3.1, 2.6)
    parts[5] = (lf[0], lf[1], 2.3, 1.9); parts[6] = (rf[0], rf[1], 2.3, 1.9)
    parts[7] = ((cx, 35 + bob), (cx + 0.5, 43.5 + bob), 5.4, 5.2)
    parts[8] = ((cx, 30 + bob), (cx, 35 + bob), 2.2, 2.6)
    def arm(sx, sy, swing, reach=0.0):
        out = -1.6 if sx < cx else 1.6          # arms hang a little away from the body
        ex, ey = sx + out + swing * 2.2, sy + 7.5
        wx, wy = ex + out * 0.6 + swing * 2.6, ey + 6.0
        if reach:   # cast: arm thrust forward toward the enemy, palm out
            ex, ey = ex * (1 - reach) + (sx + 7) * reach, ey * (1 - reach) + (sy + 2) * reach
            wx, wy = wx * (1 - reach) + (sx + 15) * reach, wy * (1 - reach) + (sy - 1) * reach
        return ((sx, sy), (ex, ey), 2.6, 2.3), ((ex, ey), (wx, wy), 2.3, 2.1), ((wx, wy + 1), (wx, wy + 1.5), 2.8, 2.6)
    a = arm(25, 35 + bob, -arm_swing); b = arm(38, 35 + bob, arm_swing, cast)
    parts[9], parts[11], parts[13] = a; parts[10], parts[12], parts[14] = b
    # the approved head looks toward screen-left, so build the body facing left too;
    # the game flips the whole sprite (flip_h) so the alien faces the enemy on the right
    M = lambda pt: (63.0 - pt[0], pt[1])
    parts = [(M(p_[0]), M(p_[1]), p_[2], p_[3]) for p_ in parts]
    return parts, int(round(bob))

def toimg(can):
    im = Image.new('RGBA', (C, C), (0, 0, 0, 0))
    for y in range(C):
        for x in range(C):
            k = can[y][x]
            if k != '.': im.putpixel((x, y), tuple(int(P[k][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    return im

frames = []
N = 8
for i in range(N):                      # walk
    ph = i / N
    bob = -1.0 if i % 4 in (1, 2) else 0.0
    parts, hd = pose(ph, bob, math.sin(ph * 2 * math.pi) * 0.9)
    frames.append(toimg(render(parts, hd, 0.0)))
for b in (0.0, 0.0):                    # idle: feet planted, breathe (head bob added in engine)
    parts, hd = pose(0.25, b, 0.15)
    frames.append(toimg(render(parts, hd, 0.0)))
parts, hd = pose(0.25, 0, 0.15)
frames[-1] = toimg(render(parts, 1, 0.0))   # idle frame 2: head 1px lower
for r in (0.4, 0.8, 1.0):               # cast
    parts, hd = pose(0.25, 0, 0.1, r)
    frames.append(toimg(render(parts, 0, 0.6 if r > 0.5 else 0.0)))
sheet = Image.new('RGBA', (C * len(frames), C))
for i, f in enumerate(frames): sheet.paste(f, (i * C, 0))
sheet.save(sys.argv[1]); print(len(frames), 'frames ->', sys.argv[1])
if len(sys.argv) > 2:
    pv = Image.new('RGBA', sheet.size, (160, 28, 60, 255)); pv.alpha_composite(sheet)
    pv.resize((sheet.width * 4, C * 4), Image.NEAREST).save(sys.argv[2])
