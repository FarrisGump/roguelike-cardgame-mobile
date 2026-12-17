# 10 independent merchant coin-stack icons that break out of the 13px plate.
from PIL import Image
INK=(0x1b,0x17,0x33); W=(255,255,255); L=(0xff,0xf0,0xb8); G=(0xf2,0xc3,0x5b); D=(0x7a,0x4f,0x1f)
PLATE=(0xb8,0x6e,0x2a); BG=(0x8e,0x1f,0x3a); BG2=(0x7a,0x18,0x32)
COL={'x':INK,'w':W,'l':L,'g':G,'d':D}

def lighten(c,a): return tuple(int(v+(255-v)*a) for v in c)
def darken(c,a): return tuple(int(v*(1-a)) for v in c)

class Icon:
    def __init__(s): s.px={}
    def put(s,x,y,ch):
        if ch!='.': s.px[(x,y)]=ch
    def grid(s,x0,y0,rows):
        for y,r in enumerate(rows):
            for x,ch in enumerate(r): s.put(x0+x,y0+y,ch)
    def stack(s,x0,y0,n,w=5):
        inner=w-2
        s.grid(x0,y0,['.'+'x'*inner+'.', 'x'+'l'+'w'+'l'*(inner-3)+'g'+'x' if inner>=3 else 'xlx'])
        y=y0+2
        s.grid(x0,y,['x'*w]); y+=1
        for i in range(n):
            s.grid(x0,y,['x'+'l'+'g'*(inner-2)+'d'+'x']); y+=1
            s.grid(x0,y,['x'*w if i<n-1 else '.'+'x'*inner+'.']); y+=1
        return y
    def face(s,x0,y0):   # 5x5 front coin
        s.grid(x0,y0,['.xxx.','xlwgx','xlgdx','xgddx','.xxx.'])
    def small(s,x0,y0):  # 3x3 tumbling coin
        s.grid(x0,y0,['.x.','xlx','.x.'])
    def tilt(s,x0,y0):
        s.grid(x0,y0,['..xx','.xlx','xgx.','xx..'])
    def spark(s,x,y):
        s.grid(x-1,y-1,['.w.','www','.w.'])
    def dot(s,x,y): s.put(x,y,'w')

D_={}
DIM={'l':'g','w':'l','g':'d','d':'d','x':'x'}
def back(i,x0,y0,n,w=5,dim=True):
    t=Icon(); t.stack(x0,y0,n,w)
    for k,ch in t.px.items(): i.px[k]=DIM[ch] if dim else ch
def front(i,x0,y0,n,w=5):
    t=Icon(); t.stack(x0,y0,n,w)
    i.px.update(t.px)
i=Icon(); front(i,-7,0,1); front(i,-3,-3,2); front(i,1,-8,4); D_['7 original']=i
# 1: shaded back stack peeking between the middle and tall stack
i=Icon(); back(i,-1,-9,4); front(i,-7,0,1); front(i,-4,-3,2); front(i,1,-6,3); D_['1 back middle']=i
# 2: tall shaded back stack rising behind everything on the left
i=Icon(); back(i,-6,-10,5); front(i,-7,0,1); front(i,-3,-3,2); front(i,1,-8,4); D_['2 back left tall']=i
# 3: back stack offset up-right, tallest of all
i=Icon(); back(i,3,-11,5); front(i,-7,0,1); front(i,-3,-3,2); front(i,0,-7,4); D_['3 back right']=i
# 4: back stack same colour (no shading), offset up by 2
i=Icon(); back(i,-1,-10,4,dim=False); front(i,-7,0,1); front(i,-4,-4,2); front(i,1,-7,3); D_['4 back unshaded']=i
# 5: back row of two shaded stacks behind three front steps
i=Icon(); back(i,-5,-6,3); back(i,-1,-11,5); front(i,-7,0,1); front(i,-3,-3,2); front(i,1,-8,4); D_['5 two behind']=i
# 6: wide 7px shaded back stack
i=Icon(); back(i,-3,-10,4,w=7); front(i,-7,0,1); front(i,-3,-3,2); front(i,1,-8,4); D_['6 wide back']=i
# 7: back stack centred, front steps lower so it shows more
i=Icon(); back(i,-2,-10,5); front(i,-8,1,1); front(i,-4,-2,2); front(i,1,-5,3); D_['7 low front']=i
# 8: back stack + sparkle on its top
i=Icon(); back(i,-1,-9,4); front(i,-7,0,1); front(i,-4,-3,2); front(i,1,-6,3); i.spark(2,-11); D_['8 back sparkle']=i
# 9: four steps with a back stack behind the second step
i=Icon(); back(i,-4,-8,3); front(i,-8,2,1); front(i,-5,-1,2); front(i,-2,-4,3); front(i,1,-9,5); D_['9 four plus back']=i
# 10: back stack breaking the top-left rim, steps breaking top-right
i=Icon(); back(i,-7,-9,3); front(i,-7,0,1); front(i,-3,-3,2); front(i,1,-9,4); D_['10 twin peaks']=i

def plate(img,cx,cy,r=6,fill=PLATE):
    rim=lighten(fill,0.45)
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

def draw(img,cx,cy,ic):
    # 1px ink border around parts that leave the plate so they read on the map
    for (x,y),ch in ic.px.items():
        img.putpixel((cx+x,cy+y),COL[ch])

CELL=32; S=8
names=list(D_)
sheet=Image.new('RGB',(6*CELL,2*CELL),BG)
for k,n in enumerate(names):
    cx=(k%6)*CELL+16; cy=(k//6)*CELL+18
    for y in range(CELL):
        for x in range(CELL):
            if (x+y)%2==0 and y%3==0: sheet.putpixel(((k%6)*CELL+x,(k//6)*CELL+y),BG2)
    plate(sheet,cx,cy); draw(sheet,cx,cy,D_[n])
sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST).save('coins_x8.png')
# in-context: each option at game scale x3 beside a fight plate
ctx=Image.new('RGB',(11*22+6,30),BG)
for k,n in enumerate(names):
    plate(ctx,11+k*22,16); draw(ctx,11+k*22,16,D_[n])
ctx.resize((ctx.width*4,ctx.height*4),Image.NEAREST).save('coins_ctx.png')
print(names)
