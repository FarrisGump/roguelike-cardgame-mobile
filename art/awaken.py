"""Meditation -> power stance frames for the alien (64x64 each), same capsule shading as seated.py."""
import numpy as np, math
from PIL import Image
P={'W':'ffffff','L':'f6f2f1','B':'e6e1ec','M':'c8c4e0','S':'9d9ac8','D':'6d6aa4','E':'3c3a6c','K':'0d0c1e','O':'1b1733'}
C=64
base=[l.rstrip('\n') for l in open('/mnt/project-files/art/main-character/alien_base_64_charmap.txt')]
HEAD_END=30
L=np.array([-0.5,-0.35,0.8]); L/=np.linalg.norm(L)
cx=31.5
# (a, b, ra, rb) per part, back to front. Same order in both poses so they can be blended.
SEATED=[
 ((cx-4,49),(16,54),4.5,3.6),    # 0 L thigh
 ((cx+4,49),(47,54),4.5,3.6),    # 1 R thigh
 ((cx,46.5),(cx,50),6.5,6),      # 2 hips
 ((17,55.5),(39,58),3.2,3),      # 3 L shin
 ((46,55.5),(24,59),3.2,3),      # 4 R shin
 ((39,58),(39,58),0,0),          # 5 L foot (hidden when seated)
 ((24,59),(24,59),0,0),          # 6 R foot
 ((cx,35.5),(cx,46),5.2,6.2),    # 7 torso
 ((cx,30),(cx,35),2.2,2.6),      # 8 neck
 ((25,36.5),(20,45),2.6,2.2),    # 9 L upper arm
 ((38,36.5),(43,45),2.6,2.2),    # 10 R upper arm
 ((20,45),(17.5,51),2.2,2.1),    # 11 L forearm
 ((43,45),(45.5,51),2.2,2.1),    # 12 R forearm
 ((17.5,52),(17.5,52.5),2.8,2.6),# 13 L hand
 ((45.5,52),(45.5,52.5),2.8,2.6),# 14 R hand
]
POWER=[
 ((cx-3.5,46.5),(20,53),4.0,3.4),
 ((cx+3.5,46.5),(43,53),4.0,3.4),
 ((cx,44),(cx,46.5),5.6,5.2),
 ((20,53),(17,60),3.1,2.7),
 ((43,53),(46,60),3.1,2.7),
 ((17,61),(13,61.5),2.4,2.0),
 ((46,61),(50,61.5),2.4,2.0),
 ((cx,35),(cx,43.5),5.6,5.4),
 ((cx,30),(cx,35),2.2,2.6),
 ((25,35),(17,26.5),2.8,2.4),
 ((38,35),(46.5,26.5),2.8,2.4),
 ((17,26.5),(13.5,17),2.4,2.2),
 ((46.5,26.5),(50.5,17),2.4,2.2),
 ((13,14.5),(13,14),3.2,3.0),
 ((51,14.5),(51,14),3.2,3.0),
]
NOSEP={(7,2),(8,7)}          # always fused (torso-hips, neck-torso)
# (front part, back part, which endpoint of the front part is the joint): fused only near the joint
JOINTS=[(2,0,None),(2,1,None),(3,0,0),(4,1,0),(5,3,0),(6,4,0),(9,7,0),(10,7,0),(11,9,0),(12,10,0),(13,11,0),(14,12,0)]
def q(s): return 'W' if s>0.97 else 'L' if s>0.85 else 'B' if s>0.68 else 'M' if s>0.45 else 'S' if s>0.2 else 'D'
def near_joint(parts,front,back,x,y):
  for f,b,end in JOINTS:
    if f==front and b==back:
      if end is None: return True
      a,bb,ra,rb=parts[f]
      jx,jy=(a if end==0 else bb)
      r=(ra if end==0 else rb)+2.5
      return (x+.5-jx)**2+(y+.5-jy)**2 <= r*r
  return False
def render(parts, head_dy=0, power=0.0):
  part=np.full((C,C),-1); shade=np.zeros((C,C))
  ys,xs=np.mgrid[0:C,0:C]; p=np.stack([xs+.5,ys+.5],-1)
  for idx,(a,b,ra,rb) in enumerate(parts):
    if max(ra,rb)<0.6: continue
    a=np.array(a,float); b=np.array(b,float); ab=b-a
    den=max(ab@ab,1e-6); t=np.clip(((p-a)@ab)/den,0,1)
    qq=a+t[...,None]*ab; r=ra+(rb-ra)*t
    dv=p-qq; d=np.linalg.norm(dv,axis=-1); m=d<=r
    nxy=dv/np.maximum(r,1e-6)[...,None]; nz=np.sqrt(np.clip(1-(nxy**2).sum(-1),0,1))
    s=nxy[...,0]*L[0]+nxy[...,1]*L[1]+nz*L[2]
    part[m]=idx; shade[m]=s[m]
  can=[['.']*C for _ in range(C)]
  for y in range(C):
    for x in range(C):
      if part[y,x]>=0: can[y][x]=q(shade[y,x])
  sep=[r[:] for r in can]
  for y in range(1,C-1):
    for x in range(1,C-1):
      pp=part[y,x]
      if pp<0: continue
      for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        o=part[y+dy,x+dx]
        if o>=0 and o<pp and (pp,o) not in NOSEP and not near_joint(parts,pp,o,x+dx,y+dy): sep[y+dy][x+dx]='O'
  can=sep
  # claw fingers: dark creases on hands
  for i in (13,14):
    (hx,hy)=parts[i][0]
    if parts[i][2]>1:
      hx,hy=int(hx),int(hy)
      if power<0.5: can[hy][hx]='D'; can[hy+1][hx]='S'
      else:
        for fx in (-1,0,1): can[hy-1][hx+fx]='S'
        can[hy][hx+1]='D'
  for y in range(0,HEAD_END+1):
    yy=y+head_dy
    if not 0<=yy<C: continue
    for x,ch in enumerate(base[y]):
      if ch!='.': can[yy][x]=ch
  out=[r[:] for r in can]
  for y in range(C):
    for x in range(C):
      if can[y][x]=='.':
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
          yy,xx=y+dy,x+dx
          if 0<=yy<C and 0<=xx<C and can[yy][xx] not in '.O': out[y][x]='O';break
  return out
def lerp(a,b,t):
  return [(((1-t)*A[0][0]+t*B[0][0],(1-t)*A[0][1]+t*B[0][1]),((1-t)*A[1][0]+t*B[1][0],(1-t)*A[1][1]+t*B[1][1]),(1-t)*A[2]+t*B[2],(1-t)*A[3]+t*B[3]) for A,B in zip(a,b)]
def ease(t): return t*t*(3-2*t)
N=8
frames=[]
for i in range(N):
  t=ease(i/(N-1))
  # arms lead slightly ahead of legs so it reads as a surge of power
  ta=ease(min(1,i/(N-2))) 
  parts=lerp(SEATED,POWER,t)
  pa=lerp(SEATED,POWER,ta)
  for k in (9,10,11,12,13,14): parts[k]=pa[k]
  frames.append(render(parts, 0, t))
def toimg(can):
  im=Image.new('RGBA',(C,C),(0,0,0,0))
  for y in range(C):
    for x in range(C):
      k=can[y][x]
      if k!='.': im.putpixel((x,y),tuple(int(P[k][i:i+2],16) for i in (0,2,4))+(255,))
  return im
o='/mnt/project-files/art/main-character/'
sheet=Image.new('RGBA',(C*N,C))
for i,f in enumerate(frames): sheet.paste(toimg(f),(i*C,0))
sheet.save(o+'alien_awaken_sheet.png')
toimg(frames[-1]).save(o+'alien_power_64.png'); toimg(frames[-1]).resize((640,640),Image.NEAREST).save(o+'alien_power_64_x10.png')
open(o+'alien_power_64_charmap.txt','w').write('\n'.join(''.join(r) for r in frames[-1])+'\n')
prev=Image.new('RGBA',(C*N*5,C*5),(40,30,70,255)); 
prev.alpha_composite(sheet.resize((C*N*5,C*5),Image.NEAREST)); prev.save('/home/user/shots/awaken_preview.png')
