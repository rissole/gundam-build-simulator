"""Headless orthographic studio views of the waist and workshop primitives."""
import bpy
from mathutils import Vector


def studio():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 7
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.world = bpy.data.worlds.new('softbox')
    scene.world.color = (.43,.49,.56)
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    for xyz,power,size,color in [((3,2,5),660,4,(1,.87,.72)),((-4,1,2),390,3,(.8,.9,1)),
                                 ((1,-3,3),880,3,(1,.96,.87))]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.color = color
        lamp.data.shape = 'DISK'
        lamp.data.size = size
        lamp.rotation_euler = (-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    return scene


def sheets(env):
    from mathutils import Matrix
    import subprocess
    out = env['OUT']
    scene = studio()
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    cam = scene.camera
    cam.location = (0,0,15)
    cam.rotation_euler = (0,0,0)
    original = {k:[o] if o.type=='MESH' else list(o.children) for k,o in env['models'].items() if not k.startswith('liner')}
    old = {}
    for uid in original:
        _, p = env['source'](uid)
        for block in env['game']['sources'][uid]['primitives']:
            x,z,y = block['center']
            centre = p+Vector((x,-y,z))*1000
            if block['shape']=='box':
                x,z,y = block['size']
                env['box'](centre,(1000*x,1000*y,1000*z),'Steel')
            else:
                env['drum'](centre,block['outer']*1000,block['length']*1000,'Steel',
                            block['inner']*1000,0,32,env['X'] if block['axis']=='x' else env['Z'])
        old[uid] = list(env['pieces'])
        env['pieces'].clear()
        for obj in old[uid]:
            obj.data.transform(Matrix.Scale(.001,4))
    for obj in scene.objects:
        if obj.type=='MESH':
            obj.hide_render = True
    bpy.context.view_layer.update()
    copies = []
    labels = []
    def tile(group,rect,view=(3,5,3),exploded=False,fixed=None):
        basis = Vector(view).to_track_quat('Z','Y').to_matrix().transposed().to_4x4()
        items = []
        pts = []
        for uid,obs in group.items():
            frame, pos = env['source'](uid)
            move = Vector((0,0,0))
            if exploded:
                move.z = {'pelvis':-.62,'hip_yaw':0,'hip_lean':.66}[frame]
                if uid.startswith('PV-3') and uid[4:6] in ('11','12','13'):
                    move.x = (.42 if uid.startswith('PV-311') else .78)*(1 if pos.x>0 else -1)
                if uid.startswith(('PV-301','PV-302','PV-303','PV-330','PV-P4','PV-404')):
                    move += Vector((pos.x,pos.y,0)).normalized()*.46
                if uid.startswith('PV-321'):
                    move.z += .17
            for o in obs:
                if len(group)>1 and o.name.endswith('shoes'):
                    continue
                m = basis @ Matrix.Translation(move) @ o.matrix_world
                pts.extend(m@v.co for v in o.data.vertices)
                items.append((o,m))
        lo,hi = [Vector(op(x) for x in zip(*pts)) for op in (min,max)]
        x,y,w,h = rect
        scale = fixed or .91*min(w/(hi.x-lo.x),h/(hi.y-lo.y))
        origin = Vector((x+w/2-800,HEIGHT/2-y-h/2,0))-scale*(lo+hi)/2
        for obj,m in items:
            child = bpy.data.objects.new('view',obj.data)
            scene.collection.objects.link(child)
            child.matrix_world = Matrix.Translation(origin*.002) @ Matrix.Scale(.002*scale,4) @ m
            copies.append(child)

    def save(name,title):
        cam.data.ortho_scale = 3.2
        scene.render.resolution_x = 1600
        scene.render.resolution_y = HEIGHT
        tmp = out/'layout.png'
        scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        args = ['magick',str(tmp),'-background','#e6eaed','-alpha','remove','-alpha','off',
                '-font','/System/Library/Fonts/Menlo.ttc','-fill','#172739',
                '-draw','rectangle 0,0 1600,62','-pointsize','25','-fill','white','-annotate','+28+40',title,
                '-fill','#172739','-pointsize','19']
        for x,y,label in labels:
            args += ['-annotate',f'+{x}+{y}',label]
        subprocess.run(args+['-strip','-quality','94',str(out/(name+'.jpg'))],check=True)
        tmp.unlink()
        labels.clear()
        for o in copies:
            bpy.data.objects.remove(o,do_unlink=True)
        copies.clear()
    HEIGHT = 1580
    names = {'300':'Bearing','310':'Yoke','320':'Cradle','301':'Pinion drive','302':'Yaw stop',
             '303':'Yaw lock','311':'Bearing','312':'Cap','313':'Index pin','314':'Lean stop',
             '321':'Chest key','330':'Cartridge','P40120':'Eye pin','403':'Cassette','404':'Couplings'}
    ids = [uid for number in names for uid in sorted(original) if uid.startswith('PV-'+number+'__')]
    for i,uid in enumerate(ids):
        number = uid[3:].split('__')[0]
        if i<3:
            x,y,w,h = i*533,74,530,292
        else:
            col,row = (i-3)%6,(i-3)//6
            x,y,w,h = 266*col,408+290*row,265,238
        s = -1 if uid.endswith('001') else 1
        view = (6*s,3,2) if number in ('404','311','312','330') else (3,5,3)
        if number=='330':
            view = (3,5,1)
        if number=='301':
            view = (-3,5,-2)
        if number=='320':
            view = (3,5,-2)
        tile({uid:original[uid]},(x,y,w,h),view)
        labels.append((x+15,y+h+22,'PV-'+number+'  '+names[number]))
    save('parts','PV-01    /    WAIST     +     27 WORKSHOP ITEMS                          INDIVIDUAL SCALES')
    HEIGHT = 990
    tile(original,(0,82,800,845),(3,5,2))
    tile(original,(800,82,800,845),(3,5,2),True)
    labels.extend([(32,957,'01   ASSEMBLED'),(832,957,'02   EXPLODED')])
    save('stack','PV-01    /    WAIST     +     NEUTRAL POSE                               HARDWARE OMITTED')
    HEIGHT = 1190
    for j,num in enumerate(('300','310','320')):
        uid = 'PV-'+num+'__001'
        for i,group in enumerate((old,original)):
            tile({uid:group[uid]},(800*i,76+j*372,800,354),(3,5,3),fixed=[292,280,267][j])
        labels.append((22,110+j*372,'PV-'+num))
    save('compare','PV-01    /    WORKSHOP BOXES                         PV-01    /    WAIST MODELS')
