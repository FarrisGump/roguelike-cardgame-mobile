from r3b import *   # comp, Lay, sym, disc, ring, spark, dot, FACE, QM, QM_BIG, plus_rows, soft_plus, ACC, INK, PLATE, plate, STEEL, dimpal, sw, shield, halves, ANV, ANV_S, pl, anv
from PIL import Image, ImageDraw
EL=ACC['elite']; EV=ACC['event']; RE=ACC['rest']; FI=ACC['fight']
WOOD=[(0xff,0xd9,0xa8),(0xc8,0x86,0x4f),(0x8a,0x52,0x2c),(0x4e,0x2c,0x1c)]
GOLDP=ACC['treasure']
IRON=[(255,255,255),(0xc8,0xc4,0xe0),(0x6d,0x6a,0xa4),(0x3c,0x3a,0x6c)]
def ex(rows,cx=0,cy=0):   # explicit-colour grid with its own ink ('x')
    L=Lay(); L.add([r.replace('x','o') for r in rows],cx,cy); L.raw=True; return L
OUT={}
# ---- FIGHT locked: F3
OUT['fight']=[comp([(shield(5),dimpal(FI)),(Lay().pts(disc(1)),FI),*sw(6)])]
# ---- ELITE: fresh designs (violet), centred and symmetric
ONI=sym(['..###','.####','#o###','##oo#','#####','.####','.#w#w'])
E=[]
E.append(comp([(Lay().add(sym(['#....','##...','.##..']),0,-5),EL),(Lay().add(ONI,0,1),EL)]))                         # 1 oni mask
E.append(comp([(Lay().add(sym(['#.#.#','#####']),0,-5),EL),(Lay().pts(disc(4,0,1)),EL),(Lay().pts(disc(2,0,1)),[(13,12,30)]*4),(dot(-1,0),EL)]))  # 2 crowned eye
E.append(comp([(Lay().add(sym(['#....','#....','##...']),0,-6),EL),(Lay().add(sym(['..###','.####','#####','#oooo','#####','.####']),0,1),EL)]))  # 3 horned helm
E.append(comp([(Lay().add(sym(['..###','.####','#####','#wowo','#oooo','#owow','.####']),0,0),EL)]))               # 4 fanged maw
E.append(comp([(Lay().add(sym(['#..#.','#.##.','####.']),0,-6),dimpal(EL)),(Lay().add(ONI,0,1),EL)]))             # 5 flame crown
E.append(comp([(Lay().add(sym(['..###','.####','###o#','#####','#.#.#','#####','.#w#w']),0,1),EL),(Lay().add(sym(['##....','.##...']),0,-5),EL)]))  # 6 three-eyed mask
E.append(comp([(Lay().add(sym(['.##...','#..#..','#.....','.#....']),0,-3),EL),(Lay().add(ONI,0,1),EL)]))  # 7 ram horns
E.append(comp([(Lay().add(sym(['#......','##.....','###....','####...','.##....']),0,-2),dimpal(EL)),(Lay().add(ONI,0,1),EL)]))  # 8 bat wings
E.append(comp([(Lay().add(sym(['#....','##...']),0,-6),EL),(Lay().add(sym(['#####','#####','#.###','#####','.####','..###','...##','....#']),0,1),EL)]))  # 9 horned crest
E.append(comp([(Lay().pts(ring(7)),dimpal(EL)),(Lay().add(sym(['#....','##...','.##..']),0,-5),EL),(Lay().add(ONI,0,1),EL)]))   # 10 oni in halo
OUT['elite']=E
# ---- UNKNOWN: iterate on U3 (big ? on an orb)
orb=lambda r=6,cy=0:(Lay().pts(disc(r,0,cy)),dimpal(EV))
QB=QM_BIG
QB2=['.####.','##..##','....##','...##.','..##..','..##..','......','..##..','..##..']
QB3=['..###.','.##.##','....##','...##.','..##..','......','..##..']
U=[]
U.append(comp([orb(),(Lay().add(QB,0,0),EV)]))
U.append(comp([orb(),(Lay().add(QB2,0,0),EV)]))
U.append(comp([orb(),(Lay().add(QB,0,-1),EV)]))
U.append(comp([orb(),(Lay().pts([(-4,-3),(-3,-4),(-4,-2),(-2,-4)],'l'),EV),(Lay().add(QB2,0,0),EV)]))
U.append(comp([orb(5),(Lay().add(QB2,0,0),EV)]))
U.append(comp([(Lay().pts(ring(7)),dimpal(EV)),orb(5),(Lay().add(QB2,0,0),EV)]))
U.append(comp([orb(),(Lay().add(QB2,0,0),EV),(spark(5,-6),EV)]))
U.append(comp([orb(),(Lay().add(QB2,0,0),[EV[0],EV[0],EV[0],EV[1]])]))
U.append(comp([orb(),(Lay().add(QB2,0,0),EV),(dot(-6,-4),EV),(dot(6,4),EV)]))
U.append(comp([orb(),(Lay().pts([p for p in disc(6) if p[1]>=3]),dimpal(dimpal(EV))),(Lay().add(QB2,0,0),EV)]))
OUT['event']=U
# ---- REST: iterate on R2, bigger split icons that break the rim
ANV9=['#########','.########','....##...','...####..']
ANV8=['########','.#######','...##...','..####..']
def plus_w(cx,cy,a=3,t=1):
    rows=[r.replace('#','w') for r in plus_rows(a,t)]
    return (Lay().add(rows,cx,cy),RE)
R=[]
R.append(comp(halves()+[pl(-3,-3,3,0),anv(3,4,ANV8)]))
R.append(comp(halves()+[(Lay().add(plus_rows(3,1),-3,-3),[RE[0],RE[0],RE[1],RE[2]]),anv(3,4,ANV8)]))
R.append(comp(halves()+[pl(-4,-4,3,0),anv(4,4,ANV9)]))
R.append(comp(halves()+[(Lay().add(plus_rows(3,1),-3,-3),RE),anv(3,4,ANV8)]))
R.append(comp(halves(r=6)+[plus_w(-4,-4,3,1),anv(4,5,ANV9)]))
R.append(comp(halves()+[pl(-3,-3,3,0),anv(3,4,ANV8),(spark(6,0),STEEL)]))
R.append(comp(halves()+[(Lay().add(soft_plus(3,1),-3,-3),RE),anv(3,4,ANV8)]))
R.append(comp(halves()+[pl(-3,-4,4,0),anv(3,4,ANV8)]))
R.append(comp([(Lay().pts([p for p in disc(6) if p[0]+p[1]<0]),dimpal(RE)),(Lay().pts([p for p in disc(6) if p[0]+p[1]>0]),dimpal(STEEL)),(Lay().pts([(i,-i) for i in range(-6,7)],'o'),RE),plus_w(-3,-3,3,1),anv(3,4,ANV8)]))
R.append(comp(halves()+[plus_w(-4,-3,3,1),anv(4,4,ANV9),(Lay().add(['##.','###','##.'],6,-1),STEEL)]))
OUT['rest']=R
# ---- TREASURE: wooden chest, gold plate, no coins
# chars: x ink, w/l/a/d wood ramp; trims drawn as separate IRON or GOLD layers
def chest_rows(w=9, lid_h=2, body_h=3, dome=False):
    h=w//2
    lid=(['.'+'#'*h] if dome else [])+['#'*(h+1)]*lid_h
    return sym(lid+['.'*(h+1)]+['#'*(h+1)]*body_h)
def wood(w=9,cy=0,**k):
    return (Lay().add(chest_rows(w,**k),0,cy),WOOD)
def lock(cy, pal=GOLDP):
    L=ex(['lwa','axd','ldd'],0,cy)
    return (L,pal)
def straps(w,cy,top,h,pal=IRON):
    hw=w//2
    L=Lay().pts([(x,y) for y in range(top,top+h) for x in (-hw+1,hw-1)])
    return (L,pal)
T=[]
T.append(comp([wood(9,0),lock(1)]))
T.append(comp([wood(9,0,dome=True),lock(1)]))
T.append(comp([wood(7,0),lock(1)]))
T.append(comp([wood(9,0),straps(9,0,-3,7),lock(1)]))
T.append(comp([wood(9,0,dome=True),straps(9,0,-3,8,GOLDP),lock(1)]))
T.append(comp([wood(11,0),lock(1)]))
T.append(comp([wood(9,0,lid_h=3,body_h=3),lock(1)]))
T.append(comp([wood(9,0),lock(1,IRON)]))
T.append(comp([wood(9,0,dome=True),lock(1),(spark(6,-6),GOLDP)]))
T.append(comp([(Lay().add(sym(['.####','#####']),0,-5),dimpal(WOOD)),wood(9,1),lock(2)]))  # lid ajar behind
OUT['treasure']=T
PLATE_T=dict(PLATE); PLATE_T['treasure']=(0xf2,0xc3,0x5b)
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=6
    rows=[('elite','Elite: new designs'),('event','Unknown: from U3'),('rest','Rest: R2, bigger split'),('treasure','Treasure: wooden chest on gold')]
    sheet=Image.new('RGB',(10*C,len(rows)*C),BG)
    for r,(t,_) in enumerate(rows):
        for k,ic in enumerate(OUT[t]):
            cx,cy=k*C+12,r*C+13
            plate(sheet,cx,cy,PLATE_T[t])
            for (x,y),c in ic.items(): sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    for r,(t,name) in enumerate(rows):
        for k in range(10): d.text((k*C*S+4,r*C*S+2),f"{'EURT'[r]}{k+1}",fill=(255,255,255),font_size=18)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r4_sheet.png')
