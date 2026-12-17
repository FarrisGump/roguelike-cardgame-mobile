import json, math
from PIL import Image, ImageDraw, ImageFont
exec(open('icons.py').read().split("types=list(ICONS)")[0])   # reuse palettes, plate(), icon(), ICONS
NEW={
 'shop':[  # merchant retry: three new ideas
  ["..xxx..",".xaaax.",".xxxxx.","xaaaaax","xxxxxxx","xaaaaax","xxxxxxx"],     # A coin stack
  ["..xxx..",".xwaax.","xxxxxxx",".xaaax.","..xax..","...x...","......."],     # B cut gem
  ["xxxxxxx","xaxaxax","xxxxxxx",".x...x.",".x.w.x.",".xxxxx.","......."],     # C market stall
 ],
 'rest':[  # healing plus, each builds on the last
  ["..xxx..","..xwx..","xxxwxxx","xwwwwwx","xxxwxxx","..xwx..","..xxx.."],
  ["..xxx..","..xwx..","xxxwdxx","xwwwwdx","xxxwdxx","..xdx..","..xxx.."],
  ["a.xxx.a","..xwx..","xxxwdxx","xwwwwdx","xxxwdxx","..xdx..","a.xxx.a"],
 ],
 'treasure':[  # building on treasure 3
  [".xxxxx.","xwwwwwx","xxxxxxx","...a...","axxaxxa","xxx.xxx","axxxxxa"],
  ["..xxx..",".xwwwx.","xxxxxxx","...a...","axxaxxa","xxx.xxx","axxxxxa"],
  ["..xxx..",".xwwwx.","xdddddx","...w...","axxaxxa","xxx.xxx","axxxxxa"],
 ],
}
rows=['shop','rest','treasure']
cell=20
img=Image.new('RGBA',(cell*3,cell*3),(122,24,48,255))
for r,t in enumerate(rows):
  pt='rest' if t=='rest' else t
  for i in range(3):
    cx,cy=i*cell+10,r*cell+10; plate(img,cx,cy,pt); icon(img,cx,cy,pt,NEW[t][i])
big=img.resize((img.width*8,img.height*8),Image.NEAREST)
f=ImageFont.truetype('/home/user/proj/assets/fonts/Silkscreen.woff2',24)
out=Image.new('RGB',(big.width+260,big.height+60),(20,16,40)); out.paste(big,(250,60))
d=ImageDraw.Draw(out); d.fontmode='1'
for i in range(3): d.text((250+i*160+40,18),f'V{i+1}',font=f,fill=(240,236,250))
for r,t in enumerate(['MERCHANT','REST (+)','TREASURE']): d.text((16,60+r*160+66),t,font=f,fill=(240,236,250))
out.save('round2.png')
json.dump(NEW,open('round2.json','w'))
