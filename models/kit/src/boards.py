"""Typeset the approved crops next to the raw Cycles captures. Run from models/kit."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import sys,shutil
rnd=int(sys.argv[1])
base=Path('../../design')
sheet=Image.open(base/'visual-design/turnaround/style-sheet-v3.jpg')
leg=Image.open(base/'legs/images/lg01-structure-v3.jpg')
foot=Image.open(base/'legs/foot-and-ankle/images/fa02-structure.jpg')
ink='#23272c'
rust='#b05525'
def text(x,y,s,size=25,col=ink,bold=True):
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+('DIN Alternate Bold.ttf' if bold else 'Arial.ttf'),size)
    draw.text((x,y),s,font=font,fill=col)
def start(title,h):
    global canvas,draw
    canvas=Image.new('RGB',(2240,h),'#f8f7f4');draw=ImageDraw.Draw(canvas)
    draw.rectangle((60,53,79,110),fill='#d4861d')
    text(98,42,title,59)
    text(1650,68,f'KIT    /    0A   V2    +    CYCLES    /    R{rnd:02}',30)
    draw.line((60,146,2180,146),fill=ink,width=3)
def pair(x,y,label,ref,key,w,h,tag='STYLE 03'):
    text(x,y,label,31)
    text(x+w-132,y+6,tag,19,'#686968')
    text(x+w+12,y+6,'KIT   /   '+key.removeprefix('Chip').upper(),19,rust)
    a=ImageOps.fit(ref,(w,h),method=Image.Resampling.LANCZOS)
    canvas.paste(a,(x,y+50))
    raw=Image.open('work/'+key+'.png').convert('RGBA')
    if key=='bracket':
        raw=raw.transpose(Image.Transpose.ROTATE_180)
    tile=Image.new('RGB',(w,h),'#eeedea')
    render=ImageOps.contain(raw,(w,h),method=Image.Resampling.LANCZOS)
    tile.paste(render,((w-render.width)//2,(h-render.height)//2),render)
    canvas.paste(tile,(x+w+12,y+50))
def finish(name):
    file=Path('output/board-'+name+'.jpg')
    canvas.save(file,quality=96,subsampling=0)
    shutil.copyfile(file,file.parent/'rounds'/('r2-round%d-'%rnd+file.name))
start('SURFACE STUDIES',3080)
for j,(key,name) in enumerate(zip(['Ivory','Frame','Ochre','Red'],['WARM OFF-WHITE','GUNMETAL','SAFETY OCHRE','STENCIL RED'])):
    x=[22,392,760,1130][j]
    pair(60+j%2*1080,175+j//2*255,name,sheet.crop((x,17,x+349,131)),'Chip'+key,514,169)
for j,(key,label) in enumerate(zip(['edge','wells','hatch','rail','stencil','intake','bells'],['PLATE EDGE','HEX BOLTS','ACCESS HATCH','GRAB RAIL','STENCIL','CHEST INTAKE','CALF NOZZLES'])):
    x=[22,392,760,1130][j%4];y,h=(189,330) if j<4 else (575,384)
    pair(60+j%2*1080,700+j//2*591,label,sheet.crop((x,y,x+349,y+h)),key,514,514)
text(1140,2540,'SECTION    /    01',22,rust)
text(1140,2604,'PAINT  +  HARDWARE',47)
for j,line in enumerate(['The left image in each pair is the approved style tile.',
                        'The right image is a render of the Blender kit.',
                        'The kit uses lighter wear for plates seen at full scale.']):
    text(1140,2690+j*46,line,26,ink,False)
finish('style-match')
start('MECHANICAL STUDIES',2640)
data=[
 ('actuation','CYLINDER  /  TWO LENGTHS',foot,(540,432,855,666)),
 ('joint','EYE  /  CLEVIS  /  PIN',leg,(879,608,1047,732)),
 ('bearing','BEARING CAP',leg,(1122,471,1396,675)),
 ('axle','AXLE RETAINER',leg,(1181,497,1411,668)),
 ('bracket','TWIN LUG BRACKET',foot,(715,267,916,416)),
 ('spar','BOX SECTION',foot,(858,545,1274,853)),
 ('runs','HOSE  /  HARNESS',leg,(912,129,1205,346)),
 ('service','SERVICE BLOCK',leg,(366,185,572,337)),
 ('hardware','M12  /  M24  /  M36',None,None)]
for j,(key,title,src,area) in enumerate(data):
    x=60+j%2*1080;y=181+j//2*486
    if src:pair(x,y,title,src.crop(area),key,514,375,'LG-01' if src==leg else 'FA-02')
    else:
        text(x,y,title,31);text(x+526,y+6,'KIT   /   HARDWARE',19,rust)
        text(x,y+145,'No isolated bolt set appears',26,ink,False);text(x,y+186,'on the structure sheets.',26,ink,False)
        a=Image.open('work/hardware.png').resize((514,375))
        canvas.paste(a,(x+526,y+50),a)
text(1140,2196,'SECTION    /    02',22,rust)
text(1140,2260,'STRUCTURE  +  SERVICES',46)
for i,s in enumerate(['LG-01   /   Leg structure, revision 3','FA-02   /   Foot and ankle structure','Crops show the closest detail or mounting context.']):
    text(1140,2340+i*45,s,26,ink,False)
finish('mechanical')
