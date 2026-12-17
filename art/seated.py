import numpy as np, sys
from PIL import Image
sys.path.insert(0,'/mnt/project-files/art/main-character')
P={'W':'ffffff','L':'f6f2f1','B':'e6e1ec','M':'c8c4e0','S':'9d9ac8','D':'6d6aa4','E':'3c3a6c','K':'0d0c1e','O':'1b1733'}
C=64
base=[l.rstrip('\n') for l in open('/mnt/project-files/art/main-character/alien_base_64_charmap.txt')]
HEAD_END=30  # last row of head kept (inclusive)
L=np.array([-0.5,-0.35,0.8]); L/=np.linalg.norm(L)

part=np.full((C,C),-1); shade=np.zeros((C,C))
def capsule(idx,a,b,ra,rb):
  a=np.array(a,float); b=np.array(b,float)
  ys,xs=np.mgrid[0:C,0:C]; p=np.stack([xs+.5,ys+.5],-1)
  ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1)
  q=a+t[...,None]*ab; r=ra+(rb-ra)*t
  dv=p-q; d=np.linalg.norm(dv,axis=-1)
  m=d<=r
  nxy=dv/np.maximum(r,1e-6)[...,None]
  nz=np.sqrt(np.clip(1-(nxy**2).sum(-1),0,1))
  s=nxy[...,0]*L[0]+nxy[...,1]*L[1]+nz*L[2]
  part[m]=idx; shade[m]=s[m]
cx=31.5
# back to front
capsule(0,(cx-4,49),(16,54),4.5,3.6)     # left thigh
capsule(1,(cx+4,49),(47,54),4.5,3.6)     # right thigh
capsule(2,(cx,46.5),(cx,50),6.5,6)       # hips
capsule(3,(17,55.5),(39,58),3.2,3)       # back shin (left leg)
capsule(4,(46,55.5),(24,59),3.2,3)       # front shin (right leg)
capsule(5,(cx,35.5),(cx,46),5.2,6.2)     # torso
capsule(6,(cx,30),(cx,35),2.2,2.6)       # neck
capsule(7,(25,36.5),(20,45),2.6,2.2)     # L upper arm
capsule(8,(38,36.5),(43,45),2.6,2.2)     # R upper arm
capsule(9,(20,45),(17.5,51),2.2,2.1)     # L forearm
capsule(10,(43,45),(45.5,51),2.2,2.1)    # R forearm
capsule(11,(17.5,52),(17.5,52.5),2.8,2.6)  # L hand
capsule(12,(45.5,52),(45.5,52.5),2.8,2.6)  # R hand

def q(s):
  return 'W' if s>0.97 else 'L' if s>0.85 else 'B' if s>0.68 else 'M' if s>0.45 else 'S' if s>0.2 else 'D'
can=[['.']*C for _ in range(C)]
for y in range(C):
  for x in range(C):
    if part[y,x]>=0: can[y][x]=q(shade[y,x])
# internal separation lines: pixel of a part next to an earlier (behind) part -> outline
sep=[r[:] for r in can]
for y in range(1,C-1):
  for x in range(1,C-1):
    p=part[y,x]
    if p<0: continue
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
      o=part[y+dy,x+dx]
      if o>=0 and o<p and not ((p,o) in [(9,7),(10,8),(11,9),(12,10),(6,5),(5,2),(2,0),(2,1)]):
        sep[y+dy][x+dx]='O'
can=sep
# hand mudra: dark finger crease + thumb loop
for hx in (17,45):
  can[52][hx]='D'; can[53][hx]='S'
# head from approved base
for y in range(0,HEAD_END+1):
  for x,ch in enumerate(base[y]):
    if ch!='.': can[y][x]=ch
# outline
out=[r[:] for r in can]
for y in range(C):
  for x in range(C):
    if can[y][x]=='.':
      for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        yy,xx=y+dy,x+dx
        if 0<=yy<C and 0<=xx<C and can[yy][xx] not in '.O':
          out[y][x]='O';break
can=out
# despeckle single isolated shade pixels
o='/mnt/project-files/art/main-character/alien_meditate_64'
open(o+'_charmap.txt','w').write('\n'.join(''.join(r) for r in can)+'\n')
im=Image.new('RGBA',(C,C),(0,0,0,0))
for y in range(C):
  for x in range(C):
    k=can[y][x]
    if k!='.': im.putpixel((x,y),tuple(int(P[k][i:i+2],16) for i in (0,2,4))+(255,))
im.save(o+'.png'); im.resize((640,640),Image.NEAREST).save(o+'_x10.png')
print('\n'.join(''.join(r) for r in can[26:]))
