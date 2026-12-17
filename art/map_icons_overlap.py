# Overlapping / break-out map icons. Shapes are fill-only; ink outline is auto-generated per layer.
from PIL import Image, ImageDraw
import json
INK=(0x1b,0x17,0x33)
ACC={ # w, l, a, d   (white, light, base, dark)
 'fight':[(255,255,255),(0xff,0xb3,0xc1),(0xd9,0x57,0x7a),(0x6b,0x20,0x42)],
 'elite':[(255,255,255),(0xe8,0xcc,0xff),(0xb0,0x7a,0xe8),(0x5a,0x3a,0x7a)],
 'event':[(255,255,255),(0xbf,0xe0,0xff),(0x5f,0x9e,0xe8),(0x24,0x44,0x7a)],
 'shop':[(255,255,255),(0xff,0xf0,0xb8),(0xf2,0xc3,0x5b),(0x7a,0x4f,0x1f)],
 'rest':[(255,255,255),(0xb8,0xff,0xe0),(0x4f,0xd6,0xa8),(0x1f,0x6b,0x5c)],
 'treasure':[(255,255,255),(0xff,0xf0,0xb8),(0xf2,0xc3,0x5b),(0x7a,0x4f,0x1f)],
}
PLATE_BG={t:tuple(int(ACC[t][2][i]*.4+ACC[t][3][i]*.6) for i in range(3)) for t in ACC}
PLATE_BG['shop']=PLATE_BG['treasure']=(0xb8,0x6e,0x2a)
DIM={'w':'l','l':'a','a':'d','d':'d'}
N4=[(1,0),(-1,0),(0,1),(0,-1)]

class L:  # one layer of fill pixels
    def __init__(s): s.p={}
    def grid(s,x0,y0,rows):
        for y,r in enumerate(rows):
            for x,ch in enumerate(r):
                if ch!='.': s.p[(x0+x,y0+y)]=ch
        return s
    def put(s,x,y,ch): s.p[(x,y)]=ch; return s

def compose(layers):
    """layers: list of (L, dim). back to front; each gets its own outline."""
    out={}
    for lay,dim in layers:
        fill={k:(DIM[c] if dim else c) for k,c in lay.p.items()}
        for (x,y) in fill:
            for dx,dy in N4+[(1,1),(-1,-1),(1,-1),(-1,1)]:
                q=(x+dx,y+dy)
                if q not in fill and (dx==0 or dy==0): out[q]='x'
        out.update(fill)
    return out

# ---------- primitives
def stack(x0,y0,n,w=5):
    l=L(); inner=w-2
    l.grid(x0+1,y0,['l'+'w'+'l'*(inner-3)+'a'])
    y=y0+2
    for i in range(n):
        l.grid(x0+1,y,['l'+'a'*(inner-2)+'d']); y+=2
    # keep ink separators: they come from gaps between rows
    return l
def sword(tx,ty,n,dx=1):
    l=L()
    for k in range(n):
        l.put(tx-k*dx,ty+k,'w')
        if 0<k<n-1: l.put(tx-k*dx+dx,ty+k,'l')
    bx,by=tx-n*dx,ty+n
    for t in (-2,-1,0,1,2): l.put(bx+t,by+t*dx,'a')
    l.put(bx-dx,by+1,'d'); l.put(bx-2*dx,by+2,'d'); l.put(bx-3*dx,by+3,'l')
    return l
def plus(cx,cy,arm):
    l=L()
    for y in range(-arm,arm+1):
        for x in range(-arm,arm+1):
            if (abs(x)<=1 and abs(y)<=arm) or (abs(y)<=1 and abs(x)<=arm):
                c='w' if (x<0 or y<0) and (x+y)<=0 else 'l'
                if abs(x)==1 and abs(y)==arm or abs(y)==1 and abs(x)==arm: c='a' if x+y>0 else 'l'
                l.put(cx+x,cy+y,c)
    return l
def spark(x,y): return L().grid(x-1,y-1,['.w.','www','.w.'])
HEART=['.ll.aa.','lwlaaad','laaaaad','.aaaad.','..aad..','...d...']
QMARK=['.wwwl.','ww..ll','....ll','...wl.','..wl..','..ll..','......','..wl..']
QSMALL=['wwl.','..l.','.wl.','....','.w..']
FACE=['.lllaa.','ll.a.ad','laaaaad','.awawd.','..ddd..']
CHEST=['laaaaad','ddwwddd','laawaad','laaaaad']
LID=['.lllll.','laaaaad']
GEM=['.l.','lwl','.a.']

D={}
# merchant (chosen): back stack + 3 steps
def merch():
    return compose([(stack(-1,-9,4),True),(stack(-7,0,1),False),(stack(-4,-3,2),False),(stack(1,-6,3),False)])
D['shop']=[merch()]
# FIGHT
D['fight']=[
 compose([(sword(6,-8,10),False)]),
 compose([(sword(-6,-8,10,dx=-1),True),(sword(6,-8,10),False)]),
 compose([(L().grid(-8,-9,['..llll','.l....','l.....','l.....']),False),(sword(5,-7,9),False)]),
]
# ELITE
def horns(dim=False):
    return L().grid(-7,-9,['w.........w','l.........l','al.......la','.al.....la.','..aa...aa..'])
D['elite']=[
 compose([(horns(),False),(L().grid(-3,-4,FACE),False)]),
 compose([(L().grid(-5,-9,['..l...l..','.la..la..','.aa.laa..']).grid(-1,-9,['..l..','.la..','laa..']),True),(horns(),False),(L().grid(-3,-4,FACE),False)]),
 compose([(L().grid(-3,-10,['l.a.d','lwawd']),False),(L().grid(-3,-6,['lllaaad']),False),(L().grid(-3,-4,FACE),False)]),
]
# EVENT
D['event']=[
 compose([(L().grid(-3,-8,QMARK+['..ll..']),False)]),
 compose([(L().grid(-6,-9,QSMALL),True),(L().grid(-2,-6,QMARK),False)]),
 compose([(spark(-6,-7),False),(spark(6,4),False),(L().grid(-3,-5,QMARK),False)]),
]
# REST
D['rest']=[
 compose([(plus(0,-1,5),False)]),
 compose([(plus(-4,3,3),True),(plus(2,-3,3),False)]),
 compose([(L().grid(-5,-3,HEART),True),(plus(2,-3,3),False),(spark(-6,-7),False)]),
]
# TREASURE
D['treasure']=[
 compose([(L().grid(-3,-10,GEM),False),(L().grid(-3,-6,LID),False),(L().grid(-3,-2,CHEST),False)]),
 compose([(stack(0,-10,3),True),(L().grid(-4,-5,LID),False),(L().grid(-4,-1,CHEST),False)]),
 compose([(L().grid(-6,-7,['l...l','.l.l.','..w..']),False),(L().grid(-4,-3,LID),False),(L().grid(-4,1,CHEST),False),(L().grid(-1,-11,GEM),False)]),
]

def lighten(c,a): return tuple(int(v+(255-v)*a) for v in c)
def darken(c,a): return tuple(int(v*(1-a)) for v in c)
def plate(img,cx,cy,fill,r=6):
    rim=lighten(fill,.45)
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            d=(x*x+y*y)**.5
            if d>r+.5: continue
            c=fill
            if d>r-.5: c=INK
            elif d>r-1.5: c=rim
            elif x+y<-r*.6: c=lighten(fill,.25)
            elif x+y>r*.7: c=darken(fill,.2)
            img.putpixel((cx+x,cy+y),c)
def draw(img,cx,cy,t,ic):
    pal={'x':INK,'w':ACC[t][0],'l':ACC[t][1],'a':ACC[t][2],'d':ACC[t][3]}
    for (x,y),ch in ic.items():
        if 0<=cx+x<img.width and 0<=cy+y<img.height: img.putpixel((cx+x,cy+y),pal[ch])

if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=32; S=8
    order=['fight','elite','event','rest','treasure']
    sheet=Image.new('RGB',(3*C,len(order)*C),BG)
    for r,t in enumerate(order):
        for k,ic in enumerate(D[t]):
            plate(sheet,k*C+16,r*C+18,PLATE_BG[t]); draw(sheet,k*C+16,r*C+18,t,ic)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    # 1x strip: all icons at real size including the chosen merchant
    strip=Image.new('RGB',(3*C,len(order)*C),BG)
    for r,t in enumerate(order):
        for k,ic in enumerate(D[t]):
            plate(strip,k*24+14,r*28+16,PLATE_BG[t]); draw(strip,k*24+14,r*28+16,t,ic)
    strip=strip.resize((strip.width*3,strip.height*3),Image.NEAREST)
    out=Image.new('RGB',(big.width+strip.width+20,big.height),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(strip,(big.width+20,0))
    d=ImageDraw.Draw(out)
    for r,t in enumerate(order):
        for k in range(3):
            d.text((k*C*S+8,r*C*S+6),f"{['fight','elite','unknown','rest','treasure'][r]} {k+1}",fill=(255,255,255),font_size=26)
    d.text((big.width+28,6),"real map size",fill=(255,240,184),font_size=22)
    out.save('ovl_sheet.png')
    json.dump({t:[{f"{x},{y}":c for (x,y),c in ic.items()} for ic in D[t]] for t in D},open('ovl.json','w'))
