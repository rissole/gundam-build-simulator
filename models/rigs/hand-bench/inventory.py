"""Run python3 -B inventory.py to refresh the table from the exported assets."""
import json
import struct
from pathlib import Path

here = Path(__file__).resolve().parent
contracts = {}
for file in here.glob("spec*.json"):
    for name,d in json.loads(file.read_text()).items():
        if isinstance(d,dict) and "limits" in d:
            contracts[name] = d["limits"]

motion = {
    "hand_bench_rails":"Fixed on floor. Grooves at ±0.805, sockets at f 4.85 and 7.15.",
    "kneeling_mat":"Fixed at (1.40, 3.70, 0) for either hand.",
    "hand_bench":"Start at f offset 2.30. Hold bail, release brake and latch, roll to 0, release. Reverse at 434. Unlock bridge only for thumb transfer.",
    "hand_bench_covers":"Plain preview only. Replace all three plates with slots before fitting the holders.",
    "hand_bench_slots":"Fixed on Bench. Keep the openings above the pins and spider clear.",
    "hand_bench_under":"Fixed frame on Bench. Raise shoes, pins and blocks, yield under load, slide to seat. Lower before returning. Spider lifts AR-623 then sinks onto the stop.",
    "hand_bench_side_arm":"Both sides included. On Bench, lower from 2.255, extend, close, support through fastening, open, retract and return high.",
    "hand_bench_front_post":"On Bench. Start at x ±0.06, clamp rail then support blocks. Withdraw before shifting to ±0.68 after palm 10.",
    "hand_bench_finger_post":"On Bench. Work at ∓0.30. Upright until front post clears. Feed four rows then park upright at ±0.62.",
    "hand_bench_lifting_head":"Leg_Clamp on Bench. Head_Base on Bridge. Lower, hang, lift, travel, seat, release, rise, return, reset.",
}

def row(name):
    raw = (here/"output"/(name+".glb")).read_bytes()
    j = json.loads(raw[20:20+struct.unpack_from("<I",raw,12)[0]])
    for m in j["materials"]:
        expected = {"yellow":("f6ad22",.05,.4),"slate":("58666b",.2,.5),"steel":("b3b9bf",.8,.32)}
        if m["name"] in expected:
            hx,metal,rough = expected[m["name"]]
            p = m["pbrMetallicRoughness"]
            rgb = [(int(hx[i:i+2],16)/255)**2.2 for i in (0,2,4)]
            assert max(abs(x-y) for x,y in zip(rgb+[metal,rough],p["baseColorFactor"][:3]+[p["metallicFactor"],p["roughnessFactor"]]))<1e-6
    points,nodes = [],[]
    triangles = surfaces = 0
    def visit(i,parent):
        nonlocal triangles,surfaces
        n = j["nodes"][i]
        assert not {"scale","matrix","rotation"}.intersection(n)
        t = n.get("translation",(0,0,0))
        pivot = tuple(round(v,6) or 0 for v in (t[0],-t[2],t[1]))
        nodes.append('`'+n['name']+'`'+(' '+str(pivot) if any(pivot) else ''))
        pos = tuple(x+y for x,y in zip(t,parent))
        if "mesh" in n:
            for p in j["meshes"][n["mesh"]]["primitives"]:
                surfaces += 1
                triangles += j["accessors"][p["indices"]]["count"]//3
                bounds = j["accessors"][p["attributes"]["POSITION"]]
                for k in ("min","max"):
                    points.append(tuple(x+y for x,y in zip(pos,bounds[k])))
        for c in n.get("children",[]):
            visit(c,pos)
    for i in j["scenes"][j.get("scene",0)]["nodes"]:
        visit(i,(0,0,0))
    size = [round(1000*(max(v)-min(v))) for v in zip(*points)]
    lo,hi,kb = contracts[name]
    assert lo<=triangles<=hi and len(raw)<=kb*1024
    return (f"| `{name}.glb` | {size[0]} × {size[2]} × {size[1]} | {triangles:,} / {len(raw):,} / {surfaces} "
            f"| {lo:,}–{hi:,} / {kb:,} | {'<br>'.join(nodes)} | {motion[name]} |")

assert set(motion)==set(contracts)=={p.stem for p in (here/'output').glob('*.glb')}
doc = here/'integration.md'
before,after = doc.read_text().split('<!-- exports -->')
doc.write_text(before+'<!-- exports -->\n'+'\n'.join(map(row,motion))+'\n\n## Motion'+after.split('## Motion')[1])
