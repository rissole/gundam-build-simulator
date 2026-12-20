"""Lay out square-pixel Cycles images. No change of aspect ratio."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys,json
root=Path(__file__).resolve().parents[1]
rnd=int(sys.argv[1])
dest=root/'output/pv200'/f'round-{rnd}'
dest.mkdir(exist_ok=True)
source=[None,dest,root/'work/r2',root/'work'][rnd]
ink='#162536'
fog='#f1f4f6'
steel='#455a6c'
blue='#146197'
gold='#f4ad40'
def label(x,y,s,size=30,c=ink,bold=True,anchor='la'):
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size)
 d.text((x,y),s,font=font,fill=c,anchor=anchor)
def line(p,c=blue,w=3):d.line(p,fill=c,width=w)
def plate(w,h,sub,title,dark=False):
 global im,d
 im=Image.new('RGB',(w,h),ink if dark else fog)
 d=ImageDraw.Draw(im)
 d.rectangle((0,0,w,116),ink)
 d.rectangle((42,26,52,92),gold)
 label(78,20,'PV-200    /    HIP DRIVE      +      '+sub,22,gold)
 label(76,49,title,45,'white')
 label(w-48,58,'PV01     /     R%02d'%rnd,28,'white',anchor='rm')
def paste(name,x,y):
 pic=Image.open(source/(name+'.png')).convert('RGBA')
 im.paste(pic,(x,y),pic)
def bar(x,y,ppm,mm,c=ink):
 w=round(ppm*mm/1000)
 line((x,y,x+w,y),c,6)
 for u in (x,x+w):line((u,y-8,u,y+8),c)
 label(x+w+16,y,str(mm)+' mm',23,c,anchor='lm')
def save(n):im.save(dest/(n+'.jpg'),quality=95,subsampling=0)
plate(2000,1040,'01    /    STUDIO','Neutral carry    ·    1,323 mm between centres' if rnd>1 else 'First fit    ·    rod at closed datum, eye at neutral')
paste('hero',0,117)
label(60,166,'PV-205   /   PV-201   /   PV-203   /   PV-204',24,steel)
label(60,204,'Base eye, barrel, chrome rod and rod eye',26,steel,False)
bar(1570,957,2000/(1.61 if rnd==1 else 1.72),200)
save('01-studio')
plate(3720,1330,'02    /    PARTS','Jig inventory    ·    assembled scale and approved exploded reference')
paste('parts',0,120)
ref=Image.open(root.parents[1]/'design/torso/images/pv200-cylinder.jpg')
ref.thumbnail((1660,1160))
im.paste(ref,(2080,196))
label(2080,150,'APPROVED DRAWING     /     20 DEC 2026     /     ILLUSTRATIVE PROPORTIONS',24,steel)
def leader(x,y,a,b,txt):
 x=round(x*2000/1120);y=round(y*2000/1120)+120
 line((x,y,a,b,a+28,b))
 d.ellipse((x-6,y-6,x+6,y+6),blue,'white',2)
 label(a+35,b,txt,27,blue,anchor='lm')
for row in [(132,475,60,1115,'205   Base eye'),(214,326,102,510,'209   Clock collar'),(335,284,415,411,'206   Valve block'),(455,176 if rnd>1 else 152,865,285,'402   Hose pair'),(424,405,729,695,'201   Barrel'),(605,364,1030,604,'203   Piston + rod'),(892,288,1445,446,'202   Gland'),(989,261,1650,337,'204   Rod eye'),(487,550,905,1214,'207   Index rail'),(720 if rnd>1 else 650,558 if rnd>1 else 520,1350,1176,'208   Lock pin')]:leader(*row)
bar(70,1260,2000/2.88,200)
save('02-exploded')
if rnd==1:sys.exit()
plate(2080,1080,'03    /    DATUMS','Side and base end    ·    neutral')
paste('side',100,216)
ppm=1860/1.59
a=1030-.66*ppm
b=a+1.323*ppm
for x in (a,b):line((x,182,x,295),blue,2)
line((a,191,b,191))
label(1030,156,'1,323 mm    /    PV-205 to PV-204',26,blue,anchor='ma')
bar(110,592,ppm,200)
paste('end',80,564)
label(657,651,'BASE END     /     VIEW ALONG −Z',25,blue)
label(657,710,'PV-205     Ø160 × 90     ·     220 across parking lugs',34)
label(657,776,'PV-201     Ø140     /     PV-203     Ø70',34)
label(657,844,'PV-207     −X rail     /     PV-206     +X valve pad',29,steel,False)
label(657,897,'PV-208     +Y pull     /     PV-402     clipped for transit',29,steel,False)
bar(660,1009,520/.32,100)
save('03-datums')
plate(2140,1470,'04    /    LONGITUDINAL CUT','660 mm stroke    ·    PV-203 in ochre    /    PV-202 guide in bronze')
for i,(span,p,eng) in enumerate([(1020,119,766.5),(1323,422,463.5),(1680,779,106.5)]):
 y=159+i*409
 paste('cut'+str(span),20,y+46)
 label(58,y,str(span)+' mm    /    '+['CLOSED','NEUTRAL   ·   PIN IN','EXTENDED'][i],30,blue)
 label(2060,y,'Piston %d–%d mm     /     Rail overlap %.1f mm'%(p,p+28,eng),28,ink,anchor='ra')
 line((58,y+380,2070,y+380),'#cbd6db',2)
bar(63,1425,2100/1.94,200)
label(2056,1425,'105 mm guide    ·    positions measured from base eye',26,steel,anchor='rm')
save('04-sections')
plate(1860,2390,'05    /    THREE-PLACE JIG','Batch A    ·    one station shown    /    clamp and wheel act on all three')
steps=['201   Barrel to stop','203   Piston on axis','202   Seat gland','204   Thread rod eye','205   Fit base eye','209   Lock collar','206   Valve to pad','207   Fit slide','Set wheel to 1,323 mm','208   Engage lock','402   Couple and clip','Open clamp bar']
for j,step in enumerate(steps):
 x=40+(j%2)*912
 y=150+(j//2)*359
 label(x+15,y,'HC-A%02d'%(j+1),26,blue)
 label(x+172,y,step,26)
 paste('j%02d'%(j+1),x,y+39)
 line((x,y+326,x+858,y+326),'#cbd6db',2)
bar(58,2332,860/(1.9 if rnd==3 else 1.78),500)
label(1797,2332,'Headstock left     /     Tailstock right     /     Fixture schematic',25,steel,anchor='rm')
save('05-jig')
plate(2320,1410,'06    /    SIX DOCKS','PV-200    ·    robot-space placement    /    Ø160 × 340 pin paths',True)
coords=json.loads((source/'clock.json').read_text())
for i,hand in enumerate('LR'):
 x=10+i*1160
 paste('hip'+hand,x,148)
 label(x+52,166,['LEFT','RIGHT'][i]+'    /    PV-P60220 ×6',31,gold)
 for k,t in enumerate(['outer','inner','rear']):
  u,v=coords[hand+'-'+t][0]
  u+=x;v+=148
  line((u,v-30,u,v-106),gold,3)
  label(u,v-123,['01   OUTER','02   INNER','03   REAR'][k],23,'white',anchor='ms')
line((1160,166,1160,1270),steel)
bar(65,1338,1180/2.87,500,'white')
label(2248,1338,'01   +Y       /       02   +Y       /       03   −Y        ·        Hoses shown parked',28,'white',anchor='rm')
save('06-clocking')
plate(1960,1410,'07    /    INTERFACES','PV-P60220    ·    shouldered pin and captive keeper')
paste('pin',20,140)
paste('tail',1160,150)
bar(65,735,1040/.33,50)
bar(1215,735,680/.16,50)
label(933,730,'Ø60 × 220    /    release at head',28,blue,anchor='rm')
label(1867,730,'Far dog',28,blue,anchor='rm')
line((40,791,1910,791),'#cbd6db')
paste('lugs',60,787)
label(960,893,'PV-205    /    PARKING LUGS',30,blue)
label(960,973,'±110 mm from the eye centre',42)
label(960,1058,'View down the pin bore    ·    +Z up',30,steel,False)
label(960,1123,'16 × 28 mm lands    /    22 × 34 mm lips',30,steel,False)
bar(960,1268,850/.29,50)
save('07-interfaces')
