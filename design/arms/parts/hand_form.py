"""Run python3 -B design/arms/parts/hand_form.py from the root."""
from pathlib import Path
import sys, os


def blocks(bends, angles, dark, material, transform, study):
    import bpy
    import finger, thumb
    ivory = material('Ivory', (.73,.63,.52), .45, .15)
    amber = material('Amber', (.84,.32,.03), .4, .25)
    objects = []

    def block(x,y,t,w,h,l,edge,mat=dark,move=finger.STILL):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x/1000,y/1000,-t/1000))
        obj = bpy.context.object
        obj.dimensions = w/1000,h/1000,l/1000
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        facet = obj.modifiers.new('Facet','BEVEL')
        facet.width = edge/1000
        facet.segments = 1
        obj.data.materials.append(mat)
        obj.matrix_world = transform(*move) @ obj.matrix_world
        objects.append(obj)

    block(40,0,6150,850,1130,700,155)
    block(224,487,6190,402,215,500,94)
    block(535,0,6120,170,1240,640,42,ivory)
    block(535,0,6530,178,1240,180,36,amber)
    for i,row in enumerate(finger.ROW):
        at = finger.sub(abs(row)>.3,row).at_
        moves = finger.pose(at,bends[i] if len(bends)==4 else bends)
        for j,(a,b) in enumerate(zip(at, [*at[1:],at[2]+finger.L3])):
            mid = 6600+500*(a+b)
            length = (b-a)*1000
            w = 274
            block(60,row*1000,mid-22,274,w,length+44,79 if j==2 else 51,dark,moves[j+1])
            block(60,row*1000,6600+1000*a,338,w,338,99,dark,moves[j+1])
            if j < 2:
                block(224,row*1000,mid,78,236,length-88,30,ivory,moves[j+1])
    root,first,tip = thumb.pose(angles)[1:]
    def barrel(move,sections):
        vertices, faces = [], []
        for t,w,h in sections:
            j = len(vertices)
            for x,y in ((-1,-.5),(-.5,-1),(.5,-1),(1,-.5),(1,.5),(.5,1),(-.5,1),(-1,.5)):
                vertices.append(((-40+w*x)/1000,(730+h*y)/1000,-t/1000))
            if j:
                for i in range(8):
                    k = (i+1)%8
                    faces.append((j+i,j+k,j+k-8,j+i-8))
        mesh = bpy.data.meshes.new('Facet')
        mesh.from_pydata(vertices,[],faces+[list(range(8)),list(reversed(range(j,j+8)))])
        obj = bpy.data.objects.new('Barrel',mesh)
        bpy.context.scene.collection.objects.link(obj)
        mesh.materials.append(dark)
        obj.matrix_world = transform(*move)
        objects.append(obj)
    barrel(root,[(5882,127,113),(6030,180,175),(6160,180,189),(6326,131,122)])
    block(-40,730,6240,301,342,290,98,dark,root)
    barrel(first,[(6331,140,151),(6400,168,181),(6530,168,181),(6599,136,148)])
    block(-40,898,6460,224,32,262,14,ivory,first)
    block(-40,730,6700,286,303,278,99,dark,tip)
    barrel(tip,[(6690,140,135),(6780,155,165),(6900,142,150),(6978,89,113)])
    block(-40,885,6840,178,36,140,16,ivory,tip)
    return objects


if __name__ == '__main__':
    sys.path.insert(0,'models/arms/src')
    import hand_compare
    work = Path(os.environ['SWARM_SCRATCH'])/'AM30'
    work.mkdir(parents=True,exist_ok=True)
    hand_compare.render(work,form=True)
    hand_compare.sheet(work,Path(__file__).with_name('hand-form.jpg'))
