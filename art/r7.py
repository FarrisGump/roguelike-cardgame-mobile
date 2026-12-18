# Elite icons drawn by hand at map size: explicit colours and ink, no auto outline.
from r5 import plate, PLATE, INK
from PIL import Image, ImageDraw
C={'x':INK,'W':(255,255,255),'B':(0xf2,0xea,0xd8),'k':(0xb0,0x9c,0x86),
   'S':(0xd8,0xd6,0xea),'s':(0x8a,0x88,0xb4),'G':(0xf2,0xc3,0x5b),'g':(0xa8,0x6e,0x2a),
   'V':(0xc8,0x9a,0xf0),'v':(0x8a,0x5a,0xc0),'D':(0x3c,0x1e,0x5c),'P':(0xff,0x6a,0xc8),'h':(0x8a,0x52,0x2c)}
I={}
I['demon mask']=["x...........x","xBx.......xBx",".xBx.....xBx.",".xBBxxxxxBBx.","..xBBBBBBBx..",".xBBBBBBBBBx.",".xBxxxBxxxkx.",".xBxPxBxPxkx.",".xBBBBBBBBkx.","..xBBkBkBkx..","..xWxWxWxWx..","...xxxxxxx..."]
I['spiked mace']=["......x......",".....xWx.....",".....xSx.....","...xxxSxxx...","..xWSSSSSsx..","..xSWSSSSsx..","xWSSSSSSSSssx","..xSSSSSSsx..","..xsSSSSssx..","...xxxsxxx...",".....xsx.....",".....xsx.....","......x......"]
I['gold crown']=["x.....x.....x","xGx..xGx..xGx","xGGxxGGGxxGgx","xGGGGGGGGGGgx","xGGGGxVxGGGgx","xGGGxVPVxGGgx","xGGGGxVxGGggx","xgggggggggggx",".xxxxxxxxxxx."]
I['chevrons']=["xx.......xx","xBx.....xkx","xBBx...xBkx",".xBBx.xBkx.","..xBBxBkx..","x..xBBkx..x","xBx.xxx.xkx","xBBx...xBkx",".xBBx.xBkx.","..xBBxBkx..","...xBkkx...","....xxx...."]
I['fanged maw']=[".xxxxxxxxxxx.","xBBBBBBBBBBkx","xBWxWWxWWxWkx","xxWxDDDDDxWxx","xDWDDDDDDDWDx","xDDDDPPPDDDDx","xDWDDDDDDDWDx","xxWxDDDDDxWxx","xBWxWWxWWxWkx","xBBBBBBBBBBkx",".xxxxxxxxxxx."]
I['flaming eye']=["..x...x...x..",".xPx.xPx.xPx.",".xPPxPPPxPPx.","..xPPPPPPPx..","...xxxxxxx...",".xxBBBBBBBxx.","xBBxVVxVVxBkx","xBBxVVxVVxBkx",".xxBBBBBBkxx.","...xxxxxxx..."]
I['bat']=["x....x.x....x","xx...xxx...xx","xDx.xDDDx.xDx","xDDxDPDPDxDDx","xDDDDDDDDDDvx",".xDDxDDDxDvx.",".xDx.xDx.xvx.","..x...x...x.."]
I['trident']=["x....x....x","xSx.xSx.xSx","xSx.xSx.xSx","xSSxxSxxSsx",".xSSSSSSsx.","..xxxSxxx..","....xhx....","....xhx....","....xhx....","....xhx....","....xxx...."]
I['horned helm']=["x...........x","xBx.......xBx",".xBx.xxx.xkx.","..xBxSSSxkx..","..xxSSSSSxx..",".xSSSSSSSSsx.",".xSxxxxxxxsx.",".xSSSSxSSSsx.",".xSSSSxSSSsx.","..xsSSxSSsx..","...xxxxxxx..."]
I['violet flame']=[".....x.......","....xPx..x...","....xPPxxPx..","..x.xPPPxPx..",".xPxxPWPPPx..",".xPPxPWWPPPx.","xPPPPWWWWPPx.","xPPPWWWWWWPPx","xDPPWWWWWPPDx",".xDPPWWWPPDx.","..xxDDDDDxx..","....xxxxx...."]
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); CELL=26; S=7
    names=list(I)
    sheet=Image.new('RGB',(10*CELL,CELL),BG)
    for k,n in enumerate(names):
        cx,cy=k*CELL+13,13
        plate(sheet,cx,cy,PLATE['elite'])
        rows=I[n]; h=len(rows); w=len(rows[0])
        for y,r in enumerate(rows):
            assert len(r)==w,(n,y,len(r),w)
            for x,ch in enumerate(r):
                if ch!='.': sheet.putpixel((cx-w//2+x,cy-h//2+y),C[ch])
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    for k in range(10): d.text((k*CELL*S+4,2),f"E{k+1} {names[k]}",fill=(255,255,255),font_size=16)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r7_sheet.png')
