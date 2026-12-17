"""Walk on the 3-bone spine (spine iteration 3, picked by the person) with more frames and bigger
leg motion. Usage: python3 walk12.py [N frames] [stride A] [lift H]"""
import sys, math; sys.path.insert(0, '/home/user/repo/art/rig')
import alien_rig as AR
from alien_rig import Rig, C, leg_ik2, arm
from PIL import Image, ImageDraw
AR.set_spine([(30.55, 43.05), (29.9, 40.6), (30.6, 37.9), (33.15, 35.5)])
r = Rig()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
A = float(sys.argv[2]) if len(sys.argv) > 2 else 3.4      # half stride (px along the ground)
H = float(sys.argv[3]) if len(sys.argv) > 3 else 2.6      # swing-foot lift
FWD = (-0.92, 0.25)
aF = AR.BONES['shinF'][2]; aN = AR.BONES['shinN'][2]
aF = (28.4, aF[1]); aN = (34.8, aN[1])     # each foot's stride is centred under its own hip (lanes in 3/4)     # feet track under the body; front leg turned in
FOOT_N = (1, 0.8)
POST = {'spine1': 6, 'spine2': -4, 'spine': -7}; PELVIS0 = 8.0
LEAN = 9.0; HEAD_TIP = 0.0; LEG_LONG = 2.0   # LEG_LONG: px added to the legs (body rises by it)
AR.LEG_SCALE[0] = 1.0 + LEG_LONG / 11.0
FEET_BACK = 1.25   # px the foot lanes move back with the hips
aF = (aF[0] + FEET_BACK, aF[1]); aN = (aN[0] + FEET_BACK, aN[1])
HIPS_BACK = 2.0   # px the hips sit behind the head/chest line (opposite the facing); head held in place
#  # HEAD_TIP: the head tips forward with the body (deg)
#    # forward lean (deg): the head and chest lead, the hips follow
def bob(u):
    """Per step: sink 1px after contact, rise fast through passing to the top, settle. Whole px."""
    u %= 0.5; u /= 0.5
    v = 1 if u < 0.15 else (1 if u < 0.45 else (0 if u < 0.6 else (-1 if u < 0.85 else 0)))
    return 0 if u < 0.05 else v
def foot(u):
    u %= 1.0
    if u < 0.5:                              # stance: planted, slides back at constant speed
        f = A - 4 * A * u; lift = 0.0
        tilt = -5 if u < 0.06 else (7 if u > 0.4 else 0)          # heel strike / toe push-off
    else:                                    # swing: knee drives forward, foot follows
        v = (u - 0.5) / 0.5
        f = -A + 2 * A * (0.5 - 0.5 * math.cos(math.pi * v))
        lift = H * math.sin(math.pi * min(1.0, v * 1.15)) ** 1.1      # peaks a bit early
        tilt = 9 * (1 - v) - 3 * v                                   # toe trails, then lifts to land
    return f, lift, tilt
def _stance(u):
    u %= 1.0; return u < 0.5
def _leg_len(side):
    return AR._len('thigh' + side) + AR._len('shin' + side)
def _flex(u):
    """Stance knee flex (deg) through the stance phase: loading response ~12, midstance ~4,
    terminal stance ~0 while the heel rises (leg effectively lengthens)."""
    u %= 1.0
    return 12 if u < 0.1 else (6 if u < 0.2 else (4 if u < 0.35 else 0))
def _eff(side, u):
    a, b = AR._len('thigh' + side) * AR.LEG_SCALE[0], AR._len('shin' + side) * AR.LEG_SCALE[0]; be = math.radians(_flex(u))
    L = math.sqrt(a * a + b * b + 2 * a * b * math.cos(be))
    if (u % 1.0) > 0.4: L += 0.3                  # heel rise: standing on the toes at push-off
    return L
def physics(t):
    """Centre of mass from the planted legs (inverted pendulum): the hips ride as high as the
    stance leg allows, so the body is highest over the planted foot (midstance) and lowest when
    both feet are down. Weight shifts sideways over the stance foot; the pelvis drops on the
    swing side and the swing-side hip rotates forward."""
    base = {'pelvis': PELVIS0}
    W0 = r.joints(base)
    need = []
    for side, a, ph in (('N', aN, t), ('F', aF, t + 0.5)):
        if not _stance(ph): continue
        f, _, _ = foot(ph); ank = (a[0] + FWD[0] * f, a[1] + FWD[1] * f)
        hip = W0['thigh' + side]['head']
        dx = ank[0] - hip[0]; L = _eff(side, ph)
        hy = ank[1] - math.sqrt(max(1.0, L * L - dx * dx))
        # each leg's own pendulum, measured from where it holds the hips at midstance
        mid = a[1] - math.sqrt(max(1.0, _eff(side, 0.25) ** 2 - (a[0] - hip[0]) ** 2)) - hip[1]
        need.append(hy - hip[1] - mid)                  # root dy that puts this hip where the leg allows
    return max(need) if need else 0.0              # both feet down: the shorter reach wins
DY = None
def frame(i):
    global DY
    if DY is None:                                 # normalise the bob: rest height = average
        raw = [physics(k / N) for k in range(N)]
        m = sum(raw) / N; DY = [max(-1.6, min(1.6, (v - m) * BOB_GAIN)) for v in raw]
    t = i / N
    nst = 1.0 if _stance(t) else -1.0             # +1 near foot planted, -1 far foot planted
    # lateral weight shift over the stance foot, peaking late in midstance (one sway per cycle)
    lat = 0.55 * math.cos(2 * math.pi * (t - 0.15))
    root = (lat * 0.85, round(DY[i]) + lat * 0.3)
    drop = 3.0 * math.sin(2 * math.pi * (t + 0.25)) * -1      # pelvis drops toward the swing leg
    p = {'root': (root[0], root[1] - LEG_LONG), 'pelvis': PELVIS0 + drop, 'collar': True}
    sway = 0.8 * math.sin(2 * math.pi * (t - 0.125))
    for j, (b, k, lk) in enumerate((('spine1', 0.3, 0.45), ('spine2', 0.35, 0.55), ('spine', 0.35, 0.0))):
        # chest counter-tilts against the pelvis drop so the shoulders and head stay level;
        # the lean grows up the spine (more in the chest than the waist) so the head leads
        p[b] = POST[b] + (-drop * 1.25 - 2 + sway) * k - LEAN * lk \
               + 0.8 * math.sin(2 * math.pi * (t - j * 0.125))
    # the chest itself stays near its own upright angle (a rotating chest lifts the near shoulder
    # into the chin); the lean happens in the lower spine and carries the chest forward
    chest_abs = r.joints(p)['spine']['acc'] + LEAN * 1.0
    def chest_fix(p, target=chest_abs - 0.25 * LEAN):
        p['spine'] += target - r.joints(p)['spine']['acc']
    chest_fix(p)
    # keep the centre of mass over the feet: as the chest goes forward the hips sit back a touch
    p['root'] = (p['root'][0] + LEAN * 0.06, p['root'][1])
    p['armF_off'] = (0.3, -1.2); p['armN_off'] = (-0.4, 0.5)
    p['head_rot'] = -HEAD_TIP
    rotf = 0.5 * math.cos(2 * math.pi * t)       # hip of the forward leg rotates forward with it
    p['thighN_off'] = (-rotf, 0.0); p['thighF_off'] = (rotf * 0.6, 0.0)
    for side, a, ph in (('N', aN, t), ('F', aF, t + 0.5)):
        f, lift, tilt = foot(ph)
        tgt = (a[0] + FWD[0] * f, a[1] + FWD[1] * f - lift)
        leg_ik2(r, p, side, tgt, tilt, max_bend=(60 if lift > 0.3 else _flex(ph) + 2))
        if side == 'N' and FOOT_N[0]:
            W = r.joints(p); cur = AR._rest_dir('footN') + W['footN']['acc']
            p['footN'] += (165 - tilt) - cur; p['footN_s'] = FOOT_N[1]; p['footN_flip'] = True
    if HIPS_BACK:
        # hips back along the facing axis, head and chest held where they were: shift the body back,
        # then lean the spine forward until the neck is back over the same spot
        nx0 = r.joints(p)['neck']['tail'][0]
        p['root'] = (p['root'][0] + HIPS_BACK, p['root'][1])
        for _ in range(4):
            nx = r.joints(p)['neck']['tail'][0]; err = nx - nx0
            if abs(err) < 0.05: break
            d = -math.degrees(math.atan2(err, 10.0))
            for b, k in (('spine1', 0.45), ('spine2', 0.55)): p[b] += d * k
            chest_fix(p)
        for side, a, ph in (('N', aN, t), ('F', aF, t + 0.5)):    # legs re-solved under the moved hips
            f, lift, tilt = foot(ph)
            tgt = (a[0] + FWD[0] * f, a[1] + FWD[1] * f - lift)
            leg_ik2(r, p, side, tgt, tilt, max_bend=(60 if lift > 0.3 else _flex(ph) + 2))
            if side == 'N' and FOOT_N[0]:
                W = r.joints(p); cur = AR._rest_dir('footN') + W['footN']['acc']
                p['footN'] += (165 - tilt) - cur; p['footN_s'] = FOOT_N[1]; p['footN_flip'] = True
    lag = t - 0.25                           # hands trail the legs by a quarter cycle (counterbalance)
    cN = math.cos(2 * math.pi * lag)
    arm(r, p, 'N', phi=min(12, -26 * cN + 2), out=0.18, bend=10 + 14 * max(0, -cN))
    arm(r, p, 'F', phi=24 * cN + 4, bend=14 + 12 * max(0, cN))
    return p
BOB_GAIN = 1.0
if __name__ == '__main__':
    tag = sys.argv[4] if len(sys.argv) > 4 else 'walk12'
    frames = [r.render(frame(i)) for i in range(N)]
    bg = (40, 32, 70); S = 6; cols = 6 if N % 6 == 0 else 4
    rows_ = (N + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (C * S + 6), rows_ * (C * S + 6)), (20, 16, 40))
    for i, im in enumerate(frames):
        b = Image.new('RGBA', im.size, bg + (255,)); b.alpha_composite(im)
        sheet.paste(b.resize((C * S, C * S), Image.NEAREST), ((i % cols) * (C * S + 6), (i // cols) * (C * S + 6)))
    sheet.save(f'/home/user/shots/{tag}.png')
    raw = Image.new('RGBA', (C * N, C)); [raw.paste(f, (i * C, 0)) for i, f in enumerate(frames)]
    raw.save(f'/home/user/shots/{tag}_sheet64.png')
    step = 2 * A * abs(FWD[0]) / (N / 2); dur = int(880 / N)      # same walking speed as the 8-frame cycle
    g2 = []
    for k in range(N * 3):
        c = Image.new('RGBA', (96, 72), bg + (255,)); d = ImageDraw.Draw(c)
        d.rectangle([0, 62, 96, 72], fill=(58, 46, 96)); off = (k * step) % 12
        for gx in range(-12, 108, 12): d.rectangle([int(gx + off), 63, int(gx + off) + 5, 63], fill=(90, 74, 140))
        c.alpha_composite(frames[k % N], (16, 2))
        g2.append(c.resize((96 * 6, 72 * 6), Image.NEAREST).convert('P'))
    g2[0].save(f'/home/user/shots/{tag}_ground.gif', save_all=True, append_images=g2[1:], duration=dur, loop=0)
