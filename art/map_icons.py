"""7x7 room icons on 13px plates (round 1 size), three iterations each. x=ink w=shine a=type light d=type dark"""
from PIL import Image, ImageDraw, ImageFont
import math, json
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
INK=hx('1b1733'); WHITE=hx('ffffff')
TYPE={'fight':'d9577a','elite':'b07ae8','event':'5f9ee8','shop':'f2c35b','rest':'4fd6a8','treasure':'f2c35b'}
LIGHT={'fight':'ffb3c1','elite':'e8ccff','event':'bfe0ff','shop':'fff0b8','rest':'b8ffe0','treasure':'fff0b8'}
DARK={'fight':'6b2042','elite':'5a3a7a','event':'24447a','shop':'7a4f1f','rest':'1f6b5c','treasure':'7a4f1f'}
ICONS={
 'fight':[
  ["......x",".....x.","....x..","x..x...",".xx....",".xx....","x..x..."],                       # 1: round-1 sword
  [".....xw","....xwx","...xwx.","x.xwx..",".xxx...",".xx....","x..x..."],                       # 2: two-tone blade
  [".....ww","....wwx","...wwx.","d.wwx..",".dxx...",".xdd...","x..d..."],                       # 3: bright blade, dark hilt and guard
 ],
 'elite':[
  ["x.....x","xx...xx",".xxxxx.",".x.x.x.",".xxxxx.","..x.x..","..xxx.."],                       # 1: round-0 horned face
  ["x.....x","xx...xx","xxxxxxx","x.xxx.x","xxxxxxx",".x.x.x.",".xxxxx."],                       # 2: skull, eye holes, teeth
  ["w.....w","xw...wx","xxxxxxx","xaxxxax","xxxxxxx",".x.x.x.",".xxxxx."],                       # 3: shining horn tips, glowing eyes
 ],
 'event':[
  [".xxxx..","x....x.",".....x.","...xx..","...x...",".......","...x..."],                       # 1: thin ?
  ["..xxx..",".xx.xx.","....xx.","...xx..","...x...",".......","...x..."],                       # 2: rounder, 2px hook
  ["..xxx..",".xw.xx.","....xx.","...xx..","...x...",".......","..axa.."],                       # 3: shine + a sparkle dot
 ],
 'shop':[
  ["..xxx..",".x...x.","x..x..x","x.x.x.x","x..x..x",".x...x.","..xxx.."],                       # 1: round-1 coin
  ["x..x..x",".xxxxx.","..xxx..",".xxxxx.","xxx.xxx","xx...xx",".xxxxx."],                       # 2: coin bag with tie
  ["d.....d",".dxxxd.","..xxx..",".xxwxx.","xxw.wxx","xxxwxxx",".xxxxx."],                       # 3: bag, gold tie, shining coin mark
 ],
 'rest':[
  ["...x...","..xxx..","x.xxx.x","xx.x.xx",".xxxxx.","..xxx..","......."],                       # 1: round-0 lotus
  ["...x...","..xxx..","x.xxx.x","xx.x.xx","xxx.xxx",".xxxxx.","......."],                       # 2: fuller petals
  ["...w...","..xxx..","w.xxx.w","xx.x.xx","xxx.xxx",".xxxxx.","..ddd.."],                       # 3: lit petal tips, water below
 ],
 'treasure':[
  [".xxxxx.","x.....x","xxxxxxx","x..x..x","x.xxx.x","x.....x","xxxxxxx"],                       # 1: round-0 outline chest
  [".xxxxx.","xxxxxxx","xxxxxxx",".......","xxx.xxx","xx...xx","xxxxxxx"],                       # 2: solid lid, seam, lock
  [".xxxxx.","xwwwwwx","xxxxxxx","...a...","xxxaxxx","xxx.xxx","xxxxxxx"],                       # 3: lid shine, glowing lock
 ],
}
def plate(img,cx,cy,t,r=6):
  px=img.load(); base=hx(TYPE[t]); light=hx(LIGHT[t])
  for y in range(-r-1,r+2):
    for x in range(-r-1,r+2):
      d=math.hypot(x,y)
      if d>r+0.5: continue
      col=base
      if d>r-0.5: col=INK
      elif d>r-1.5: col=light
      elif x+y<-r*0.6: col=tuple(min(255,int(v*1.15)) for v in base[:3])+(255,)
      elif x+y>r*0.7: col=tuple(int(v*0.8) for v in base[:3])+(255,)
      px[cx+x,cy+y]=col
def icon(img,cx,cy,t,rows):
  px=img.load(); cols={'x':INK,'w':WHITE,'a':hx(LIGHT[t]),'d':hx(DARK[t])}
  for y,row in enumerate(rows):
    for x,ch in enumerate(row):
      if ch in cols: px[cx+x-3,cy+y-3]=cols[ch]
types=list(ICONS)
# sheet: rows = types, cols = iterations; each cell 20x20 at x8, plus a 1x and x6 in-game size column
cell=20
img=Image.new('RGBA',(cell*3,cell*len(types)),(122,24,48,255))
for r,t in enumerate(types):
  for i in range(3):
    cx,cy=i*cell+10,r*cell+10; plate(img,cx,cy,t); icon(img,cx,cy,t,ICONS[t][i])
big=img.resize((img.width*8,img.height*8),Image.NEAREST)
f=ImageFont.truetype('/home/user/proj/assets/fonts/Silkscreen.woff2',24)
out=Image.new('RGB',(big.width+260,big.height+60),(20,16,40)); out.paste(big,(250,60))
d=ImageDraw.Draw(out); d.fontmode='1'
for i in range(3): d.text((250+i*160+40,18),f'V{i+1}',font=f,fill=(240,236,250))
names={'fight':'FIGHT','elite':'ELITE','event':'UNKNOWN','shop':'MERCHANT','rest':'REST','treasure':'TREASURE'}
for r,t in enumerate(types): d.text((16,60+r*160+66),names[t],font=f,fill=(240,236,250))
out.save('/home/user/icons7/iterations.png')
# real in-game size (x6) row of the V3 set
row=Image.new('RGBA',(6*16,16),(122,24,48,255))
for i,t in enumerate(types): plate(row,8+i*16,8,t); icon(row,8+i*16,8,t,ICONS[t][2])
row.resize((row.width*6,row.height*6),Image.NEAREST).save('/home/user/icons7/v3_ingame.png')
json.dump({t:ICONS[t][2] for t in types},open('/home/user/icons7/v3.json','w'))
