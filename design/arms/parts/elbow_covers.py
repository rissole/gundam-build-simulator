"""AF2 study in arm coordinates. See elbow_covers.md for commands."""
from copy import copy
import math
import sys
from pathlib import Path

MODE = sys.argv[1:]
sys.argv = sys.argv[:1]
sys.dont_write_bytecode = True
import form_look as look
import whole_fit as w
import kit
import covers as stock
import pauldron as paul
from frame_fit import gauge
from elbow import A, B, X, axial, pose, carrier, moving
from PIL import Image, ImageDraw, ImageFont


from covers import elbow_shapes as covers, shoulder_shapes as shoulder


def socket():
    so, _, _ = w.bone.chest()
    for p in so.P:
        if p.page in 'rim petals crown rimscrews spine foot bridge clevis bushes pins plugs'.split():
            for q in p.placed:
                yield gauge(p.pn,p.add,p.cut).moved((tuple(tuple(x*y for x,y in zip(row,q.flip)) for row in kit.I3),q.off)).moved(paul.T)
    for side in (1,-1):
        def seated(shapes):
            axes = (so.U,so.neg(so.E),so.neg(so.F))
            return shapes if side == 1 else [so.turned(a,axes,so.C) for a in shapes]
        yield gauge('CH-841',seated(so.HB),seated(so.HC)).moved(paul.T)
        yield gauge('CH-843',seated(so.HS)).moved(paul.T)


def scene(bend, proposed, opened=False):
    """Same visible stock on both sides. Include the seated socket, not its rack."""
    objects = (w.head(splay=18.5)+list(socket())+w.shells.upper()+moving(bend)
               +w.ram.moving(bend)+w.lines_fit.HEAD[:2])
    objects += [q.moved(pose(bend)) for q in w.frame_fit.FRAME+w.shells.forearm(0)]
    for i,r in enumerate(w.lines.RADII):
        path = w.lines.run(i,bend)
        objects.append(gauge('line',kit.pipe(path,r,m=8)).moved(pose(bend)))
    if proposed:
        objects += list(covers(bend,opened))+list(shoulder())

    def hang(p):
        x,y,z = paul.world(p)
        return -x,y,z

    for i,q in enumerate(objects):
        key = kit.short(q.piece.pn)
        if q.hi[2] < -4.25 or not key.startswith(('AR-', 'CH-', 'line')):
            continue
        if (bend or opened) and q.lo[2]>-1.76:
            continue
        colour = look.PAINT.get(q.piece.mat,look.PAINT['dark'])
        if proposed:
            if key in ('AR-267','AR-697'):
                colour = (65,66,68)
            if key in ('AR-672','AR-266'):
                colour = (88,87,88)
            if key in ('AR-134','AR-147'):
                colour = (214,219,222)
        faces = [([hang(p) for p in f],f) for f,*_ in q.faces()]
        cut = look.holes(q)
        if proposed and key=='AR-213':
            # Leave the mouth ochre on the dark casting. The source solids
            # already have the hole. Paint two disjoint regions on that face.
            a = math.radians(float(q.piece.pn.split('@')[1])+2.5)
            def mouth(p,c=math.cos(a),s=math.sin(a)):
                x,y,z = p
                return x*c+y*s>.56 and math.hypot(y*c-x*s,z+1.66)<.043
            yield 0,i,colour,faces,lambda p,m=mouth,h=cut: not m(p) or h(p)
            yield 0,i,look.PAINT['dark'],faces,lambda p,m=mouth,h=cut: m(p) or h(p)
        elif key=='AR-268':
            # The end button and the turned shoulder share one stock number.
            split = len(faces)-len(q.piece.add[-1].faces)
            yield 0,i,(137,135,131),faces[:split],cut
            yield 0,i,(77,76,74),faces[split:],cut
        else:
            yield 0,i,colour,faces,cut


def sheet(path,k):
    """Match the painting's cameras, using crops and uniform magnification."""
    shots = look.shots(k)
    ink, accent, paper = '#202b35','#995016','#f3f1ec'
    im = Image.new('RGB',(1920,1920),paper)
    draw = ImageDraw.Draw(im)
    def label(x,y,title,size=24,fill=ink):
        draw.text((x,y),title,font=ImageFont.truetype(look.guide.g.FONT,size),fill=fill)
    label(30,18,'LEFT ARM    /    Elbow guards and shoulder',44)
    label(1412,32,'AF2     /     DESIGN STUDY     18.5° OUT',25,accent)
    draw.line((30,84,1890,84),fill=ink,width=2)
    panels = [
        ('HERO',30,102,'hero',(364,185,914,1021)),
        ('FRONT',976,102,'front',(64,67,444,645)),
        ('SIDE',30,670,'side',(578,67,958,645)),
        ('HERO    /    Drum detail',30,1238,'hero',(440,660,872,990))]
    for name,x,y,_,_ in panels:
        label(x,y,name,26)
        for j,text in enumerate(('Painting','Today','Proposal')):
            label(x+j*306,y+38,text,23,accent if j==2 else ink)
    label(976,670,'SIDE    /    90° bend',26)
    label(976,708,'Today',23)
    label(1436,708,'Proposal',23,accent)
    label(976,1238,'HERO    /    Covers lifted off',26)
    label(976,1276,'Front guard    /    Four drum shells    /    Two plates    /    Four caps',22,accent)

    def put(pic,x,y,width,height):
        im.paste(pic.resize((width,height),Image.Resampling.LANCZOS),(x,y))

    for j in range(3):
        if j:
            look.scene = list(scene(0,j==2))
        for name,x,y,view,box in panels:
            painting,cam,*_ = shots[view]
            pic = look.one(copy(cam),box,k)[0] if j else painting.crop(box)
            put(pic,x+306*j,y+74,302,231 if y>1200 else 460)
    for j in range(2):
        look.scene = list(scene(90,j==1))
        cam = copy(shots['side'][1])
        cam.k = 218*k
        cam.cx,cam.cy = 285*k,2750*k
        view = look.draw(look.scene,cam,(455*k,460*k))[0]
        put(view,976+460*j,744,455,460)

    look.scene = list(scene(0,True,True))
    cam = copy(shots['hero'][1])
    cam.k = 182*k
    x,y,_ = cam.q((-3.4,.48,11.6))
    cam.cx += 457*k-x
    cam.cy += 258*k-y
    put(look.draw(look.scene,cam,(914*k,514*k))[0],976,1312,914,514)
    label(30,1580,'01    /    Elbow',26,accent)
    label(30,1624,'The front guard turns with the links. The half shells follow the drums.',25)
    label(30,1660,'The rear stays open for the rams and a view of the teeth.',25)
    label(30,1720,'02    /    Shoulder',26,accent)
    label(30,1764,'Both models include the chest socket and all three pinned drives.',25)
    label(30,1800,'The proposal adds short drum extensions and bright sleeves on the guides.',25)
    draw.line((30,1852,1890,1852),fill=ink,width=2)
    label(30,1870,'Same camera and light within each pair     /     Open view spaced for visibility     /     Chest shell omitted',23)
    im.save(path,quality=95,subsampling=0)


def check(step):
    assert step > 0 and 140 % step == 0
    hits = {}
    def test(batch, context, angle):
        for i,q in enumerate(batch):
            bounds = w.box(q)
            for r in context+batch[:i]:
                if not w.overlap(bounds,r):
                    continue
                pair = q.key,r.key
                if pair not in hits and (depth:=kit.meet(q,r)):
                    hits[pair] = angle,round(depth*1000,2)
                    print(pair,hits[pair],flush=True)

    upper = w.shells.upper()+w.lines_fit.HEAD
    lower = w.lower()+w.shells.forearm(0)
    body = w.Tree(list(w.fixed()))
    for splay in (18.5,20):
        chest = [q.moved(kit.turned(w.O,w.Y,splay-18.5)) for q in socket()]
        extra = list(stock.installed(splay))
        test(extra,w.head(splay=splay)+chest,splay)
        if splay == 18.5:
            context = w.head(splay=splay)+chest+w.lines_fit.HEAD[:2]
            # Wrap the spring strip around the guide, back first. The
            # open U passes the guide and its switch between parallel jaws.
            for q in stock.sleeve.placed:
                flat = [kit.box(-.081,.081,-.079,-.070,.438,.603)]
                for x in (-.081,.072):
                    flat.append(kit.box(x,x+.009,-.071,.059,.438,.603))
                loose = gauge(q.key,flat).moved((q.rot,q.off))
                for i in range(17,-1,-1):
                    test([loose.moved(q.turn((0,-i*.01,0)))],context,('wrap',i))
                context.append(q)
            for q in stock.lip.placed:
                for delta in kit._steps(stock.lip.way):
                    test([q.moved(q.turn(delta))],context,('shoe',delta))
                context.append(q)
        arm = w.Tree(extra)
        for lift in range(131 if splay==20 else 1):
            T = w.after(kit.turned(w.CENTRE,X,lift),(kit.turned(w.O,w.Y,-splay)[0],w.CENTRE))
            if hit:=w.contact(arm,body,T):
                print('raise',splay,lift,hit,flush=True)
                hits[hit[:2]] = lift,hit[2]
                break
    print('Shoulder checks complete',flush=True)
    def insert(context):
        # Ideal spread profile while passing the seat. Test the closed
        # shape separately on the bend sweep. No flex or load simulation.
        order = ['AR-266','AR-265','AR-267','AR-268']
        count = 0
        pairs = zip(covers(0),covers(0,spread=True))
        for shut,loose in sorted(pairs,key=lambda pair: order.index(pair[0].key)):
            sign = 1 if shut.hi[0] > 0 else -1
            side = shut.key in order[2:]
            run = .18 if side else (.6 if shut.key=='AR-266' else .32)
            for i in range(20,0,-1):
                d = i*run/20
                off = (sign*d,0,0) if side else (0,d,0)
                test([w.Pose((kit.I3,off)).moved(loose)],context,('entry',i))
                count += 1
            context.append(shut)
        print('Entry samples',count,flush=True)

    for angle in range(0,141,step):
        T = w.Pose(pose(angle))
        context = upper+moving(angle)+w.ram.moving(angle)
        context += [T.moved(q) for q in lower+w.plumbing(angle)]
        batch = list(stock.moving(angle))
        assert len(batch)==11
        test(batch,context,angle)
        if angle == 0:
            insert(context[:])
            for i in range(1,29):
                test(batch,w.shells.forearm(.020*i),('skirt',i))
            # Both end stops of the free axial travel on each cheek.
            for d in (-.006,.005):
                for q in stock.plate.placed:
                    test([q.moved(q.turn((d,0,0)))],context+
                         [p for p in batch if p.key!=q.key],('float',d))
        if hit:=w.contact(w.Tree(batch),body,w.RAISE):
            hits[hit[:2]] = angle,hit[2]
            print('body',angle,hit,flush=True)
        if angle % 20 == 0:
            print('Bend',angle,len(context),flush=True)
    print(len(hits),'pairs',flush=True)
    if hits: raise SystemExit(1)


if __name__ == '__main__':
    if MODE and MODE[0]=='check':
        check(int(MODE[1]) if len(MODE)>1 else 5)
    else:
        sheet(Path(MODE[0]) if MODE else Path(__file__).with_name('elbow-covers.jpg'),
              int(MODE[1]) if len(MODE)>1 else 2)
