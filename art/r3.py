import sys, io, contextlib
sys.argv=['x']
from bal import Lay, sym, disc, ring, spark, dot, sword_v, sword_d, FACE, QM, QM_BIG, plus_rows, soft_plus, ACC, INK, PLATE, plate, stack, GEM, COIN
from PIL import Image, ImageDraw
DIMM={'w':'l','l':'a','a':'d','d':'d','x':'x'}
STEEL=[(255,255,255),(0xc8,0xc4,0xe0),(0x9d,0x9a,0xc8),(0x4a,0x47,0x7a)]
def comp(parts):
    """parts: list of (Lay, palette list[w,l,a,d]) back->front -> {(x,y): rgb}"""
    out={}
    for L,pal in parts:
        f=L.render()
        for (x,y) in ([] if getattr(L,'raw',False) else f):
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                q=(x+dx,y+dy)
                if q not in f: out[q]=INK
        P={'x':INK,'w':pal[0],'l':pal[1],'a':pal[2],'d':pal[3]}
        for k,c in f.items(): out[k]=P[c]
    return out

def sword45(s=5):
    L=Lay()
    for i in range(-1,s+1):
        L.pts([(i,-i)],'w')
        if i<s: L.pts([(i+1,-i)],'l')
    L.pts([(-3,-1),(-2,0),(0,2),(1,3)],'a'); L.pts([(-1,1)],'a')   # guard across the blade
    L.pts([(-2,2),(-3,3)],'d'); L.pts([(-4,4)],'l')                # grip + pommel
    return L
FI=ACC['fight']; EL=ACC['elite']; EV=ACC['event']; RE=ACC['rest']; TR=ACC['treasure']
def dimpal(p): return [p[1],p[2],p[3],p[3]]
OUT={}
# ---- FIGHT: F3 (sword on round shield) with the sword at 45 degrees, 3 framings
OUT['fight']=[
 comp([(Lay().pts(disc(5,0,0)),dimpal(FI)),(sword45(5),FI)]),
 comp([(Lay().pts(disc(5,0,0)),dimpal(FI)),(Lay().pts(disc(1,0,0)),dimpal(FI)),(sword45(6),FI)]),
 comp([(Lay().pts(disc(5,-1,1)),dimpal(FI)),(sword45(6),FI)]),
]
# ---- ELITE: E3 as is
OUT['elite']=[comp([(Lay().add(sym(['#.....','##....','.##...']),0,-4),EL),(Lay().add(FACE,0,1),EL)])]
# ---- UNKNOWN: iterate on U2 (? on an orb)
QI=['.ooo.','oo.oo','...oo','..oo.','..o..','.....','..o..']
OUT['event']=[
 comp([(Lay().pts(disc(6)),dimpal(EV)),(Lay().add(QM,0,0),EV)]),                                     # U2 original
 comp([(Lay().pts(disc(6)),dimpal(EV)),(Lay().pts([(-4,-3),(-3,-4),(-4,-2)],'w'),EV),(Lay().add(QM,0,0),EV)]),  # a shine on the orb
 comp([(Lay().pts(disc(6)),EV),(Lay().add(QI,0,0),EV)]),                                              # b bright orb, ink ?
 comp([(Lay().pts(ring(7)),dimpal(EV)),(Lay().pts(disc(5)),dimpal(EV)),(Lay().add(QM,0,0),EV)]),         # c orb + halo ring
 comp([(Lay().pts(disc(6)),dimpal(EV)),(Lay().add(QM_BIG,0,0),EV)]),                                  # d big ? breaking the orb
 comp([(Lay().pts(disc(6)),dimpal(EV)),(Lay().add(QM,0,1),EV),(spark(4,-5),EV),(dot(-5,-4),EV)]),       # e orb + sparkles
]
# ---- REST: diagonal split, healing orb+plus one half, anvil the other
def half_tl(pts,c=0):  # keep points on the top-left side of the / diagonal
    return [p for p in pts if p[0]+p[1] < c]
def half_br(pts,c=0):
    return [p for p in pts if p[0]+p[1] > c]
ANVIL=['#######','.######','...##..','..####.']
ANVIL2=['########','.#######','....##..','...####.']
def split_rest(variant):
    orb=Lay().pts(half_tl(disc(6),0))
    plus=Lay().add(plus_rows(2,0),-3,-3)
    anvil=Lay().add(ANVIL,3,3)
    seam=Lay().pts([(i,-i) for i in range(-6,7)],'o')
    if variant==0:
        return comp([(orb,dimpal(RE)),(plus,RE),(Lay().pts(half_br(disc(6),0)),dimpal(STEEL)),(anvil,STEEL),(seam,RE)])
    if variant==1:   # no back halves, just plus and anvil split by a seam
        return comp([(Lay().add(plus_rows(3,1),-3,-3),RE),(Lay().add(ANVIL,3,3),STEEL)])
    if variant==2:   # orb half + bare anvil breaking the rim
        return comp([(orb,dimpal(RE)),(plus,RE),(Lay().add(ANVIL2,3,4),STEEL)])
    if variant==3:   # anvil top-right, plus bottom-left (mirror split)
        o=Lay().pts([p for p in disc(6) if p[0]-p[1]<0]); s=Lay().pts([p for p in disc(6) if p[0]-p[1]>0])
        return comp([(o,dimpal(RE)),(Lay().add(plus_rows(2,0),-3,3),RE),(s,dimpal(STEEL)),(Lay().add(ANVIL,3,-3),STEEL)])
    if variant==4:   # soft plus + anvil with spark
        return comp([(orb,dimpal(RE)),(Lay().add(soft_plus(3,1),-3,-3),RE),(Lay().pts(half_br(disc(6),0)),dimpal(STEEL)),(anvil,STEEL),(spark(5,-1),STEEL)])
    if variant==5:   # hammer on anvil
        return comp([(orb,dimpal(RE)),(plus,RE),(Lay().pts(half_br(disc(6),0)),dimpal(STEEL)),(anvil,STEEL),(Lay().add(['##.','###','##.'],5,-1),STEEL)])
OUT['rest']=[split_rest(v) for v in range(6)]
# ---- TREASURE: narrower open chest with coin stacks inside
def chest9(cy,w=9):
    half=w//2
    rows=sym(['#'*(half+1)]*3)
    L=Lay().add(rows,0,cy)
    y=cy-1
    L.pts([(0,y),(0,y+1)],'w'); L.pts([(-1,y),(1,y)],'#')
    return L
def lid_back(cy,w=9):
    half=w//2
    return Lay().add(sym(['.'+'#'*half,'#'*(half+1)]),0,cy)
OUT['treasure']=[
 comp([(lid_back(-5),dimpal(TR)),(stack(-2,-6,2),TR),(stack(2,-5,2),TR),(chest9(3),TR)]),
 comp([(lid_back(-6,7),dimpal(TR)),(stack(0,-7,3),TR),(chest9(3,7),TR)]),
 comp([(lid_back(-5),dimpal(TR)),(stack(-2,-5,2),TR),(stack(2,-5,2),TR),(stack(0,-7,3),TR),(chest9(3),TR)]),
 comp([(stack(-2,-6,2),TR),(stack(2,-4,1),TR),(chest9(2),TR)]),
 comp([(lid_back(-5),dimpal(TR)),(Lay().add(GEM,0,-5),TR),(stack(-3,-4,1),TR),(stack(3,-4,1),TR),(chest9(3),TR)]),
 comp([(lid_back(-6,7),dimpal(TR)),(stack(-1,-6,2),TR),(stack(2,-4,1),TR),(chest9(3,7),TR)]),
]
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=7
    rows=[('fight','Fight (F3, sword at 45°)'),('elite','Elite (E3)'),('event','Unknown (from U2)'),('rest','Rest (orb + anvil split)'),('treasure','Treasure (narrow chest, coins inside)')]
    sheet=Image.new('RGB',(6*C,5*C),BG)
    for r,(t,_) in enumerate(rows):
        for k,ic in enumerate(OUT[t]):
            cx,cy=k*C+12,r*C+13
            plate(sheet,cx,cy,PLATE[t])
            for (x,y),c in ic.items(): sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*3,sheet.height*3),Image.NEAREST)
    out=Image.new('RGB',(big.width+small.width+20,big.height),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(big.width+20,0))
    d=ImageDraw.Draw(out)
    for r,(t,name) in enumerate(rows):
        d.text((6,r*C*S+2),name,fill=(255,255,255),font_size=18)
        for k in range(len(OUT[t])):
            if len(OUT[t])>1: d.text((k*C*S+6,r*C*S+C*S-24),str(k+1),fill=(255,240,184),font_size=18)
    d.text((big.width+26,4),"map size",fill=(255,240,184),font_size=18)
    out.save('r3_sheet.png')
