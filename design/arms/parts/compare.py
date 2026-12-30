"""From root with TMPDIR set to scratch, run python3 -B design/arms/parts/compare.py."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont
import form_look as look
import finger
import thumb


def sheet(work):
    hand = work/'fist.jsonl'
    job = work/'hand.json'
    job.write_text(json.dumps(dict(poses=[dict(fingers=finger.FIST,thumb=thumb.FIST,
                                              geometry=str(hand),shots=[])])))
    subprocess.run(['blender','-b','--factory-startup','--python-exit-code','1',
                    '--python','models/arms/src/hand_view.py','--',str(job)],check=True)
    # Motor and wrist ram models use local axes. Use their installed drawings.
    files = [p for p in sorted(Path('models/arms/output').glob('arms_*.glb'))
             if p.stem.split('_')[1] not in ('hand','palm','finger','thumb','motor','wram')
             and p.stem != 'arms_wrist_ram']
    look.scene = look.arm(files,hand=hand)
    result = Image.new('RGB',(1140,1600),'#f5f3ee')
    draw = ImageDraw.Draw(result)

    def label(x,y,line,size=17,fill='#213042'):
        draw.text((x,y),line,font=ImageFont.truetype(look.guide.g.FONT,size),fill=fill)

    label(24,14,'LEFT ARM    /    Chosen picture and assembled model',32)
    shots = look.shots(1)
    for name,x,y,h in [('hero',22,63,466),('front',572,63,466),
                       ('side',22,566,466),('back',572,566,466),('elbow',22,1070,480)]:
        painting,cam,_,box = shots[name]
        view = look.one(cam,box,1)[0]
        w = round(h*view.width/view.height)
        if name != 'elbow':
            x += (540-2*w-8)//2
        label(x,y,name.upper()+'   /   Picture')
        label(x+w+8,y,'Model',fill='#995016')
        for j,pic in enumerate((painting.crop(box),view)):
            result.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x+j*(w+8),y+27))
        print(name,flush=True)
    label(750,1190,'Installed at 18.5° out',24)
    label(750,1240,'The fist uses the saved hand models.')
    label(750,1270,'Bent finger leads are omitted.')
    label(750,1320,'Motor and wrist ram internals,')
    label(750,1350,'socket and missing parts use drawings.')
    label(750,1400,'The elbow painting predates the fit.')
    result.save(look.HERE/'arm-comparison.jpg',quality=95,subsampling=0)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        sheet(Path(d))
