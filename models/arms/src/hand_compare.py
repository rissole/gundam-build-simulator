"""Run python3 -B models/arms/src/hand_compare.py from the root.

Use the guide cameras and the hanging transform from AR-form's form_look.
HAND uses the original ar1_guides.page detail. All crops are in the
paintings' native pixels, with the same magnification on both sides.
"""
import json, os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

IMAGES = Path('design/arms/images')
sys.path.insert(0, str(IMAGES))
from ar1_guides import Arm, Cam, VIEW, VTOP, dot

arm = Arm(-1)
ground = 80 + VTOP*VIEW
side = Cam('side', VIEW, 765, ground)
side.f, side.r = (-1, 0, 0), (0, -1, 0)
# The two gauntlet source paintings are unchanged below the shoulder
# splice in mix(). Avoid re-encoding those pixels and the tiny sheet crops.
views = [
    ('HAND', 'arm-mix', (159, 255), 390,
     Cam(None, 146, 159, 224, (-11.4, 7.2, 8.6), arm.p(6.36, -.12, .05))),
    ('HERO', 'hero-gauntlet', (777, 1290), 360,
     Cam(None, 142, 512, 768, (-10.5, 14.5, 8.6), (-2.50, 0, 11.9))),
    ('SIDE', 'views-gauntlet', (745, 850), 220, side),
    ('BACK', 'views-gauntlet', (1160, 850), 220, Cam('back', VIEW, 1630, ground)),
]
# LEFT ARM uses the hero camera, cropped and scaled to 908 px tall.
views.append(('LEFT ARM','arm-mix',(448,854),210,views[1][-1]))

def shot(centre, width, cam):
    # Inverse of hang(). Mirroring reverses the horizontal axis of the
    # camera. Flip the rendered tile back when pairing it with the painting.
    def local(v):
        return [dot(v, axis) for axis in (arm.e, arm.f, tuple(-x for x in arm.u))]
    origin = local(arm.C)
    eye = cam.eye or [c+10*d for c,d in zip(arm.C,cam.f)]
    x, y = cam.q(arm.C)[:2] if not cam.eye else (cam.cx, cam.cy)
    return dict(location=[a-b for a,b in zip(local(eye),origin)],
                forward=local(cam.f), up=local(cam.u),
                shift=[(x-centre[0])/width, (y-centre[1])/width],
                scale=width/cam.k, distance=cam.D if cam.eye else None)


def render(work, form=False):
    shots = [shot(*v[2:]) for v in views[:4]]
    k = 1536/908
    shots.append(shot((512+156*k,762*k),210*k,views[4][-1]))
    job = dict(form=form, wrist=True, out=str(work/'view'), size=[900,900], poses=[
        # Vary the guide curl across the four fixed hinge centres.
        dict(fingers=[[8,28,26],[14,30,26],[19,30,26],[25,32,26]],
             thumb=[46,0,6],shots=shots[:1]),
        dict(fingers=[66,88,84],thumb=[49,2,70],shots=shots[1:])])
    if form:
        job['size'] = [380,380]
        job['poses'] = [dict(pose,study=i,thumb=angles)
                        for i,trial in enumerate([((50,0,9),angles) for angles in
                                                  [(49,2.5,76),(50,2.5,74),(51,2.5,72)]])
                        for pose,angles in zip(job['poses'],trial)]
    else:
        sys.path.insert(0,'design/arms/parts')
        import thumb, finger
        job['poses'][1]['fingers'] = finger.FIST
        job['poses'][0]['thumb'] = [50,0,9]
        job['poses'][1]['thumb'] = thumb.FIST
    path = work/'views.json'
    path.write_text(json.dumps(job))
    subprocess.run(['blender','-b','--factory-startup','--python-exit-code','1',
                    '--python','models/arms/src/hand_view.py','--',str(path)],check=True)


def sheet(work, output='models/arms/output/hand-poses.jpg'):
    form = str(output).endswith('hand-form.jpg')
    size = 272 if form else 380
    page = Image.new('RGB',(1160,1580) if form else (1584,1312),'#eff1f3')
    draw = ImageDraw.Draw(page)
    font = ImageFont.truetype('Arial Bold.ttf',17)
    for i,(name,source,(x,y),width,_) in enumerate(views):
        art = Image.open(IMAGES/(source+'.jpg')).convert('RGB')
        if name == 'HAND':
            art = art.crop((1197,555,1509,997))
            tile = Image.new('RGB',(width,width),'white')
            tile.paste(art,(width//2-x+3,width//2-y+3))
        else:
            h = width//2
            tile = art.crop((x-h,y-h,x+h,y+h))
        panels = [(tile,'PICTURE')]
        for k,title in enumerate(('A','B','C') if form else ('MODEL',)):
            view = Image.open(work/f'view-{i+5*k:02d}.png').convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            model = Image.new('RGB',view.size,'white')
            model.paste(view,mask=view.getchannel('A'))
            panels.append((model,title))
        for j,(panel,title) in enumerate(panels):
            if form:
                a,b = 16+288*j, 38+314*i
            else:
                a,b = 16+(394 if i==4 else 788*(i%2))+382*j, 44+434*(i//2)
            draw.text((a+4,b-29),name+'    /    '+title,font=font,fill='#202e42')
            page.paste(panel.resize((size,size),Image.Resampling.LANCZOS),(a,b))
    page.save(output,quality=96,subsampling=0)


if __name__ == '__main__':
    work = Path(os.environ['SWARM_SCRATCH'])/'AM30'
    work.mkdir(parents=True,exist_ok=True)
    render(work)
    sheet(work)
