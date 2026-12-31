extends "res://tests/kit/stage_section.gd"
## The parts trolley's model (models/parts-trolley) in the game: what moves has its own
## node, nothing of it stands outside the room its solids and its turns were checked with,
## parts lie on its decks and arms with no gap, its casters trail and roll as it is
## pushed, and it stays in its budget. Read from its drawn triangles, not by eye.
const SURFACES := 17
const TRIANGLES := 14000
## Parts touch what they lie on to within this (metres).
const TOUCH := .001
var trolley: Node
var kinds: Array=[]

func run() -> void:
	if await start("foot"):
		trolley=game.equipment.get_equipment("parts_trolley")
		budget();inside();load_lies();rack();casters();lamps()
	var passed: bool=checks.all(func(c):return c.passed)
	print("PARTS_TROLLEY_LOOK ","PASS " if passed else "FAIL ",checks.size()," checks")
	if is_instance_valid(game):game.free()
	quit(0 if passed else 1)

func drawn() -> Array:return trolley.body.find_children("*","MeshInstance3D",true,false)

## A drawn node's triangle corners in the trolley's own frame.
func faces(node: MeshInstance3D) -> PackedVector3Array:
	return (trolley.global_transform.affine_inverse()*node.global_transform)*node.mesh.get_faces()

func budget() -> void:
	var surfaces: int=drawn().reduce(func(sum,node):return sum+node.mesh.get_surface_count(),0)
	var triangles: int=drawn().reduce(func(sum,node):return sum+node.mesh.get_faces().size()/3,0)
	print("TROLLEY_DRAWS ",surfaces," triangles ",triangles," shadows ",drawn().filter(func(node):return node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF).size())
	expect(surfaces<=SURFACES and triangles<=TRIANGLES,"%d surfaces and %d triangles"%[surfaces,triangles])
	expect(drawn().all(func(node):return node.mesh is ArrayMesh),"nothing of the plain boxes is left")

## Over its plan at rest, and with every caster turned all the way round.
func inside() -> void:
	var out:=Vector2.ZERO;var top:=0.0
	for node in drawn():
		if str(node.name).begins_with("Swivel") or str(node.name).begins_with("Wheel"):continue
		for at in faces(node):out=out.max(Vector2(absf(at.x),absf(at.z)));top=maxf(top,at.y)
	expect(out.x<=trolley.HALF.x+.001 and out.y<=trolley.HALF.y+.001 and top<1.225,"the frame stays over its solid plan: %s, %.3f high"%[out,top])
	var reach:=Vector2.ZERO;var high:=0.0;var low:=1.0;var met: Array=[]
	var lowest: float=trolley.RACK_LOW-trolley.ARM_PIN
	for caster in trolley.casters:
		var was: float=caster.swivel.rotation.y
		for step in 36:
			caster.swivel.rotation.y=step*PI/18
			for node in [caster.swivel,caster.wheel]:
				for at in faces(node):reach=reach.max(Vector2(absf(at.x),absf(at.z)));high=maxf(high,at.y);low=minf(low,at.y);if at.y>lowest and at.z>trolley.RACK_Z-.04:met.append([caster.swivel.name,at])
		caster.swivel.rotation.y=was
	print("TROLLEY_CASTERS reach ",reach," to y ",high)
	expect(met.is_empty(),"turning, no caster meets the rack's lowest arms: %s"%str(met.slice(0,3)))
	expect(reach.x<=trolley.HALF.x+.012 and reach.y<=trolley.HALF.y and high<.26 and absf(low)<.001,"turning, a caster stays under it: %s, y %.3f to %.3f"%[reach,low,high])

## Every kind that goes on it, at both corners of a deck or on the first arms: its lowest
## point meets what it lies on, and nothing of the frame stands in the room they take.
func load_lies() -> void:
	var frame: PackedVector3Array=faces(trolley.body.get_node("Body"))
	var bearing:={"low":deck(frame,"low"),"top":deck(frame,"top"),"rack":arms()}
	var gaps: Dictionary={};var seen:={"top":0,"low":0,"rack":0};var room: Dictionary={}
	for kind in game.model.definitions.parts:
		if game.model.definitions.parts[kind].carry_class not in ["hand","two_hand"] or not game.type_sources.has(kind):continue
		for at in ["low","top","rack"]:
			if trolley.attitude(kind,at).is_empty() or at=="rack" and trolley.free_hole(kind)<0:continue
			seen[at]+=1
			var last: Vector2i=trolley.CELLS-trolley.attitude(kind,at).cells
			for cell in ([[0,0]] if at=="rack" else [[0,0],[last.x,last.y]]):
				var box: AABB=trolley._box_of({"at":at,"cell":cell,"kind":kind,"uids":["x"]})
				for level in bearing[at]:
					if absf(box.position.y-level)>TOUCH:gaps[kind+" "+at]=box.position.y-level
				room[at]=box.merge(room.get(at,box))
	print("TROLLEY_LIES ",seen," on ",bearing," in ",room)
	expect(seen.values().all(func(n):return n>3) and gaps.is_empty(),"parts lie on it, neither above nor in it %s: %s"%[seen,gaps])
	for at in room:
		var taken: AABB=room[at].grow(-.002);var through: Array=[]
		for i in range(0,frame.size(),3):
			var tri:=AABB(frame[i],Vector3.ZERO).expand(frame[i+1]).expand(frame[i+2])
			if tri.intersects(taken) and crosses(taken,frame[i],frame[i+1],frame[i+2]):through.append(frame[i])
		expect(through.is_empty(),"nothing of its frame stands where parts lie on the %s: %s"%[at,through.slice(0,3)])

## Every long kind on the rack, alone and then as many of it as go: each lies on its own
## arms, and no arms that show, its own or idle ones, stand in it or in each other. The
## packing lets the next part up sit FIT closer than its arms are thick.
func rack() -> void:
	var wrong: Dictionary={};var loads:=0;var idle:=0
	for kind in game.model.definitions.parts:
		if game.model.definitions.parts[kind].carry_class not in ["hand","two_hand"] or not game.type_sources.has(kind) or not trolley.is_long(kind):continue
		trolley.cargo=[]
		while trolley.free_hole(kind)>=0:
			trolley.cargo.append({"at":"rack","cell":[trolley.free_hole(kind),0],"kind":kind,"uids":["x"]});trolley._solidify();loads+=1
			var shown: Array=trolley._arms.filter(func(pair):return pair.visible)
			idle+=shown.size()-trolley.cargo.size()
			for i in trolley.cargo.size():
				if not trolley._arms[i].visible or absf(trolley._arms[i].position.y-trolley._box_of(trolley.cargo[i]).position.y)>TOUCH:wrong["%s: number %d is off its arms"%[kind,i+1]]=true
			for pair in shown:
				var mesh: PackedVector3Array=faces(pair)
				for entry in trolley.cargo:
					var part: AABB=within(trolley._box_of(entry));part.size.y-=minf(trolley.FIT,part.size.y/4)
					for i in range(0,mesh.size(),3):
						if crosses(part,mesh[i],mesh[i+1],mesh[i+2]):wrong["%s in %s"%[pair.name,kind]]=true;break
				for other in shown:
					if other!=pair and absf(other.position.y-pair.position.y)<trolley.ARM_THICK:wrong["%s in %s under %s"%[pair.name,other.name,kind]]=true
	trolley.cargo=[];trolley._sync()
	print("TROLLEY_RACK_LOADS ",loads," idle pairs left showing ",idle)
	expect(loads>30 and wrong.is_empty(),"long parts lie on their arms and no arm stands in them: %s"%str(wrong.keys().slice(0,8)))
	expect(trolley._arms.all(func(pair):return pair.visible),"unloaded, all its arms are there")

## The lowest and highest of a deck's face, looked down on all over its cells.
func deck(frame: PackedVector3Array, at: String) -> Array:
	var level: float=trolley.DECKS[at].y;var least:=INF;var most:=-INF
	var near: Array=range(0,frame.size(),3).filter(func(i):return range(3).any(func(k):return absf(frame[i+k].y-level)<.05))
	for x in range(-11,12,2):
		for z in range(-5,6,2):
			var top:=-INF;var from:=Vector3(x*trolley.CELL,level+.04,trolley.DECK_Z+z*trolley.CELL)
			for i in near:
				var hit: Variant=Geometry3D.ray_intersects_triangle(from,Vector3.DOWN,frame[i],frame[i+1],frame[i+2])
				if hit!=null:top=maxf(top,hit.y)
			least=minf(least,top);most=maxf(most,top)
	return [least,most]

## The upper face of the first pair of arms, one and the other, at the lowest hole.
func arms() -> Array:
	trolley.cargo=[];trolley._solidify()
	var sides:=[-INF,-INF]
	for at in faces(trolley._arms[0]):
		if at.z>trolley.RACK_Z+.05:sides[int(at.x>0)]=maxf(sides[int(at.x>0)],at.y)
	return sides

## A box 2 mm in from every side, or a quarter of the way where it is thinner than that leaves room for.
func within(box: AABB) -> AABB:
	var off:=(box.size/4).min(Vector3.ONE*.002)
	return AABB(box.position+off,box.size-off*2)

func crosses(room: AABB, a: Vector3, b: Vector3, c: Vector3) -> bool:
	if [a,b,c].any(func(at):return room.has_point(at)) or [[a,b],[b,c],[c,a]].any(func(edge):return room.intersects_segment(edge[0],edge[1])!=null):return true
	for i in 4:
		var corner:=room.position+room.size*Vector3(i&1,0,i>>1)
		if Geometry3D.segment_intersects_triangle(corner,corner+Vector3(0,room.size.y,0),a,b,c)!=null:return true
	return false

## The way a caster's wheel is taken, in the trolley's own frame, by which way it lies.
func heading(caster: Dictionary) -> Vector3:return caster.swivel.basis*Vector3.RIGHT

## Rolled through the push's own move: `count` ticks of `go` metres along and `turn` radians.
func rolled(count: int, go: float, turn: float) -> void:
	for tick in count:trolley._try(trolley.global_transform,go,0.0,turn,trolley._ignored(),0.0)

func casters() -> void:
	trolley._stand(Transform3D(Basis(Vector3.UP,.4),Vector3(6.0,0,1.3)))
	var rest: Array=trolley.casters.map(func(caster):return caster.swivel.basis)
	expect(range(4).all(func(i):return trolley.casters[i].swivel.basis.is_equal_approx(rest[i])),"stood elsewhere, its casters lie as they were")
	rolled(10,-.03,0.0)
	expect(trolley.casters.all(func(caster):return heading(caster).dot(Vector3.LEFT)>.99),"pushed the other way, every caster swings round to trail: %s"%str(trolley.casters.map(heading)))
	var before: Array=trolley.casters.map(func(caster):return caster.wheel.rotation.z)
	var from: Vector3=trolley.global_position
	rolled(4,-.03,0.0)
	var gone: float=from.distance_to(trolley.global_position)
	expect(gone>.11 and range(4).all(func(i):return absf(wrapf(before[i]-trolley.casters[i].wheel.rotation.z-gone/.07,-PI,PI))<.01),"each wheel rolls the %.2f m it is taken"%gone)
	rolled(40,0.0,.03)
	expect(trolley.casters.all(func(caster):
		var at: Vector3=caster.swivel.position
		return heading(caster).dot(Vector3.UP.cross(Vector3(at.x,0,at.z)).normalized())>.98),"turned on the spot, they trail round it: %s"%str(trolley.casters.map(heading)))
	trolley._stand(Transform3D(Basis.IDENTITY,trolley.HOME))

func lamps() -> void:
	trolley.set_ready_lamp(true)
	expect(trolley.lamps.size()==2 and trolley.lamps.all(func(lamp):return lamp.visible and lamp.material_override.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED),"both lenses light")
	trolley.set_ready_lamp(false)
	expect(trolley.lamps.all(func(lamp):return not lamp.visible) and trolley.bars.values().all(func(bar):return bar.visible),"and go out, their housings left on the bars")
