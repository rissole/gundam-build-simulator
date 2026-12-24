def connected(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 left=set(bm.verts);sizes=[]
 while left:
  stack=[left.pop()];n=0;start=tuple(stack[0].co)
  while stack:
   v=stack.pop();n+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in left:left.remove(w);stack.append(w)
  sizes.append(n);print(n,start)
 bm.free();print('shells',sizes);assert len(sizes)==1
connected(s)
