extends "res://tests/floor_hoist_stops_input_test.gd"
## A part swung onto a low edge from the floor hoist, by real input: a crate .3, .6 and .9 high,
## and the mobile platform's deck. The part comes down on top or stops at the side, never inside;
## W into the edge says why it stops; both S and the pump take it off again. It can't be
## stood on what could roll away with it. Supplied: the crate, the machines' places, the part on
## the hook and its first swing.
const EDGE:=9.7
var top:=0.0
## The deepest any of the block has been in the edge, upright and as drawn.
var sunk:=0.0

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST_EDGE");return
	hoist=game.equipment.get_equipment("floor_hoist");uid="CH-222__001"
	await frames(5)
	var body:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();body.add_child(shape)
	body.set_meta("player_name","crate");game.add_child(body)
	for high in [.3,.6,.9]:
		shape.shape.size=Vector3(1.6,high,1.6);body.global_position=Vector3(-4.2,high/2,EDGE-.8)
		await over("crate",high)
	body.free()
	await on_wheels()
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_EDGE")

func watch() -> void:
	super()
	if hoist.load_uid.is_empty() or hoist.seated:return
	for at in [hoist._hang(),hoist.bodies[uid].global_transform]:sunk=maxf(sunk,inside(at))

func inside(at: Transform3D) -> float:
	var box: AABB=hoist._box(uid);var there:=AABB(Vector3(-4.8,0,EDGE-1.6),Vector3(1.2,top,1.6));var deep:=0.0
	for i in 5:
		for j in 5:
			for k in 5:
				var p: Vector3=at*(box.position+box.size*Vector3(i,j,k)/4)
				if there.has_point(p):deep=maxf(deep,minf(there.end.y-p.y,there.end.z-p.z))
	return deep

func bottom() -> float:return hoist._bob.y+hoist._box(uid).position.y

## The block hanging `under` the edge's height and just before it, swinging at it.
func swung(under: float, away := .03) -> void:
	hoist.load_uid="";game.model.set_item_location(uid,"floor")
	var z: float=EDGE+away-hoist._box(uid).position.z
	hang(Vector3(-4.2,0,z));hoist._stand(Transform3D(Basis.IDENTITY,Vector3(-4.2,0,z+1.55)))
	hoist.height=top-under-hoist._box(uid).position.y+hoist._reach(uid);hoist._pose()
	hoist._bob=hoist.hook()+Vector3.DOWN*hoist._reach(uid);hoist._drift=Vector2.ZERO;hoist._swung_at=hoist.global_transform
	await frames(2);said.clear()

func over(what: String, high: float) -> void:
	top=high;sunk=0.0
	for way in ["back","up"]:
		await swung(.03)
		var called:="%.2f m high %s: "%[high,what]
		var seen:=[false,false]
		await push(KEY_W,func():
			# The first swing, once the bar is in hand.
			if not seen[0]:seen[0]=true;hoist._drift=Vector2(0,-1.3)
			return not said.is_empty(),220)
		await ticks(120)
		expect(sunk<.0015,called+"the block never stands in it: %.1f mm"%(sunk*1000))
		expect(said==["Roll the floor hoist clear of the %s."%what],called+"W says why it stops: "+str(said))
		said.clear();var from: Vector3=hoist.global_position
		if way=="back":
			await push(KEY_S,func():return hoist.global_position.distance_to(from)>.6,240);await ticks(60)
			expect(hoist.global_position.distance_to(from)>.55 and hoist._bob.z+hoist._box(uid).position.z>EDGE+.2,called+"S draws it off: %.2f m"%hoist.global_position.distance_to(from))
		else:
			await pump(func():return bottom()>high+.05,6)
			expect(bottom()>high+.05,called+"the pump lifts it off: %.3f m over"%(bottom()-high))
		expect(sunk<.0015,called+"and it touched nothing: %.1f mm"%(sunk*1000))

## The platform before the hoist, its open end to it, then the trolley: neither takes the block. The floor beside it does.
func on_wheels() -> void:
	var platform: Node3D=game.equipment.get_equipment("mobile_platform")
	platform.apply(platform.capture().merged({"position":[-4.2,0,EDGE-1.1],"yaw":0.0},true));await frames(3)
	await over("mobile platform",platform.height)
	await not_on("mobile platform",Vector3(-4.2,0,EDGE-.4),platform.height)
	platform.apply(platform.capture().merged({"position":[-4.2,0,EDGE-6]},true))
	var trolley: Node3D=game.equipment.get_equipment("parts_trolley");var home: Transform3D=trolley.global_transform
	trolley._stand(Transform3D(Basis(Vector3.UP,PI/2),Vector3(-4.2,0,EDGE-.4)));await frames(3)
	var hit: Dictionary=hoist._ray(Vector3(-4.2,2,EDGE-.4),Vector3(-4.2,0,EDGE-.4))
	await not_on("parts trolley",Vector3(-4.2,0,EDGE-.4),hit.position.y)
	trolley._stand(home)

func not_on(what: String, at: Vector3, high: float) -> void:
	hoist.load_uid="";game.model.set_item_location(uid,"floor");top=high;sunk=0.0
	hang(at);hoist._stand(Transform3D(Basis.IDENTITY,at+Vector3(0,0,1.55)));hoist._swung_at=hoist.global_transform
	hoist.height=high+.12-hoist._box(uid).position.y+hoist._reach(uid);hoist._pose();hoist._bob=hoist.hook()+Vector3.DOWN*hoist._reach(uid)
	await frames(3);said.clear()
	expect(hoist._mark.visible and hoist._mark.get_child(0).material_override==hoist._glow.far,"the mark on the %s is amber"%what)
	await let_down(func():return hoist.seated or not said.is_empty(),400)
	expect(not hoist.seated and absf(bottom()-high)<.006,"let down on the %s, it hangs %.1f mm over it"%[what,(bottom()-high)*1000])
	expect(said==["Roll the shoulder block off the %s."%what] and told(said[0]),"and it says why: "+str(said))
	await frames(4);var lit: Array=game.manual_control_guidance._lit_entries({})
	expect(lit.size()==1 and lit[0].action=="push" and lit[0].controller==hoist,"the push bar glows: "+str(lit.map(func(entry):return entry.action)))
	said.clear();var from: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(from)>1.2,400);await ticks(150)
	expect(sunk<.0015 and hoist._bob.z>at.z+1.0,"rolled off, it touched nothing: %.1f mm"%(sunk*1000))
	expect(hoist._mark.get_child(0).material_override==hoist._glow.ready,"over the floor the mark is green")
	await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(bottom())<.003,"and there it stands")
