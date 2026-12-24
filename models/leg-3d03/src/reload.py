source=open('models/leg-3d03/src/base.py').read()
exec(source[:source.index('bpy.ops.wm.read_factory')])
spar=b.collections['spar'];fit=b.collections['fittings']
exec(source[source.index('def raw'):])
s=b.objects['LG-120-L__001']
exec(open(D+'/src/measure.py').read().split('check(s,holes')[0])
exec(open(D+'/src/connected.py').read())
