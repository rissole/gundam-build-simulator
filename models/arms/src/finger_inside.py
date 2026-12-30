"""Render the finger stock, the gear train and the open assembly.
blender -b --factory-startup -P models/arms/src/finger_inside.py
python3 models/arms/src/finger_inside.py
"""
import os
from pathlib import Path
import sys

work = Path(os.environ['SWARM_SCRATCH'])/'AM33'
work.mkdir(exist_ok=True)
numbers = ['AR-'+str(i) for i in (541,542,543,544,545,546,547,548,549,554,
                                  556,557,558,559,560,567)] + ['R-32','H-08050','H-10030','H-10040']


def render():
    import bpy
    sys.dont_write_bytecode = True
    sys.path.insert(0, 'models/power-core/src')
    from studio import Studio
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    stock = []
    for family in ('bones','armour','ends','drive','hardware','fittings','electrics','rings'):
        with bpy.data.libraries.load('models/arms/arms_finger_'+family+'.blend') as (src, dst):
            dst.objects = [n for n in src.objects if '__' in n]
        for o in dst.objects:
            if o.get('page','').startswith('finger.'):
                scene.collection.objects.link(o)
                stock.append(o)
                o.hide_render = True
    assert len(stock) == 105, len(stock)
    studio = Studio(scene, work, samples=12)
    scene.view_settings.exposure = .18

    def shot(name, objects, size, eye, up=(0,0,1)):
        for o in objects:
            o.hide_render = False
        studio.view(name, size, eye, objects, up=up, padding=1.22 if name.startswith('H-') else 1.12)
        for o in objects:
            o.hide_render = True

    directions = {541:(1,.38,.4), 544:(.54,1,.5), 545:(.4,1,.28), 546:(1,.42,.32),
                  547:(1,.28,.32), 548:(-.22,1,-.25), 554:(.48,1,.48), 556:(1,.44,.4),
                  559:(-1,.35,.44), 560:(-.8,1,.64), 567:(1,.45,.2)}
    for pn in numbers:
        o = next(o for o in stock if o['part_id'] == pn and o.name.endswith('__001'))
        eye = directions.get(int(pn[3:]), (1,.68,.54)) if pn.startswith('AR') else (-.65,1,-.65)
        if pn == 'AR-557':
            # Show the middle clip at hand scale. The full run is visible below.
            o.hide_render = False
            studio.view(pn,(312,195),(.6,1,.05),[o],up=(1,0,0),target=(.084,.185,-7.254),scale=.144)
            o.hide_render = True
        else:
            shot(pn,[o],(312,195),eye)
    drive = [o for o in stock if o['part_id'] in numbers[:8]+['AR-567'] and o.location.z < -7.4]
    assert len(drive) == 11
    scene.view_settings.exposure = .58
    shot('joined',drive,(464,372),(1,.5,.35))
    shot('mesh',drive,(464,372),(.12,1,-.14))
    opened = [o for o in stock if o['page'].split('.')[-1] not in ('backs','shoes')]
    scene.view_settings.exposure = .18
    shot('open',opened,(1584,351),(1,.25,.11),(0,1,0))


def board():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    canvas = Image.new('RGB',(1600,1600),'#10151d')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)

    def panel(name,x,y,label):
        image = Image.open(work/(name+'.png'))
        canvas.paste(image,(x,y))
        draw.text((x+9,y+8),label,font=font,fill='#f1f1ed')

    for i, pn in enumerate(numbers):
        panel(pn,8+317*(i%5),8+201*(i//5),pn)
    panel('joined',8,812,'01    Drive')
    panel('mesh',478,812,'02    Worm and quadrant')
    for kind, x, width in [('apart',948,402), ('together',1350,242)]:
        ref = Image.open('design/arms/parts/finger-'+kind+'.jpg')
        if kind == 'together':
            ref = ref.crop((int(.30*ref.width),0,int(.69*ref.width),ref.height))
        canvas.paste(ImageOps.pad(ref,(width,372),color='#f6f6f5'),(x,812))
    panel('open',8,1190,'03    Open finger')
    draw.text((17,1560),'ROBOT FINGER     /     INTERNAL PARTS                                       Individual views at different scales. AR-557 shows the middle clip.',
              font=font,fill='#c5d0df')
    canvas.save('models/arms/output/finger-inside.jpg',quality=95,subsampling=0)


if __name__ == '__main__':
    (render if 'bpy' in sys.modules else board)()
