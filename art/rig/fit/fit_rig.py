"""Fit v2: joints are shared points (a child starts exactly where its parent ends), so the skeleton
stays a real skeleton; hill-climb the points and radii so the render matches the approved sprite."""
import sys, json, random, math, copy
sys.path.insert(0, '/home/user/repo/art/rig')
import numpy as np
import alien_rig as AR
from PIL import Image
ref = np.array(Image.open('/home/user/repo/art/alien_base_64.png').convert('RGBA'))
refm = ref[..., 3] > 0
ROWS = slice(29, 64)
def lum(a): return (a[..., 0].astype(float) + a[..., 1] + a[..., 2]) / 765
refl = lum(ref)
HEADPT = (30.5, 31.0)                                   # where the approved head sits; fixed
J0 = {k: list(v) for k, v in {
    'hip': (31.5, 48.0), 'waist': (31.3, 43.8), 'chest': (31.4, 37.0), 'nbase': (31.0, 34.0),
    'shF': (27.2, 37.8), 'elF': (22.4, 44.0), 'wrF': (18.8, 49.4), 'hdF': (18.4, 50.6),
    'shN': (35.8, 37.2), 'elN': (40.6, 43.2), 'wrN': (43.0, 49.4), 'hdN': (43.2, 50.6),
    'hpF': (29.0, 48.6), 'knF': (26.6, 54.6), 'anF': (24.8, 60.0), 'toF': (21.2, 60.8),
    'hpN': (34.0, 48.6), 'knN': (36.8, 54.6), 'anN': (38.8, 60.0), 'toN': (41.5, 60.8),
}.items()}
R0 = {'pelvis': [4.4, 3.6], 'spine': [3.6, 5.0], 'neck': [2.0, 1.8],
      'thighF': [3.0, 2.4], 'shinF': [2.4, 2.0], 'footF': [2.0, 1.6], 'armF': [2.1, 1.8], 'foreF': [1.8, 1.6], 'handF': [2.4, 2.2],
      'thighN': [3.2, 2.6], 'shinN': [2.6, 2.1], 'footN': [2.1, 1.7], 'armN': [2.2, 1.9], 'foreN': [1.9, 1.7], 'handN': [2.5, 2.3]}
SPEC = {  # bone: (parent, head joint, tail joint, z, side)
    'pelvis': (None, 'hip', 'waist', 10, 'c'), 'spine': ('pelvis', 'waist', 'chest', 11, 'c'), 'neck': ('spine', 'nbase', 'HEAD', 12, 'c'),
    'thighF': ('pelvis', 'hpF', 'knF', 2, 'f'), 'shinF': ('thighF', 'knF', 'anF', 3, 'f'), 'footF': ('shinF', 'anF', 'toF', 4, 'f'),
    'armF': ('spine', 'shF', 'elF', 1, 'f'), 'foreF': ('armF', 'elF', 'wrF', 1, 'f'), 'handF': ('foreF', 'wrF', 'hdF', 1, 'f'),
    'thighN': ('pelvis', 'hpN', 'knN', 20, 'n'), 'shinN': ('thighN', 'knN', 'anN', 21, 'n'), 'footN': ('shinN', 'anN', 'toN', 22, 'n'),
    'armN': ('spine', 'shN', 'elN', 30, 'n'), 'foreN': ('armN', 'elN', 'wrN', 31, 'n'), 'handN': ('foreN', 'wrN', 'hdN', 32, 'n'),
}
def build(J, R):
    out = {}
    for b, (par, h, t, z, side) in SPEC.items():
        hp = tuple(J[h]); tp = HEADPT if t == 'HEAD' else tuple(J[t])
        out[b] = (par, hp, tp, R[b][0], R[b][1], z, side)
    return out
rig = AR.Rig()
def score(J, R):
    AR.BONES.clear(); AR.BONES.update(build(J, R))
    im = np.array(rig.render({}, head=True)); m = im[..., 3] > 0
    a, b = m[ROWS], refm[ROWS]
    iou = (a & b).sum() / max(1, (a | b).sum())
    both = a & b
    tone = 1 - np.abs(lum(im)[ROWS][both] - refl[ROWS][both]).mean()
    # keep it a sane skeleton: limbs keep sensible lengths, neck short
    pen = 0
    L = lambda p, q: math.hypot(J[p][0] - J[q][0], J[p][1] - J[q][1])
    for p, q, lo in (('shF', 'elF', 5), ('elF', 'wrF', 5), ('shN', 'elN', 5), ('elN', 'wrN', 5),
                     ('hpF', 'knF', 4.5), ('knF', 'anF', 4.5), ('hpN', 'knN', 4.5), ('knN', 'anN', 4.5)):
        pen += max(0, lo - L(p, q)) * 0.02
    pen += max(0, math.hypot(J['nbase'][0] - HEADPT[0], J['nbase'][1] - HEADPT[1]) - 2.0) * 0.05
    pen += max(0, J['chest'][1] - 35.5) * 0.05                 # shoulders sit right under the chin (short neck)
    pen += max(0, J['shN'][1] - 36.5) * 0.03 + max(0, J['shF'][1] - 37.0) * 0.03
    return iou + 0.25 * tone - pen
J, R = copy.deepcopy(J0), copy.deepcopy(R0)
if len(sys.argv) > 2:
    d0 = json.load(open(sys.argv[2])); J, R = d0['J'], d0['R']
bs = score(J, R); print('start', round(bs, 4))
rng = random.Random(2)
N = int(sys.argv[1])
for it in range(N):
    J2, R2 = copy.deepcopy(J), copy.deepcopy(R)
    if rng.random() < 0.7:
        k = rng.choice(list(J2)); i = rng.randrange(2); J2[k][i] += rng.choice([-1, 1]) * rng.choice([0.25, 0.5, 1.0])
    else:
        k = rng.choice(list(R2)); i = rng.randrange(2); R2[k][i] = max(1.2, R2[k][i] + rng.choice([-0.2, 0.2, -0.4, 0.4]))
    s = score(J2, R2)
    if s >= bs: J, R, bs = J2, R2, s
    if it % 500 == 0: print(it, round(bs, 4), flush=True)
print('final', round(bs, 4))
json.dump({'J': J, 'R': R}, open('/home/user/rig/fit2.json', 'w'))
