# Balanced, centred, round map icons. Silhouettes are masks ('#'); shading and ink outline are automatic.
from PIL import Image, ImageDraw
INK=(0x1b,0x17,0x33)
ACC={'fight':[(255,255,255),(0xff,0xb3,0xc1),(0xd9,0x57,0x7a),(0x6b,0x20,0x42)],
 'elite':[(255,255,255),(0xe8,0xcc,0xff),(0xb0,0x7a,0xe8),(0x5a,0x3a,0x7a)],
 'event':[(255,255,255),(0xbf,0xe0,0xff),(0x5f,0x9e,0xe8),(0x24,0x44,0x7a)],
 'rest':[(255,255,255),(0xb8,0xff,0xe0),(0x4f,0xd6,0xa8),(0x1f,0x6b,0x5c)],
 'treasure':[(255,255,255),(0xff,0xf0,0xb8),(0xf2,0xc3,0x5b),(0x7a,0x4f,0x1f)]}
PLATE={t:tuple(int(ACC[t][2][i]*.45+ACC[t][3][i]*.55) for i in range(3)) for t in ACC}
DIM={'w':'l','l':'a','a':'d','d':'d','x':'x'}

def sym(half):  # mirror left half (incl. centre column)
    return [r+r[-2::-1] for r in half]
class Lay:
    def __init__(s,dim=False): s.m={}; s.dim=dim
    def add(s,rows,cx=0,cy=0):
        h=len(rows); w=max(len(r) for r in rows)
        x0=cx-w//2; y0=cy-h//2
        for y,r in enumerate(rows):
            for x,ch in enumerate(r):
                if ch!='.': s.m[(x0+x,y0+y)]=ch
        return s
    def pts(s,pts,ch='#'):
        for p in pts: s.m[p]=ch
        return s
    def render(s):
        out={}
        M=s.m
        for (x,y),ch in M.items():
            if ch=='#':
                up=(x,y-1) in M; lf=(x-1,y) in M; dn=(x,y+1) in M; rt=(x+1,y) in M
                if not up and not lf: c='w'
                elif not up or not lf: c='l'
                elif not dn or not rt: c='d'
                else: c='a'
            elif ch=='o': c='x'   # explicit ink
            else: c=ch
            out[(x,y)]=DIM[c] if s.dim else c
        return out
def compose(*layers):
    out={}
    for L in layers:
        f=L.render()
        solid={k for k,v in f.items()}
        for (x,y) in solid:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                q=(x+dx,y+dy)
                if q not in solid: out[q]='x'
        out.update(f)
    return out
def disc(r,cx=0,cy=0,ch='#'):
    return [(x,y) for y in range(cy-r,cy+r+1) for x in range(cx-r,cx+r+1) if (x-cx)**2+(y-cy)**2<=r*r+r*0.6]
def ring(r,cx=0,cy=0):
    return [p for p in disc(r,cx,cy) if (p[0]-cx)**2+(p[1]-cy)**2>(r-1.2)**2+0.5]
def spark(x,y): return Lay().pts([(x,y),(x-1,y),(x+1,y),(x,y-1),(x,y+1)],'w')
def dot(x,y,c='w'): return Lay().pts([(x,y)],c)

# ---------- shared silhouettes
SWORD_V=['.#.','###','###','###','###','###','#####','.#.','.#.','###']
SWORD_V=[r.center(5,'.') for r in SWORD_V]
def sword_v(cy=0,cx=0,n=5):
    rows=['..w..']+['.lwa.']*n+['#####','..d..','..d..','.lal.']
    return Lay().add(rows,cx,cy)
def sword_d(flip=False,s=4,dim=False):
    L=Lay(dim)
    f=(lambda x,y:(-x,y)) if flip else (lambda x,y:(x,y))
    for i in range(-2,s+1):
        L.pts([f(i,-i)],'w' if not flip else 'l')
        if i<s: L.pts([f(i+1,-i)],'l' if not flip else 'a')
    L.pts([f(-4,0),f(-3,1),f(-1,3),f(0,4)],'a')
    L.pts([f(-2,2)],'a')
    L.pts([f(-3,3),f(-4,4)],'d'); L.pts([f(-5,5)],'l')
    return L
SHIELD=lambda r=5,cy=0,dim=False: Lay(dim).pts(disc(r,0,cy))
FACE=sym(['..###','.####','#####','#..##','#####','.####','..#.#'])   # 9 wide skull/demon
HORNS=sym(['#....','#....','##...','.##..'])                          # 9 wide
QM=['.###.','##.##','...##','..##.','..#..','.....','..#..']
QM_BIG=['.####.','##..##','##..##','...##.','..##..','..##..','......','..##..','..##..']
PLUS=lambda a=4: sym(['..'+'.'*(a-1)+'#']*(a-1)+['#'*(a+1)]) if False else None
def plus_rows(a=4,t=1):
    rows=[]
    for y in range(-a,a+1):
        rows.append(''.join('#' if (abs(x)<=t and abs(y)<=a) or (abs(y)<=t and abs(x)<=a) else '.' for x in range(-a,a+1)))
    return rows
def soft_plus(a=4,t=1):
    r=plus_rows(a,t); r=[list(x) for x in r]
    n=len(r)
    for (y,x) in [(0,a-t),(0,a+t),(n-1,a-t),(n-1,a+t),(a-t,0),(a+t,0),(a-t,n-1),(a+t,n-1)]: r[y][x]='.'
    return [''.join(x) for x in r]
HEART=sym(['.##.','####','####','.###','..##','...#'])
CHEST=sym(['.#####','######','......','###ww#' if False else '######','######','######'])
def chest(cy=0,w=11,dim=False,lock=True,open_=False):
    half=w//2
    lid=['.'+'#'*half,'#'*(half+1)]
    body=['#'*(half+1)]*3
    rows=sym(lid+['.'*(half+1)]+body)
    L=Lay(dim).add(rows,0,cy)
    if lock:
        y=cy-len(rows)//2+3
        L.pts([(0,y),(0,y+1)],'w'); L.pts([(-1,y),(1,y)],'#')
    return L
GEM=sym(['.##','###','.##','..#'])
COIN=sym(['.##','###','###','.##'])
def stack(x0,y0,n,dim=False):  # same coin stack as the merchant (explicit colours)
    L=Lay(dim); 
    L.add(['.ooo.','olwao'],x0,y0+1)
    y=y0+2
    for i in range(n):
        L.add(['ooooo'],x0,y); L.add(['olaao' if False else 'olaado'[0:5]],x0,y+1); y+=2
    L.add(['.ooo.'],x0,y)
    return L

D={t:[] for t in ACC}
F=D['fight']
F.append(compose(Lay(True).add(['..w..']+['.lwa.']*4+['#####','..d..','.lal.'],-4,1),Lay(True).add(['..w..']+['.lwa.']*4+['#####','..d..','.lal.'],4,1),sword_v(-1,n=6)))  # 1 three swords
F.append(compose(sword_v(-1,n=6)))                                          # 2 upright sword
F.append(compose(SHIELD(5,0,True),sword_v(-1,n=6)))                        # 3 sword over round shield
F.append(compose(Lay(True).add(sym(['######','######','######','.#####','..####','...###','....##']),0,0),sword_v(-1,n=6)))  # 4 sword on kite shield
F.append(compose(Lay(True).pts(ring(7)),sword_v(-1,n=6)))                  # 5 sword in a halo ring
F.append(compose(Lay(True).add(sym(['#...','#...','.#..','.#..','..#.']),0,-1),sword_v(-1,n=5)))  # 6 slash arcs either side
F.append(compose(sword_v(-1,n=7),SHIELD(4,2)))                              # 7 shield in front of tall sword
F.append(compose(Lay().add(sym(['..#','.##','###','.##','..#','..#','..#']),0,-2),Lay().add(sym(['####','.###']),0,3)))  # 8 spear head / dagger stout
F.append(compose(sword_v(-1,-2,n=6),sword_v(-1,2,n=6)))  # 9 twin swords
F.append(compose(Lay(True).add(sym(['..#','.##','###','###']),-4,-3),Lay(True).add(sym(['..#','.##','###','###']),4,-3),sword_v(-1,n=6)))  # 10 sword between two flames

E=D['elite']
E.append(compose(Lay().add(HORNS,0,-6),Lay().add(FACE,0,0)))                            # 1 horned skull
E.append(compose(Lay(True).add(sym(['#.#.#','#####']),0,-5),Lay().add(FACE,0,1)))          # 2 crown behind skull
E.append(compose(Lay().add(sym(['#.....','##....','.##...']),0,-4),Lay().add(FACE,0,1)))  # 3 wide horns
E.append(compose(Lay(True).add(sym(['..####','.#####','######','######','.#####','..####']),0,-1),Lay().add(FACE,0,1)))  # 4 big shade behind
E.append(compose(Lay(True).pts([(i,i) for i in range(-7,8)]+[(i,-i) for i in range(-7,8)]+[(-7,-6),(-6,-7),(7,6),(6,7),(-7,6),(-6,7),(7,-6),(6,-7)]),Lay().add(FACE,0,0)))  # 5 crossbones
E.append(compose(Lay(True).add(sym(['#..#.','#.##.','####.','#####']),0,-6),Lay().add(FACE,0,1)))  # 6 flames behind
E.append(compose(Lay().add(sym(['..###','.####','#####','#####','#..##','#####','.#.#.']),0,1),Lay().add(sym(['#...','##..']),0,-5)))  # 7 horned helm
E.append(compose(Lay(True).pts([p for p in ring(7) if (p[0]+p[1])%2==0]),Lay().add(FACE,0,0)))  # 8 spiked aura
E.append(compose(Lay().add(sym(['#...#','#...#','##..#']),0,-6),Lay().add(FACE,0,0)))          # 9 three horns
E.append(compose(Lay().add(HORNS,0,-5),Lay().pts(disc(4,0,1)),Lay().pts(disc(2,0,1),'x'),dot(-1,0)))  # 10 horned eye

U=D['event']
U.append(compose(Lay().add(QM_BIG,0,0)))                                              # 1 big ?
U.append(compose(Lay(True).pts(disc(6,0,0)),Lay().add(QM,0,0)))                        # 2 ? on orb
U.append(compose(Lay(True).add(['#'*9]*11,0,0),Lay().add(QM,0,0)))                     # 3 ? on card
U.append(compose(Lay(True).add(sym(['.....#','....##','...###','..####','.#####','######','.#####','..####','...###','....##','.....#']),0,0),Lay().add(QM,0,0)))  # 4 ? on diamond
U.append(compose(Lay().add(QM_BIG,0,0),spark(0,-8)))                                   # 5 ? with sparkle
U.append(compose(Lay(True).pts(disc(5,0,-1)),Lay(True).add(['#####','.###.'],0,6),Lay().add(QM,0,-1)))  # 6 crystal ball
U.append(compose(Lay(True).add(['#'*7]*9,-3,0),Lay(True).add(['#'*7]*9,3,0),Lay().add(QM,0,0)))  # 7 two cards fanned
U.append(compose(Lay(True).pts(ring(7)),Lay().add(QM_BIG,0,0)))                        # 8 ? in halo
U.append(compose(dot(-7,0),dot(7,0),dot(0,-8),Lay().add(QM_BIG,0,0)))                 # 9 orbit dots
U.append(compose(Lay(True).add(sym(['..###','.####','#####','#####','#####','.####','...##','....#']),0,0),Lay().add(QM,0,-1)))  # 10 speech bubble

R=D['rest']
R.append(compose(Lay().add(plus_rows(6,1))))                     # 1 big plus
R.append(compose(Lay(True).pts(disc(6)),Lay().add(plus_rows(4,1))))  # 2 plus on orb
R.append(compose(Lay(True).add(['..###.','.##...','##....','##....','##....','.##...','..###.'],-3,0),Lay().add(plus_rows(3,1),2,0)))  # 3 moon and plus
R.append(compose(Lay(True).pts([(i,i) for i in range(-6,7)]+[(i,-i) for i in range(-6,7)]),Lay().add(plus_rows(5,1))))  # 4 star
R.append(compose(Lay().add(soft_plus(6,2))))                     # 5 fat soft plus
R.append(compose(spark(-6,-6),spark(6,-6),spark(-6,6),spark(6,6),Lay().add(plus_rows(4,1))))  # 6 plus + 4 sparks
R.append(compose(Lay().add(HEART,0,0),Lay().add(plus_rows(2,0),0,-1) if False else Lay().add(['.w.','www','.w.'],0,-1)))  # 7 heart with plus
R.append(compose(Lay(True).add(sym(['#....','##...','###..','.###.']),0,3),Lay().add(plus_rows(4,1),0,-1)))  # 8 plus with leaf wings
R.append(compose(Lay(True).pts(ring(7)),Lay().add(soft_plus(5,2))))  # 9 plus in halo
R.append(compose(Lay(True).add(soft_plus(6,2)),Lay().add(soft_plus(3,1))))  # 10 plus in plus

T=D['treasure']
T.append(compose(chest(0,13)))                                                  # 1 wide chest
T.append(compose(Lay().add(GEM,0,-6),chest(2,11)))                              # 2 gem on chest
T.append(compose(stack(-5,-6,3,True),stack(5,-6,3,True),chest(2,11)))           # 3 coin stacks both sides
T.append(compose(Lay(True).pts(disc(7,0,-1)),chest(2,11)))                       # 4 glow orb behind
T.append(compose(Lay(True).pts([(0,y) for y in range(-9,-3)]+[(i,-i-3) for i in range(-6,0)]+[(-i,-i-3) for i in range(-6,0)]),chest(2,11)))  # 5 rays
T.append(compose(Lay().add(sym(['...###','.#####','######']),0,-4),chest(2,11)))  # 6 dome lid
T.append(compose(Lay().add(sym(['#.#.#','#####']),0,-6),chest(2,11)))           # 7 crown on chest
T.append(compose(Lay().add(COIN,0,-7),chest(2,11)))                              # 8 coin on chest
T.append(compose(spark(-6,-6),spark(6,-6),chest(1,11)))                         # 9 sparkles
T.append(compose(stack(0,-7,2,True),Lay().add(GEM,-5,-4),Lay().add(GEM,5,-4),chest(2,11)))  # 10 gems + coins

def lighten(c,a): return tuple(int(v+(255-v)*a) for v in c)
def darken(c,a): return tuple(int(v*(1-a)) for v in c)
def plate(img,cx,cy,fill,r=6):
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            d=(x*x+y*y)**.5
            if d>r+.5: continue
            c=fill
            if d>r-.5: c=INK
            elif d>r-1.5: c=lighten(fill,.35)
            elif x+y<-r*.6: c=lighten(fill,.15)
            elif x+y>r*.7: c=darken(fill,.2)
            img.putpixel((cx+x,cy+y),c)
def draw(img,cx,cy,t,ic):
    pal={'x':INK,'w':ACC[t][0],'l':ACC[t][1],'a':ACC[t][2],'d':ACC[t][3]}
    for (x,y),ch in ic.items(): img.putpixel((cx+x,cy+y),pal[ch])
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=6
    order=['fight','elite','event','rest','treasure']; names=['fight','elite','unknown','rest','treasure']
    sheet=Image.new('RGB',(10*C,5*C),BG)
    for r,t in enumerate(order):
        for k,ic in enumerate(D[t]):
            plate(sheet,k*C+12,r*C+13,PLATE[t]); draw(sheet,k*C+12,r*C+13,t,ic)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+40),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+40))
    d=ImageDraw.Draw(out)
    for r in range(5):
        for k in range(10): d.text((k*C*S+4,r*C*S+2),f"{names[r][0].upper()}{k+1}",fill=(255,255,255),font_size=18)
    d.text((8,big.height+8),"Smaller preview (game size is about this x3)",fill=(255,240,184),font_size=20)
    out.save('bal_sheet.png')
