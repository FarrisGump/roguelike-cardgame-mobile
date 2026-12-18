from r5 import *
BONE=[(0xff,0xfb,0xec),(0xe8,0xdc,0xc4),(0xb8,0xa4,0x8c),(0x6a,0x55,0x50)]
HANDLE=[(0xd8,0xa0,0x70),(0xa8,0x6c,0x40),(0x7a,0x48,0x28),(0x4e,0x2c,0x1c)]
GLOW=[(255,255,255),(0xff,0xe0,0xff),(0xff,0x8a,0xd8),(0xb0,0x3a,0x8a)]
L_=lambda rows,cx=0,cy=0: Lay().add(rows,cx,cy)
E=[]
# 1 demon head: bold horned silhouette, glowing eyes, fangs
E.append(comp([(L_(['#.........#','##.......##','.##.....##.','..#######..','.#########.','##w#####w##','###########','.##w#w#w##.','..#######..']),EL)]))
# 2 spiked mace head (steel) on a violet handle
spikes=[(0,-6),(0,-5),(0,5),(0,6),(-6,0),(-5,0),(5,0),(6,0),(-4,-4),(4,-4),(-4,4),(4,4)]
E.append(comp([(Lay().pts(spikes),STEEL),(Lay().pts(disc(3)),STEEL),(Lay().pts([(-1,-1),(-2,0),(0,-2)],'w'),STEEL)]))
# 3 crossed battle axes (steel heads break the rim, wooden hafts)
def axe(flip):
    f=(lambda x,y:(-x,y)) if flip else (lambda x,y:(x,y))
    haft=Lay().pts([f(i,-i) for i in range(-5,4)]+[f(i+1,-i) for i in range(-5,3)])
    head=Lay().pts([f(x,y) for (x,y) in [(2,-6),(3,-6),(4,-6),(5,-6),(1,-5),(2,-5),(3,-5),(4,-5),(5,-5),(6,-5),(2,-4),(3,-4),(6,-4),(6,-3),(5,-3)]])
    return [(haft,HANDLE),(head,STEEL)]
E.append(comp(axe(True)+axe(False)))
# 4 rank chevrons: two bold Vs with a star on top
E.append(comp([(L_(['#.......#','##.....##','.##...##.','..##.##..','...###...'],0,3),EL),(L_(['#.......#','##.....##','.##...##.','..##.##..','...###...'],0,-1),EL),(spark(0,-6),GLOW)]))
# 5 fanged jaw: open maw with four fangs
E.append(comp([(L_(['.#########.','###########','#w..w.w..w#','w.........w','...........','w.........w','#w..w.w..w#','###########','.#########.'],0,0),EL)]))
# 6 flaming eye: almond eye, violet iris, flame crest
E.append(comp([(L_(sym(['#..#.','#.##.','####.'])[::1],0,-5),GLOW),(L_(['..#####..','.#wwwww#.','#ww###ww#','.#wwwww#.','..#####..'],0,1),BONE),(Lay().pts(disc(1,0,1)),EL),(dot(0,1,'x'),EL)]))
# 7 chunky crown with a gem
E.append(comp([(L_(['#...#...#','##.###.##','#########','#########','.#######.'],0,0),[(255,255,255),(0xff,0xf0,0xb8),(0xf2,0xc3,0x5b),(0x7a,0x4f,0x1f)]),(L_(['.#.','###','.#.'],0,1),EL)]))
# 8 bat: wide wings breaking both sides
E.append(comp([(L_(['#...........#','##...#.#...##','####.###.####','#############','.##.#####.##.','.#...###...#.','......#......'],0,0),EL),(Lay().pts([(-1,-1),(1,-1)],'w'),EL)]))
# 9 claw: three bone claws rising, curling right
E.append(comp([(L_(['.#...#...#.','##..##..##.','#...#...#..','#...#...#..','##..##..##.','.##..##..##','..#########','..########.'],0,0),BONE)]))
# 10 horned helm with T visor (steel)
E.append(comp([(L_(sym(['#....','##...','.#...']),0,-5),BONE),(L_(['..#####..','.#######.','#########','##ooooo##','####o####','####o####','.###o###.'],0,1),STEEL)]))
OUT6={'elite':E}
if __name__=='__main__':
    BG=(0x8e,0x1f,0x3a); C=26; S=7
    sheet=Image.new('RGB',(10*C,C),BG)
    for k,ic in enumerate(E):
        cx,cy=k*C+13,13
        plate(sheet,cx,cy,PLATE['elite'])
        for (x,y),c in ic.items():
            if 0<=cx+x<sheet.width and 0<=cy+y<C: sheet.putpixel((cx+x,cy+y),c)
    big=sheet.resize((sheet.width*S,sheet.height*S),Image.NEAREST)
    small=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST)
    out=Image.new('RGB',(big.width,big.height+small.height+36),(0x1b,0x17,0x33))
    out.paste(big,(0,0)); out.paste(small,(0,big.height+36))
    d=ImageDraw.Draw(out)
    names=['demon head','spiked mace','crossed axes','rank chevrons','fanged maw','flaming eye','crown','bat','claws','horned helm']
    for k in range(10): d.text((k*C*S+4,2),f"E{k+1} {names[k]}",fill=(255,255,255),font_size=16)
    d.text((8,big.height+6),"Smaller preview",fill=(255,240,184),font_size=20)
    out.save('r6_sheet.png')
