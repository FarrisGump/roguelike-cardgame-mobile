exec(open('feetrounds.py').read().split("import sys as _s")[0])
imgs, tot, g = make(ROUNDS[3][1]); print('issues', tot)
N = len(imgs); bg = (40, 32, 70)
raw = Image.new('RGBA', (64 * N, 64)); [raw.paste(f, (i * 64, 0)) for i, f in enumerate(imgs)]
O = '/mnt/project-files/art/main-character/walk-clean/'
raw.save(O + 'alien_walk_clean_v5_sheet_64.png')
A = 3.9; step = 2 * A * 0.92 / (N / 2); g2 = []
for k in range(N * 4):
    c = Image.new('RGBA', (96, 72), bg + (255,)); dd = ImageDraw.Draw(c)
    dd.rectangle([0, 62, 96, 72], fill=(58, 46, 96)); off = (k * step) % 12
    for gx in range(-12, 108, 12): dd.rectangle([int(gx + off), 63, int(gx + off) + 5, 63], fill=(90, 74, 140))
    c.alpha_composite(imgs[k % N], (16, 2)); g2.append(c.resize((96 * 6, 72 * 6), Image.NEAREST).convert('P'))
g2[0].save(O + 'alien_walk_clean_v5.gif', save_all=True, append_images=g2[1:], duration=62, loop=0)
