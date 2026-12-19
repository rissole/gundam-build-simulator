"""Check the actual binary stream, including all routed and repeated parts."""
import csv, json, struct
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'output'
blob=(folder/'kit-board.glb').read_bytes()
magic,version,length,size,kind=struct.unpack_from('<4s4I',blob)
assert (magic,version,length,kind)==(b'glTF',2,len(blob),0x4e4f534a)
d=json.loads(blob[20:20+size])
base=28+size
primitives=triangles=0
extents=[[1.,0.] for _ in range(4)]
for n in d['nodes']:
    if 'mesh' not in n: continue
    for p in d['meshes'][n['mesh']]['primitives']:
        primitives+=1
        assert p.get('mode',4)==4
        triangles+=d['accessors'][p['indices']]['count']//3
        a={k:d['accessors'][p['attributes'][k]] for k in ('POSITION','NORMAL','TEXCOORD_0','COLOR_0')}
        assert len({s['count'] for s in a.values()})==1
        mask=a['COLOR_0']
        assert mask['type']=='VEC4'
        fmt,maxval={5123:('<4H',65535),5121:('<4B',255),5126:('<4f',1)}[mask['componentType']]
        assert maxval==1 or mask['normalized']
        view=d['bufferViews'][mask['bufferView']]
        pos=base+view.get('byteOffset',0)+mask.get('byteOffset',0)
        step=view.get('byteStride',struct.calcsize(fmt))
        for i in range(mask['count']):
            rgba=struct.unpack_from(fmt,blob,pos+i*step)
            for span,value in zip(extents,rgba):
                x=value/maxval
                assert 0<=x<=1
                span[0]=min(span[0],x)
                span[1]=max(span[1],x)
assert all(hi>lo for lo,hi in extents[:3]) and extents[3]==[1,1]
items=list(csv.DictReader((folder/'kit-manifest.csv').open()))
assert len(items)==len({r['item'] for r in items})==34
assert {m['name'] for m in d['materials']}=={k for r in items for k in r['materials'].split()}
print(len(items),'assets,',sum(int(r['triangles']) for r in items),'triangles with nested items counted again')
print(triangles,'board triangles,',primitives,'primitives. Mask ranges',extents)
