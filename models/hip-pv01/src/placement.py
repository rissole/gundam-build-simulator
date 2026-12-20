"""Neutral cartridge frames. Columns map local Blender XYZ to robot XYZ."""
from mathutils import Matrix,Vector
def frames():
 for hand,s in [('L',-1),('R',1)]:
  for label,x,y,u,v,f in [('outer',780,0,339,339,1),('inner',-390,675,-464,124,1),('rear',-390,-675,124,-464,-1)]:
   A=Vector((s*x,y,-600))*.001
   B=Vector((s*u,v,-1800))*.001
   z=(A-B).normalized()
   x=Vector((0,f,0)).cross(z).normalized()
   y=z.cross(x)
   yield hand+'-'+label,A,B,Matrix([x,y,z]).transposed(),f
