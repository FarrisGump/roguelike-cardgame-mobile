from r3 import comp, Lay, sym, disc, ring, spark, dot, FACE, QM, QM_BIG, plus_rows, soft_plus, ACC, INK, PLATE, plate, stack, GEM, STEEL, dimpal
from PIL import Image, ImageDraw
FI=ACC['fight']; EL=ACC['elite']; EV=ACC['event']; RE=ACC['rest']; TR=ACC['treasure']
def mir(L):
    M=Lay(L.dim); M.m={(-x,y):c for (x,y),c in L.m.items()}; return M
def blade(s=5):
    L=Lay()
    for i in range(0,s+1):
        L.pts([(i,-i)],'w')
        if i<s: L.pts([(i+1,-i)],'a'); L.pts([(i,-i-1)],'l')
    return L
def hilt(guard=1):
    L=Lay()
    g=[(-1,0),(-2,0),(-2,-1),(0,1),(0,2),(1,2)] if guard==1 else [(-1,0),(-2,0),(-2,-1),(-3,-1),(0,1),(0,2),(1,2),(1,3)]
    L.pts(g,'l'); L.pts([(-1,1)],'a')
    L.pts([(-2,2),(-2,3)],'d'); L.pts([(-3,3),(-3,4),(-4,3),(-4,4)],'l')
    return L
def sw(s=5,guard=1,flip=False):
    b,h=blade(s),hilt(guard)
    if flip: b,h=mir(b),mir(h)
    return [(b,STEEL),(h,FI)]
def shield(r=5,cx=0,cy=0): return Lay().pts(disc(r,cx,cy))
F=[]
F.append(comp([(shield(5),dimpal(FI)),*sw(5)]))
F.append(comp([(shield(6),dimpal(FI)),*sw(5)]))
F.append(comp([(shield(5),dimpal(FI)),(Lay().pts(disc(1)),FI),*sw(6)]))
F.append(comp([(Lay().pts(ring(6)),FI),(shield(4),dimpal(FI)),*sw(5)]))
F.append(comp([(shield(5),dimpal(FI)),*sw(5,flip=True)]))
F.append(comp([(shield(5,-1,1),dimpal(FI)),*sw(6)]))
F.append(comp([(shield(5),FI),*sw(5)]))
F.append(comp([(shield(5),dimpal(FI)),*sw(5,2)]))
F.append(comp([(shield(5),dimpal(FI)),(Lay().pts([(x,0) for x in range(-5,6)]+[(0,y) for y in range(-5,6)],'d'),FI),*sw(5)]))
F.append(comp([(shield(5),dimpal(FI)),*sw(5),(spark(5,-6),FI)]))
# ---- ELITE: E3 (skull + wide horns)
H3=sym(['#.....','##....','.##...'])
FACE_G=sym(['..###','.####','#####','#ww##','#####','.####','..#.#'])
FACE_R=sym(['..###','.####','#####','#..##','#####','.####','..www'])
E=[]
E.append(comp([(Lay().add(H3,0,-4),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().add(H3,0,-4),EL),(Lay().add(FACE_G,0,1),EL)]))
E.append(comp([(Lay().add(sym(['#.....','#.....','##....','.##...']),0,-4),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().add(sym(['##....','.##...','..##..']),0,-4),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().pts(disc(6)),dimpal(EL)),(Lay().add(H3,0,-4),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().add(H3,0,-4),EL),(Lay().add(FACE_R,0,1),EL)]))
E.append(comp([(Lay().add(sym(['w.....','#.....','##....','.##...']),0,-5),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().add(H3,0,-4),EL),(Lay().add(FACE,0,1),EL),(Lay().pts([(-1,-3),(0,-4),(1,-3)],'w'),EL)]))
E.append(comp([(Lay().add(sym(['#......','##.....','.##....','..#....']),0,-3),EL),(Lay().add(FACE,0,1),EL)]))
E.append(comp([(Lay().add(H3,0,-4),EL),(Lay().add(FACE_G,0,1),EL),(dot(-6,-7),EL),(dot(6,-7),EL)]))
# ---- UNKNOWN from U2
U=[]
orb=lambda r=6:(Lay().pts(disc(r)),dimpal(EV))
U.append(comp([orb(),(Lay().add(QM,0,0),EV)]))
U.append(comp([orb(),(Lay().pts([(-4,-3),(-3,-4),(-4,-2),(-2,-4)],'l'),EV),(Lay().add(QM,0,0),EV)]))
U.append(comp([orb(),(Lay().add(QM_BIG,0,0),EV)]))
U.append(comp([(Lay().pts(ring(7)),dimpal(EV)),orb(5),(Lay().add(QM,0,0),EV)]))
U.append(comp([orb(),(Lay().add(QM,0,0),EV),(spark(5,-5),EV)]))
U.append(comp([orb(),(Lay().add(QM,0,-1),EV),(Lay().pts([(-1,7),(0,7),(1,7),(0,8)]),EV)]))
U.append(comp([(Lay().pts(disc(6)),EV),(Lay().add(QM,0,0),[EV[0],EV[0],EV[1],EV[1]])]))
U.append(comp([orb(),(Lay().add(QM,0,0),EV),(dot(-6,-5),EV),(dot(6,4),EV),(dot(5,-6),EV)]))
U.append(comp([orb(7),(Lay().add(QM,0,0),EV)]))
U.append(comp([orb(),(Lay().pts([p for p in disc(6) if p[1]>=3]),dimpal(dimpal(EV))),(Lay().add(QM,0,-1),EV)]))
# ---- REST: diagonal split, healing orb + anvil
ANV=['#######','.######','...##..','..####.']
ANV_S=['#####','.####','..##.','.###.']
def halves(c=0, r=6, back=True):
    tl=Lay().pts([p for p in disc(r) if p[0]+p[1]<c]); br=Lay().pts([p for p in disc(r) if p[0]+p[1]>c])
    return [(tl,dimpal(RE)),(br,dimpal(STEEL))]
P3=plus_rows(2,0)
def pl(cx,cy,a=2,t=0): return (Lay().add([r.replace('#','w') for r in plus_rows(a,t)],cx,cy),RE)
def anv(cx,cy,rows=ANV): return (Lay().add(rows,cx,cy),STEEL)
R=[]
R.append(comp(halves()+[pl(-3,-3),anv(3,3,ANV_S)]))
R.append(comp(halves()+[pl(-3,-3,2,0),anv(2,3,ANV)]))
R.append(comp(halves()+[pl(-2,-2,3,0),anv(3,3)]))
R.append(comp(halves()+[pl(-3,-3),anv(3,4)]))
R.append(comp(halves(r=7)+[pl(-3,-3,3,0),anv(3,3)]))
R.append(comp(halves()+[pl(-3,-3),anv(3,3,ANV_S),(spark(5,-1),STEEL)]))
R.append(comp([(Lay().pts([p for p in disc(6) if p[0]+p[1]<0]),dimpal(RE))]+[pl(-2,-2,3,0),anv(3,4)]))
R.append(comp(halves()+[pl(-3,-3),anv(3,3,ANV_S),(Lay().add(['##.','###','##.'],5,-2),STEEL)]))
R.append(comp(halves(c=1)+[(Lay().add(soft_plus(3,1),-2,-2),RE),anv(3,4,ANV_S)]))
R.append(comp([(Lay().pts([p for p in disc(6) if p[0]+p[1]<0]),dimpal(RE)),(Lay().pts([p for p in disc(6) if p[0]+p[1]>0]),dimpal(STEEL)),(Lay().pts([(i,-i) for i in range(-5,6)],'o'),RE),pl(-3,-3),anv(3,3,ANV_S)]))
# ---- TREASURE: narrow open chest, coin stacks inside
def chest(w=9,cy=3,band=True):
    h=w//2
    rows=sym(['#'*(h+1)]*4)
    L=Lay().add(rows,0,cy)
    top=cy-2
    if band:
        L.pts([(x,top+1) for x in range(-h,h+1)],'d')
    L.pts([(0,top+1),(0,top+2)],'w')
    return L
def lid(w=9,cy=-4):
    h=w//2
    return Lay().add(sym(['.'+'#'*h,'#'*(h+1),'#'*(h+1)]),0,cy)
def coins3(x0,y0,n):   # 3-wide coin stack: shiny top face, gold edges with dark seams
    L=Lay(); L.add(['.ooo.','olwlo'],x0,y0+1)
    y=y0+3
    for i in range(n):
        L.add(['oaado'],x0,y); L.add(['odddo' if i<n-1 else '.ooo.'],x0,y+1); y+=2
    return L
T=[]
def G(rows,cx=0,cy=-1):
    L=Lay(); L.add([r.replace('x','o') for r in rows],cx,cy); L.raw=True; return L
BODY=["xxxxxxx","xllwlax","xddwddx","xaaaaax","xxxxxxx"]
BODY_S=["xxxxxxx","xdllldx","xdaaadx","xdaaadx","xxxxxxx"]
PILE=["..xxx..",".xlwax.","xxaadxx","xlwdlwx","xaadaax"]
TALLP=["..xxx..",".xlwax.",".xaadx.",".xlwax.","xxaadxx","xlwdlwx","xaadaax"]
GEMP=["...x...","..xwx..",".xlwax.","xxxaxxx","xlwdlwx","xaadaax"]
FLAT=[".xxxxx.","xlwdlwx","xaadaax"]
WIDE=["...xxx...","..xlwax..",".xxaadxx.","xlwdlwdlx","xaadaadax","xxxxxxxxx","xlllwllax","xdddwdddx","xaaaaaaax","xxxxxxxxx"]
T.append(comp([(G(PILE+BODY),TR)]))
T.append(comp([(Lay().add(sym(['.####','#####']),0,-5),dimpal(TR)),(G(PILE+BODY),TR)]))
T.append(comp([(G(TALLP+BODY,0,-2),TR)]))
T.append(comp([(G(PILE+BODY),TR),(spark(5,-6),TR)]))
T.append(comp([(G(GEMP+BODY),TR)]))
T.append(comp([(G(PILE+BODY_S),TR)]))
T.append(comp([(G(FLAT+BODY,0,0),TR)]))
T.append(comp([(Lay().pts(disc(6)),dimpal(TR)),(G(PILE+BODY),TR)]))
T.append(comp([(G(PILE+BODY),TR),(dot(-5,-5),TR),(dot(5,-6),TR),(dot(-6,-1),TR)]))
T.append(comp([(G(WIDE),TR)]))
OUT={'fight':F,'elite':E,'event':U,'rest':R,'treasure':T}
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=6
    rows=[('fight','Fight: sword at 45°'),('elite','Elite: E3'),('event','Unknown: from U2'),('rest','Rest: orb + anvil split'),('treasure','Treasure: narrow chest, coins inside')]
    sheet=Image.new('RGB',(10*C,5*C),BG)
    for r,(t,_) in enumerate(rows):
        for k,ic in enumerate(OUT[t]):
            cx,cy=k*C+12,r*C+13
            plate(sheet,cx,cy,PLATE[t])
            for (x,y),c in ic.items(): sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    for r,(t,name) in enumerate(rows):
        for k in range(10): d.text((k*C*S+4,r*C*S+2),f"{'FEURT'[r]}{k+1}",fill=(255,255,255),font_size=18)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r3b_sheet.png')
