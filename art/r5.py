from r4 import *
OUT5={}
OUT5['fight']=[OUT['fight'][0]]
OUT5['event']=[OUT['event'][7]]   # U8
# ---- REST: R2 with a slightly smaller plus
def plus_rows_c(a,t):  # plus with clipped corners for a softer read
    return plus_rows(a,t)
R2PAL=[RE[0],RE[0],RE[1],RE[2]]
def rest(plus_rows_, px=-3, py=-3, anvil=ANV8, ax=3, ay=4):
    return comp(halves()+[(Lay().add(plus_rows_,px,py),R2PAL),anv(ax,ay,anvil)])
P5=['..#..','.###.','#####','.###.','..#..']
P5b=['.#.','###','.#.']
P6=sym(['..#','..#','###'])+sym(['..#','..#'])  # 5x5 thick-ish
R=[]
P6=['..##..','..##..','######','######','..##..','..##..']
P6s=['..##..','.####.','######','######','.####.','..##..']
R.append(rest(plus_rows(3,1)))                 # 1 R2 as picked (7x7)
R.append(comp(halves()+[(Lay().add(plus_rows(3,1),-3,-3),RE),anv(3,4,ANV8)]))   # 2 same size, stronger shading
R.append(comp(halves()+[(Lay().add(P6,-3,-3),RE),anv(3,4,ANV8)]))               # 3 6x6, 2px arms
R.append(comp(halves()+[(Lay().add(P6,-3,-3),R2PAL),anv(3,4,ANV8)]))            # 4 6x6, pale
R.append(comp(halves()+[(Lay().add(P6,-4,-4),RE),anv(3,4,ANV8)]))               # 5 6x6 pushed out
R.append(comp(halves()+[(Lay().add(P6,-3,-3),RE),anv(4,4,ANV9)]))               # 6 6x6 + big anvil
R.append(comp(halves()+[(Lay().add(plus_rows(3,0),-3,-3),R2PAL),anv(3,4,ANV8)])) # 7 7x7 thin
R.append(comp(halves()+[(Lay().add(P6s,-3,-3),RE),anv(3,4,ANV8)]))              # 8 6x6 rounded
R.append(comp(halves()+[(Lay().add(P6,-3,-3),RE),(spark(-6,-6),RE),anv(3,4,ANV8)]))  # 9 6x6 + sparkle
R.append(comp(halves()+[(Lay().add(plus_rows(2,0),-3,-3),R2PAL),anv(3,4,ANV8)])) # 10 5x5 thin
OUT5['rest']=R
# ---- TREASURE: iterate T2 (domed wooden chest on gold, gold lock)
T=[]
def tchest(w=9,cy=0,lockpal=GOLDP,extra=None,**k):
    parts=[wood(w,cy,dome=True,**k),lock(cy+1)]
    return comp((extra or [])+parts)
T.append(tchest())                                       # T2 as was
T.append(tchest(7))                                      # narrower
T.append(tchest(9,0,lid_h=1))                            # lower lid
T.append(tchest(9,0,body_h=4))                           # deeper body
T.append(tchest(9,-1))                                   # raised (breaks the top)
T.append(comp([wood(9,0,dome=True),straps(9,0,-3,7,GOLDP),lock(1)]))   # gold corners
T.append(comp([wood(9,0,dome=True),lock(1),(Lay().pts([(-4,-3),(4,-3),(-4,3),(4,3)],'w'),GOLDP)]))  # gold rivets
T.append(comp([(Lay().pts(disc(6)),[(255,255,255),(255,248,220),(255,236,170),(242,195,91)]),wood(9,0,dome=True),lock(1)]))  # glowing plate
T.append(comp([wood(9,0,dome=True),lock(1),(spark(-6,-5),GOLDP),(dot(6,-6),GOLDP)]))  # sparkle
T.append(tchest(11,0))                                   # wide
OUT5['treasure']=T
# ---- ELITE: non-face ideas
E=[]
E.append(comp([(Lay().add(sym(['#.#.#','#####','#####','#w#w#'][:3]),0,0),EL),(Lay().pts([(-2,-1),(0,-1),(2,-1)],'w'),EL)]))   # 1 spiked crown
E.append(comp([(Lay().add(sym(['#....','##...','.##..']),0,-4),EL),(Lay().add(sym(['#.#.#','#####','#####']),0,1),EL)]))   # 2 horned crown
E.append(comp([(Lay().add(sym(['.##...','#..#..','#...#.','.#..##','..##..']),0,0),EL)]))                                   # 3 curled horns
E.append(comp([(Lay().pts([(x,y) for x in range(-6,7) for y in range(-6,7) if (abs(x)+abs(y)<=3) or (x==0 and abs(y)<=6) or (y==0 and abs(x)<=6) or (abs(x)==abs(y) and abs(x)<=4)]),EL)]))  # 4 spiked burst
E.append(comp([(Lay().pts([(i-3+k*3, -5+i*2+j) for k in range(3) for i in range(5) for j in range(2)]),EL)]))             # 5 claw slashes
E.append(comp([(Lay().pts(disc(5)),EL),(Lay().add(['.o.','.o.','.o.','.o.','.o.']),EL),(dot(-2,-2),EL)]))                   # 6 slit eye
E.append(comp([(Lay().add(['#####.#####','.####.####.','..###.###..','...#...#...'],0,-1),EL)]))                         # 7 twin fangs
E.append(comp([(Lay().add(sym(['#.....','##....','###...','####..']),0,0),dimpal(EL)),(Lay().add(['.#.','###','.#.'][:0] or sym(['.#','##','.#']),0,0),EL)]))  # 8 winged gem
E.append(comp([(Lay().add(sym(['#..#.','#.##.','####.']),0,-6),dimpal(EL)),(Lay().add(sym(['#....','##...','.##..','..###']),0,0),EL)]))  # 9 flaming horns
E.append(comp([(Lay().pts(ring(6)),dimpal(EL)),(Lay().add(sym(['#.#.#','#####','#####']),0,0),EL)]))                       # 10 crown in a halo ring
OUT5['elite']=E
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=6
    rows=[('elite','Elite: new non-face ideas'),('rest','Rest: R2, smaller plus'),('treasure','Treasure: from T2')]
    sheet=Image.new('RGB',(10*C,len(rows)*C),BG)
    for r,(t,_) in enumerate(rows):
        for k,ic in enumerate(OUT5[t]):
            cx,cy=k*C+12,r*C+13
            plate(sheet,cx,cy,PLATE_T[t])
            for (x,y),c in ic.items(): sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    for r,(t,name) in enumerate(rows):
        for k in range(10): d.text((k*C*S+4,r*C*S+2),f"{'ERT'[r]}{k+1}",fill=(255,255,255),font_size=18)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r5_sheet.png')

# ---- ELITE from scratch, same rules as F3/U8: dim backing disc, bold contrasting symbol, breaks the rim, centred
BONE=[(0xff,0xfb,0xec),(0xe8,0xdc,0xc4),(0xb8,0xa4,0x8c),(0x6a,0x55,0x50)]
def eorb(r=5,cy=1): return (Lay().pts(disc(r,0,cy)),dimpal(EL))
HORN=sym(['#.......','##......','.##.....','..##....','...###..'])        # 15 wide curved pair
HORN_S=sym(['#.....','##....','.##...','..###.'])                       # 11 wide
GEMS=sym(['.#','##','.#'])
CROWN=sym(['#.#.#','#####','#####'])
E2=[]
E2.append(comp([eorb(),(Lay().add(HORN_S,0,-4),BONE),(Lay().add(GEMS,0,1),EL)]))                                   # 1 bone horns over orb + gem
E2.append(comp([eorb(),(Lay().add(HORN,0,-3),BONE),(Lay().add(GEMS,0,2),EL)]))                                     # 2 wide horns breaking the rim
E2.append(comp([eorb(5,2),(Lay().add(CROWN,0,-4),BONE),(Lay().add(GEMS,0,2),EL)]))                                 # 3 bone crown on orb
E2.append(comp([eorb(),(Lay().add(HORN_S,0,-5),BONE),(Lay().add(CROWN,0,0),BONE),(dot(0,0),EL)]))                 # 4 horned crown
E2.append(comp([eorb(5,1),(Lay().add(HORN_S,0,-4),BONE),(Lay().pts(disc(2,0,1)),EL),(Lay().add(['o','o','o'],0,1),EL)]))  # 5 horned slit eye
E2.append(comp([eorb(),(Lay().add(HORN_S,0,-4),BONE),(Lay().add(sym(['..#','.##','###','.##']),0,1),EL)]))         # 6 horns + violet flame
E2.append(comp([eorb(),(Lay().pts([(x,y) for x in range(-6,7) for y in range(-6,7) if (x==0 and abs(y)<=6) or (y==0 and abs(x)<=6) or (abs(x)==abs(y) and abs(x)<=3)]),BONE),(Lay().pts(disc(1)),EL)]))  # 7 bone star
E2.append(comp([eorb(),(Lay().add(sym(['#......','.#.....','..#....','...#...']),0,-3),BONE),(Lay().add(sym(['...#...','..#....','.#.....','#......']) ,0,4),dimpal(BONE)),(Lay().add(GEMS,0,1),EL)]))  # 8 crossed horns X
E2.append(comp([eorb(5,0),(Lay().add(HORN_S,0,-5),BONE),(Lay().add(sym(['##.','##.','.#.']),0,3),BONE)]))         # 9 horns + fangs
E2.append(comp([(Lay().pts(ring(6)),dimpal(EL)),eorb(4,1),(Lay().add(HORN_S,0,-4),BONE),(Lay().add(GEMS,0,1),EL)])) # 10 horns + orb in halo
OUT5['elite2']=E2
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=24; S=6
    rows=[('elite2','Elite: from scratch'),('rest','Rest: R2, smaller plus'),('treasure','Treasure: from T2')]
    PL=dict(PLATE_T); PL['elite2']=PLATE['elite']
    sheet=Image.new('RGB',(10*C,len(rows)*C),BG)
    for r,(t,_) in enumerate(rows):
        for k,ic in enumerate(OUT5[t]):
            cx,cy=k*C+12,r*C+13
            plate(sheet,cx,cy,PL[t])
            for (x,y),c in ic.items(): sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    for r,(t,name) in enumerate(rows):
        for k in range(10): d.text((k*C*S+4,r*C*S+2),f"{'ERT'[r]}{k+1}",fill=(255,255,255),font_size=18)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r5_sheet.png')
