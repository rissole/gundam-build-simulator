"""Run with blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 -P models/foot-fa02/src/ankle_sweep.py
Full pitch x roll grid plus independent forefoot travel at neutral pitch and roll. Reuse look_sweep's triangle BVH and edge minima.
Span limits per actuator: design/legs/foot-and-ankle/actuators.md "Nominal usable eye-to-eye
limits" (pitch 640-860, roll 480-640; 08a applied the pitch limits to roll too).
With `ankle-hardware` present (08a Opus) its parts join as groups by motion: hw-rear, hw-pitch,
hw-roll and the eye-pin sets pinA (rear) / pinB (pitch); no crossings with core or frame (bearing
and thrust interfaces have running clearance), >= 10 to the actuators outside their own eye pins,
>= 25 to every shell group. 08b Opus adds pinC (pitch), pinD (roll), pinE (rear), pinF and hw-fore
(forefoot): the same rules on the grid (pins C and D held 0 to their eyes without the spherical
bearing, whose inner ring follows the pin while this rigid model tilts it with the housing), plus forefoot travel for F's sets against everything fixed
and for the fixed sets against the moving forefoot. Hardware seated on a mount moves with it and
is skipped against it (fit_check covers seats).
"""
import bpy, sys, math, itertools
from pathlib import Path
import numpy as np
from mathutils import Matrix as M,Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_sweep import Surface, gap, pose
C=bpy.data.collections
O=bpy.data.objects
I=M.Identity(4)
def include(layer):
    layer.exclude=False
    for child in layer.children:include(child)
def prepare():
    for n in ['context','context-actuators']:
        include(bpy.context.view_layer.layer_collection.children[n])
    bpy.context.view_layer.update()
    assert O['FA-510__001'].matrix_world.translation.length>.5
def matrices(phi,rho,theta=0):
    m=pose(phi,rho,theta)
    m.update(ring=m['pitch'],adapter=m['roll'])
    stats={}
    for k,num,parent,tip in [('P',1,I,m['pitch']),('R',2,m['pitch'],m['roll']),('F',3,I,m['forefoot'])]:
        o=O['FA-510__00%d'%num]
        b,e,n=[V(o[j]) for j in ('base_eye','rod_eye','pin_axis')]
        r=parent.to_3x3()@(e-b)
        s=tip@e-parent@b
        rot=r.rotation_difference(s).to_matrix().to_4x4()
        t=M.Translation(parent@b)
        base=t@rot@t.inverted()@parent
        m[k+'base']=base
        m[k+'rod']=M.Translation(s.normalized()*(s.length-r.length))@base
        stats[k]=(s.length*1000,*[math.degrees((base.to_3x3()@n).angle(a.to_3x3()@n)) for a in (parent,tip)],
                  *[math.degrees((a.to_3x3()@(e-b)).angle(s)) for a in (parent,tip)])
    return m,stats
def main():
    prepare()
    grid=list(itertools.product(range(-20,21),range(-10,11)))
    states={p:matrices(*p) for p in grid}
    toe={t:matrices(0,0,t) for t in range(31)}
    spans=[st['F'][0] for m,st in toe.values()]
    bad=[]
    print('F span mm',round(min(spans),3),round(max(spans),3),'limits 470 640')
    if min(spans)<470 or max(spans)>640 or abs(min(spans)-494.55)>.01 or abs(max(spans)-612.05)>.01:
        bad.append('F span')
    for k,(lo,hi) in [('P',(640,860)),('R',(480,640))]:
        s=np.array([st[k] for m,st in states.values()])
        print(k,'span mm; base/rod pin misalignment; base/rod swing deg',s.min(0).round(3),s.max(0).round(3),'limits',lo,hi)
        if s[:,0].min()<lo or s[:,0].max()>hi:bad.append(k+' span')
    def meshes(n):return [o for o in C[n].all_objects if o.type=='MESH']
    shells=[c.name for c in C['shells'].children]
    groups={k:meshes(k) for k in shells}
    groups['frame']=sum([meshes(n) for n in ('rear-frame','forefoot-frame','rear-fittings','junction-box')],[])
    groups['shin']=[o for o in meshes('lg01_calf') if o.name.startswith('LG-100')]
    parts=dict(zip(['A','B','D','ring','adapter'],[O['FA-220__00'+n] for n in '124']+[O['FA-200__001'],O['FA-201__001']]))
    groups.update({k:[o] for k,o in parts.items()})
    groups['pitch']=groups['ring']+groups['B']
    groups['roll']=groups['adapter']+groups['D']
    motion={k:'rear' for k in groups}
    motion.update(shin='roll',roll='roll',pitch='pitch',B='pitch',D='roll',ring='pitch',adapter='roll')
    hw=meshes('ankle-hardware') if 'ankle-hardware' in C else []
    def top(o):
        while 'seat' in o.keys() and o.get('owner','') in O:o=O[o['owner']]
        return o
    new={}
    for o in hw:
        t=top(o)
        pin={'FA-221__%03d'%i:'pin'+'ABCDEF'[i-1] for i in range(1,7)}
        pin.update({'FA-222__%03d'%i:'pin'+'ABCDEF'[i-1] for i in range(1,7)})
        if t.name in pin:k=pin[t.name]
        else:k={'rear':'hw-rear','ring':'hw-pitch','adapter':'hw-roll','forefoot':'hw-fore'}[o['motion_group']]
        new.setdefault(k,[]).append(o)
    groups.update(new)
    motion.update({'hw-rear':'rear','pinA':'rear','hw-pitch':'pitch','pinB':'pitch','hw-roll':'roll',
                   'pinC':'pitch','pinD':'roll','pinE':'rear','pinF':'forefoot','hw-fore':'forefoot'})
    # Each body has a separate transform. Only 525-527 and their housing hardware at the mating eye
    # may approach the inside of its own fork closer than ten mm.
    for k,n in [('P','pitch'),('R','roll'),('F','forefoot')]:
        for o in meshes(n+'-actuator'):
            side=o['motion_group'].split('_')[-1]
            key=k+side
            label=key+('Eye' if k!='F' and (o.name.startswith(('FA-525','FA-526','FA-527')) or o.get('owner','').startswith('FA-525')) else '')
            groups.setdefault(label,[]).append(o)
            motion[label]=key
    mounts={}
    if 'ankle-mounts' in C:
        for o in meshes('ankle-mounts'):
            label=o['part_id']
            mounts[label]=o
            groups[label]=[o]
            motion[label]={'rear':'rear','ring':'pitch','forefoot':'forefoot'}[o['motion_group']]
    # Roll eyes without the spherical bearing FA-526: its inner ring follows pins C and D, but the
    # rigid model tilts it with the housing (R pin misalignment up to 3.1 base / 7.3 deg rod).
    for k in ('Rbase','Rrod'):
        groups['housing-'+k]=[o for o in groups.get(k+'Eye',[]) if not o.name.startswith('FA-526')]
        motion['housing-'+k]=k
    groups['fixed']=meshes('rear-frame')+meshes('rear-fittings')+meshes('junction-box')
    groups['beam']=[O['FA-106__001']]
    groups['moving']=meshes('forefoot-frame')
    groups['other moving']=[o for o in groups['moving'] if o not in groups['beam']]
    motion['fixed']='rear'
    for k in ['beam','moving','other moving','toe-cap','forefoot-sole']:motion[k]='forefoot'
    surf={k:Surface(v) for k,v in groups.items()}
    def minimum(a,b,req=0,*,travel=False):
        # Cancel common rotations. Prune blocks of samples using the maximum
        # displacement of B's bounding box corners relative to the centre pose.
        ma,mb=motion[a],motion[b]
        active={ma,mb}
        ph=active.intersection(['Pbase','Prod']) or (active.intersection(['rear','forefoot']) and len(active)>1)
        rh=active.intersection(['roll','Rbase','Rrod']) and len(active)>1
        sa,sb=surf[a],surf[b]
        corners=np.array(list(itertools.product(*zip(sb.lo,sb.hi))))
        trans=[];samples=[];bounds=[]
        samples_grid=itertools.product(range(-20,21) if ph else [0],range(-10,11) if rh else [0])
        if travel:
            changes=active.intersection(['forefoot','Fbase','Frod']) and ma!=mb
            samples_grid=range(31) if changes else [0]
        for p in samples_grid:
            m=(toe if travel else states)[p][0]
            t=m[ma].inverted()@m[mb] if ma!=mb else I
            trans.append(t);samples.append(p)
            bounds.append(corners@np.array(t)[:3,:3].T+np.array(t)[:3,3])
        bounds=np.array(bounds)
        lower=np.linalg.norm(np.maximum(0,np.maximum(sa.lo-bounds.max(1),bounds.min(1)-sa.hi)),axis=1)
        # Very distant groups need only the conservative bound. Keep
        # exact minima around any interface and report bounds explicitly.
        if travel and lower.min()>max(req*.001,.1):
            print('PASS',a,b,'>= %.3f mm (boxes)'%(lower.min()*1000),flush=True)
            return lower.min()
        best=10.;at=None
        def visit(ix):
            nonlocal best,at
            ix=ix[lower[ix]<best]
            if not len(ix):return
            j=ix[len(ix)//2]
            delta=np.linalg.norm(bounds[ix]-bounds[j],axis=2).max(1)
            cap=best+delta.max()+1e-6
            d=gap(sa,sb,trans[j],cap)
            if d<best:best,at=d,samples[j]
            if best==0:return
            rest=ix[(delta+best+1e-6>d)&(ix!=j)]
            if len(rest):
                mid=len(rest)//2
                visit(rest[:mid]);visit(rest[mid:])
        visit(np.arange(len(samples)))
        if best<=0 or best*1000<req:bad.append(a+'/'+b)
        print('FAIL' if a+'/'+b in bad else 'PASS',a,b,'%.3f mm'% (best*1000),at,flush=True)
        return best
    minimum('pitch','roll')
    for a in ('pitch','roll','A'):
        minimum('frame',a)
        if a!='roll':minimum('shin',a)
    # Designed flange contact at Z=1.380, probe for crossings with 0.01 mm release.
    if not gap(surf['shin'],surf['roll'],M.Translation((0,0,-.00001)),.001):bad.append('shin seat')
    for k in 'PR':
        for label in [n for n in groups if n.startswith(k)]:
            mate={'PbaseEye':'A','ProdEye':'B','RrodEye':'D'}.get(label)
            for part in parts:minimum(label,part,0 if mate==part else 10)
    for shell in shells:
        for part in ('A','pitch','roll'):minimum(shell,part,25)
    if new:
        cores=['frame','A','pitch','roll','shin']+sorted(new)
        done=set()
        for g in sorted(new):
            for h in cores:
                if h==g or motion[h]==motion[g] or frozenset((g,h)) in done:continue
                done.add(frozenset((g,h)))
                minimum(g,h)
        mates={('PbaseEye','pinA'),('ProdEye','pinB')}
        ball={('RbaseEye','pinC'),('RrodEye','pinD')}
        for k in 'PR':
            for label in [n for n in groups if n.startswith(k) and n[1:4] in ('bas','rod')]:
                for g in sorted(new):
                    if (label,g) not in ball:minimum(label,g,0 if (label,g) in mates else 10)
        minimum('housing-Rbase','pinC')
        minimum('housing-Rrod','pinD')
        for shell in shells:
            for g in sorted(new):minimum(shell,g,25)
    # Stops are tested against the complete casting carrying the tab. A
    # separate limit sample prevents an early minimum hiding a missed stop.
    limits={'FA-230-A':('ring',20,0),'FA-230-B':('ring',-20,0),
            'FA-230-C':('adapter',0,10),'FA-230-D':('adapter',0,-10)}
    for i,k in enumerate(mounts):
        target=None
        if k in limits:
            target,phi,rho=limits[k]
            trans=states[phi,rho][0]
            rel=trans[motion[k]].inverted()@trans[motion[target]]
            d=gap(surf[k],surf[target],rel,.01)
            ok=.0002<=d<=.001 and minimum(k,target)>=d-1e-6
            print('PASS' if ok else 'FAIL',k,'limit',phi,rho,round(d*1000,3),'mm')
            if not ok:bad.append(k+' limit')
        host='ring' if motion[k]=='pitch' else 'frame'
        for h in ['frame','shin',*parts,*new,*list(mounts)[:i]]:
            if h in new and motion[h]==motion[k]:continue
            if h not in (host,target):minimum(k,h,1 if k in limits else 0)
        for h in shells:minimum(k,h,25)
        for h in groups:
            if h.startswith(('Pbase','Prod','Rbase','Rrod')):
                minimum(h,k,0 if (h,k)==('RbaseEye','FA-220-C') else 10)
    # The flange seats are tested by fit_check. Sweep only across the
    # interface between bodies here. At the raised limit the nearest beam
    # triangle must lie on the machined pad (in neutral beam coordinates).
    def travel(a,b,req=0):return minimum(a,b,req,travel=True)
    for k,t in [('FA-230-E',0),('FA-230-F',30)]:
        rel=toe[t][0]['forefoot']
        d=gap(surf[k],surf['beam'],rel,.01)
        best=travel(k,'beam')
        ok=.0002<=d<=.001 and best>=d-1e-6
        if t==30:
            # The nose is wider than the flat. Its corners land beyond
            # the chamfers, so use the contact face centre as a witness.
            pad=False
            local=rel.inverted()@mounts[k].matrix_world
            for face in mounts[k].data.polygons:
                q,_,_,dist=surf['beam'].bvh.find_nearest(local@face.center)
                if dist<=d+1e-6 and abs(q.y-1.440)<1e-5 and .188<=q.x<=.252 and .405<=q.z<=.466:
                    pad=True
                    break
            ok=ok and pad
        print('PASS' if ok else 'FAIL',k,'limit',t,round(d*1000,3),'mm')
        if not ok:bad.append(k+' limit')
        travel(k,'other moving',1)
    e,f='FA-220-E','FA-220-F'
    travel(e,'moving')
    travel(f,'fixed')
    travel('moving','fixed')
    for k in [e,f,'FA-230-E','FA-230-F']:
        z=max((surf[k].v@np.array(m[motion[k]])[2,:3]+m[motion[k]][2][3]).max()
              for m,st in toe.values())
        print('PASS' if z<=.640 else 'FAIL',k,'peak Z',round(z*1000,3),'mm')
        if z>.640:bad.append(k+' height')
        for shell in shells:travel(k,shell,25)
    for k in [*parts,*new,*mounts,'shin']:
        if k in new and motion[k]==motion[f]:continue
        if k!=f:travel(f,k,1 if k.startswith('FA-230') else 0)
    for k,mate in [('Fbase',(e,'pinE')),('Frod',(f,'pinF'))]:
        for h in ['fixed','moving',*parts,*new,*mounts,*shells,'shin',*[g for g in groups if g.startswith(('Pbase','Prod','Rbase','Rrod'))]]:
            travel(k,h,0 if h in mate else (25 if h in shells else 10))
    # 08b Opus hardware across forefoot travel: F's pin set and bolts against everything fixed,
    # the fixed sets (E's pin set, stop and clevis bolts, the ankle hardware) against the forefoot.
    fore=[g for g in new if motion[g]=='forefoot']
    still=[g for g in new if motion[g]!='forefoot']
    for g in fore:
        for h in ['fixed',*parts,*still,*[k for k in mounts if motion[k]!='forefoot'],'shin']:travel(g,h)
        for shell in shells:
            if motion[shell]!='forefoot':travel(g,shell,25)
    for g in still:
        travel(g,'moving')
        for shell in shells:
            if motion[shell]=='forefoot':travel(g,shell,25)
    print(len(toe),'forefoot poses')
    print(len(grid),'poses; failures',bad,flush=True)
    if bad:raise RuntimeError('ankle limits')
if __name__=='__main__':main()
