exec(open('iterate.py').read().split("results = []")[0])
import copy
FULL = ['stray','holes','specks','noise','ground','outline','stray','holes','specks','noise','outline','stray','noise','stray']
BASE_SRC = SRC; BASE_BONES = copy.deepcopy(AR.BONES)
SMOOTH_OLD = "tilt = -5 if u < 0.06 else (7 if u > 0.4 else 0)"
SMOOTH_NEW = ("ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(min(1.0, max(0.0, (x - a) / (b - a))))\n"
              "        tilt = -5 * (1 - ss(0.0, 0.14, u)) + 7 * ss(0.30, 0.5, u)")
def make(cfg):
    global SRC
    AR.BONES.clear(); AR.BONES.update(copy.deepcopy(BASE_BONES))
    if 'ffr' in cfg:
        b = list(AR.BONES['footF']); b[3], b[4] = cfg['ffr']; AR.BONES['footF'] = tuple(b)
    s = BASE_SRC
    if 'fn' in cfg: s = s.replace("FOOT_N = (1, 0.8)", f"FOOT_N = (1, {cfg['fn']})")
    if cfg.get('smooth'): s = s.replace(SMOOTH_OLD, SMOOTH_NEW)
    if cfg.get('stamp'): s = s.replace("'collar': True}", "'collar': True, 'foot_stamp': True, 'foot_roll': %s}" % cfg.get('roll', 1.0))
    if 'bend' in cfg: s = s.replace("max_bend=(60 if lift", f"max_bend=({cfg['bend']} if lift")
    if 'lift' in cfg: s = s.replace("H = ", f"H = {cfg['lift']} if True else ", 1) if "H = " in s else s
    SRC = s
    frames, g = build({'A': 3.9, 'ARM': 1.2})
    grids = [to_grid(f) for f in frames]; tot = 0
    for gr, m in zip(grids, g['masks']):
        PROTECT.clear(); PROTECT.update(m)
        for f in FULL: FIX[f](gr)
        tot += check(gr)['total']
    imgs = [to_img(gr) for gr in grids]
    return imgs, tot, g
def foot_px(img):
    # pixels in rows 56-63, split into far (left half of the feet) and near by connected blobs
    a = img.load(); pts = [(x, y) for y in range(55, 64) for x in range(64) if a[x, y][3] > 0]
    return len(pts)
ROUNDS = [
  ("v4 (current)", {}),
  ("A: stamped feet, same size every frame", {'stamp': True}),
  ("B: A + smooth heel-toe roll", {'stamp': True, 'smooth': True}),
  ("C: B + calmer swing knee", {'stamp': True, 'smooth': True, 'bend': 50}),
]
import sys as _s
rows = []
for lab, cfg in ROUNDS:
    imgs, tot, g = make(cfg)
    fp = [foot_px(i) for i in imgs]
    rows.append((lab, imgs, tot)); print(lab, 'issues', tot, 'foot px', min(fp), max(fp))
import pickle; pickle.dump([(l, [f.tobytes() for f in fr], t) for l, fr, t in rows], open('/home/user/shots/feetrounds.pkl', 'wb'))
bg = (40, 32, 70); S = 4; sel = (0, 2, 4, 6, 8, 10)
sheet = Image.new('RGB', (len(sel) * (40 * S + 4) + 4, len(rows) * (26 * S + 20)), (20, 16, 40)); d = ImageDraw.Draw(sheet)
for r_, (lab, fr, tot) in enumerate(rows):
    d.text((6, r_ * (26 * S + 20) + 3), f"{lab}   checker issues {tot}", fill=(255, 255, 255))
    for k, i in enumerate(sel):
        b = Image.new('RGBA', (64, 64), bg + (255,)); b.alpha_composite(fr[i]); b = b.crop((12, 38, 52, 64))
        sheet.paste(b.resize((40 * S, 26 * S), Image.NEAREST), (4 + k * (40 * S + 4), r_ * (26 * S + 20) + 16))
sheet.save('/home/user/shots/feetrounds_zoom.png')
N = len(rows[0][1]); gif = []
for i in range(N * 3):
    c = Image.new('RGBA', (len(rows) * 70, 80), bg + (255,)); dd = ImageDraw.Draw(c)
    for k, (lab, fr, _) in enumerate(rows):
        dd.text((k * 70 + 3, 1), lab.split(':')[0].split(' ')[0], fill=(255, 255, 255)); c.alpha_composite(fr[i % N], (k * 70 + 3, 12))
    gif.append(c.resize((c.width * 4, c.height * 4), Image.NEAREST).convert('P'))
gif[0].save('/home/user/shots/feetrounds.gif', save_all=True, append_images=gif[1:], duration=62, loop=0)
