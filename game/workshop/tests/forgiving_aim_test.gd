extends "res://tests/connection_discovery_test.gd"
## Rough aim is enough with the right part in hand (playtest 2026-12-29), by exact angles on a small
## plate and through the desktop input: near misses fit alike near and far, the nearer of two holes
## wins, and the wrong hole, a control, a dropped part and a hidden hole keep what is theirs.
const HOLES = {"left":["bolt",-.30],"right":["bolt",-.20],"nut":["nut",-.45],"end":["bolt",.55]}
const SIZES = {"bolt":Vector3(.025,.025,.025),"nut":Vector3(.03,.03,.03),"bar":Vector3(1.4,.05,.05),"cube":Vector3(.12,.12,.12)}
var game: ConnectionFixture
var frame: WorkshopPart
var ready_control := ReadyControl.new()

func setup() -> void:
	game = ConnectionFixture.new();root.add_child(game);game.equipment = ConnectionEquipment.new()
	var parts := {"bar":{"family":"bar","title":"Bar","carry_class":"hand"},"cube":{"family":"cube","title":"Cube","carry_class":"hand"}}
	for kind in ["bolt","nut"]:parts[kind] = {"family":kind,"title":kind.capitalize(),"carry_class":"pocket"}
	var slots := {"bar":{"accepts":"bar","pose_source":"bar","target":[0,.4,0],"snap_position":[0,.4,0]},"back":{"accepts":"cube","pose_source":"cube","target":[.9,0,-.3],"snap_position":[.9,0,-.3]},"rim":{"accepts":"bolt","pose_source":"bolt","target":[-.9,.16,0],"snap_position":[-.9,.16,0]}}
	var shown := {"bar":{"target_radius":.04},"rim":{"target_radius":.04}}
	for sid in HOLES:
		slots[sid] = {"accepts":HOLES[sid][0],"pose_source":HOLES[sid][0],"target":[HOLES[sid][1],0,.05],"snap_position":[HOLES[sid][1],0,.05]}
		shown[sid] = {"target_radius":.04}
	var items := [{"instance_id":"bar","kind":"bar"},{"instance_id":"cube","kind":"cube"}]
	for kind in ["bolt","nut"]:
		for n in 3:items.append({"instance_id":kind+str(n),"kind":kind})
	expect(game.model.configure({"version":1,"parts":parts,"assemblies":{"frame":{"slots":slots}}},{"version":1,"parts":items,"parents":[{"id":"frame","definition":"frame"}],"builds":[]}).is_empty(),"the plate configures")
	frame = WorkshopPart.new();frame.freeze = true;frame.collision_layer = 2;game.add_child(frame);game.bodies.frame = frame;game.foot = frame
	add_box(frame,Vector3(2.4,.25,.1),Vector3.ZERO)
	for each in SIZES:
		var mesh := BoxMesh.new();mesh.size = SIZES[each]
		game.source[each] = {"mesh":mesh,"transform":Transform3D.IDENTITY}
	game.runtime = AssemblyRuntime.new(game.model,game.source);game.runtime.register_node("frame",frame)
	game.components.setup();game.components.presentation = {"frame":{"slots":shown}};game.components.invalidate_candidate_geometry()
	for kind in ["bolt","nut"]:game.model.stock_pocket(kind)

func add_box(body: Node3D, size: Vector3, at: Vector3) -> void:
	var visual := MeshInstance3D.new();var mesh := BoxMesh.new();mesh.size = size;visual.mesh = mesh;visual.position = at;body.add_child(visual)
	var solid := CollisionShape3D.new();var box := BoxShape3D.new();box.size = size;solid.shape = box;solid.position = at;body.add_child(solid)

func choose(kind: String) -> void:
	game.selected_kind = kind;game.model.select_pocket(game.model.pocket_for(kind))

## Looks `degrees` to the right (left when negative) of a hole from straight before it, `away` metres off.
func miss(sid: String, degrees: float, away: float) -> void:
	var at: Vector3 = game.components.slot_point("frame",sid)
	var eye := at+Vector3.BACK*away
	aim(game,eye,eye+Vector3.FORWARD.rotated(Vector3.UP,-deg_to_rad(degrees)))

## What the click or E would act on now: a hole only while its ghost says it takes the part.
func shown() -> String:
	if game.target.get("type","") == "component" and (not game.ghost.visible or game.ghost_material.albedo_color != game.SNAP_READY_COLOR):return ""
	return str(game.target.get("sid",game.target.get("action",game.target.get("uid",""))))

func fitted() -> Array:return game.model.assemblies.frame.slots.keys().filter(func(sid):return not str(game.model.assemblies.frame.slots[sid]).is_empty())

func clicked(label: String, expected: Array) -> void:
	var before := fitted();var ghost: Transform3D = game.ghost.global_transform;var ready := HOLES.has(shown()) or shown() == "bar"
	click(game)
	var new := fitted().filter(func(sid):return not before.has(sid))
	expect(new == expected and ready == (not expected.is_empty()) and (expected.is_empty() or ghost.origin.is_equal_approx(game.runtime.slot_pose("frame",expected[0]).origin)),"%s: the click fits %s, as the ghost showed (%s, %s)"%[label,str(expected),str(new),game.hud.message])
	for sid in new:
		var uid: String = game.model.assemblies.frame.slots[sid]
		game.model.assemblies.frame.slots[sid] = "";game.model.set_item_location(uid,"bin");game.model.items[uid].owner = ""
		if HOLES.has(sid):game.model.stock_pocket(HOLES[sid][0])
	game.components.sync("frame")

func run() -> void:
	setup();await frames(2)
	near_miss()
	neighbours()
	wrong_hole()
	await under_the_crosshair()
	await hidden_hole()
	await long_part()
	finish()

func near_miss() -> void:
	choose("bolt")
	for away in [.8,1.3,1.85]:
		for degrees in [0.0,4.0,11.0]:
			miss("end",degrees,away)
			expect(shown() == "end","%d degrees off a hole %.2f m away shows the bolt there (%s, %s)"%[degrees,away,shown(),game.hud.caption])
		clicked("11 degrees off at %.2f m"%away,["end"])
		miss("end",14,away)
		expect(shown().is_empty(),"14 degrees off at %.2f m is no longer that hole (%s)"%[away,shown()])
	game.camera.fov = 42;miss("end",11,1.3)
	expect(shown().is_empty(),"zoomed in, the same angle is a wider miss on the screen (%s)"%shown())
	game.camera.fov = 75

func neighbours() -> void:
	choose("bolt")
	var middle := Vector3(-.25,0,.05)
	for side in [[-.02,"left"],[.02,"right"],[-.02,"left"]]:
		aim(game,Vector3(-.25,0,1.4),middle+Vector3.RIGHT*side[0])
		expect(shown() == side[1],"2 cm past the middle of two holes, the nearer one shows (%s)"%shown())
	clicked("nearer the left hole",["left"])
	# The hand's tremor across the middle, a pixel either way, never flips the ghost.
	aim(game,Vector3(-.25,0,1.4),middle+Vector3.RIGHT*.02)
	var kept := true
	for wobble in [-.002,.002,-.0015,.001,-.002]:
		aim(game,Vector3(-.25,0,1.4),middle+Vector3.RIGHT*wobble)
		kept = kept and shown() == "right"
	expect(kept,"a pixel's tremor at the middle keeps the hole already shown")

func wrong_hole() -> void:
	choose("nut")
	miss("left",0,1.2)
	expect(shown().is_empty() and game.hud.caption == "Select the bolt.","the nut straight at a bolt hole is refused there, its own hole 7 degrees off (%s, %s)"%[shown(),game.hud.caption])
	clicked("the wrong hole",[])
	expect(game.hud.message == "Select the bolt.","and the click says why (%s)"%game.hud.message)
	miss("nut",3,1.2)
	expect(shown() == "nut","nearer its own hole the nut shows there (%s)"%shown())
	clicked("the nut's own hole",["nut"])
	# At the 24 cm most of the game's connections have, the part's own hole is still meant from the next one.
	game.components.presentation.frame.slots.nut.target_radius = .24;game.components.invalidate_candidate_geometry()
	miss("left",0,1.2)
	expect(shown() == "nut","inside its own hole's radius the nut shows there, not a refusal (%s, %s)"%[shown(),game.hud.caption])
	clicked("15 cm beside the nut's own hole",["nut"])
	game.components.presentation.frame.slots.nut.target_radius = .04;game.components.invalidate_candidate_geometry()

func under_the_crosshair() -> void:
	choose("bolt")
	var pin := Node3D.new();frame.add_child(pin);pin.position = Vector3(.48,0,.09)
	game.equipment.entries.append({"type":"equipment","control_id":"pin","controller":ready_control,"action":"pin","label":"Pin","node":pin,"point":pin.position,"radius":.05,"allowed":[frame]})
	for at in [[.48,"pin"],[.50,"pin"],[.53,"end"],[.55,"end"]]:
		aim(game,Vector3(at[0],0,1.3),Vector3(at[0],0,.05))
		expect(shown() == at[1],"with a control 7 cm from a ready hole, the one under the crosshair answers (%.2f: %s)"%[at[0],shown()])
	game.equipment.entries.clear();pin.free()
	# A dropped part beside the hole: E still picks it up from under the crosshair.
	var cube := body(game,"cube",game.source.cube.mesh,Transform3D(Basis.IDENTITY,Vector3(.75,0,.2)))
	game.model.set_item_location("cube","loose");game.components.invalidate_candidate_geometry()
	aim(game,Vector3(.75,0,1.4),Vector3(.75,0,.2))
	expect(shown() == "cube","a dropped part under the crosshair keeps the aim, a ready hole 9 degrees off (%s)"%shown())
	# One that only shows past a place looked straight at doesn't.
	cube.position = Vector3(-.9,.16,-.55)
	await frames(2)
	aim(game,Vector3(-.9,.16,1.2),Vector3(-.9,.16,0))
	expect(shown() == "rim","a dropped part half a metre behind a hole leaves the aim to the hole (%s)"%shown())
	cube.position = Vector3(.75,0,.2)
	await frames(2)
	aim(game,Vector3(.75,0,1.4),Vector3(.75,0,.2))
	press_e(game)
	expect(game.model.held_item() == "cube","and E picks it up")
	game.components.held_body = null;cube.free();game.loose.clear()

func hidden_hole() -> void:
	# The cube, in hand now, goes on the plate's far side.
	await frames(2)
	aim(game,Vector3(.9,0,1.3),Vector3(.9,0,0))
	expect(shown().is_empty() and not game.ghost.visible,"a hole behind the plate shows nothing from the front (%s)"%shown())
	clicked("through the plate",[])
	aim(game,Vector3(.9,0,-1.3),Vector3(1.0,0,-.3))
	expect(shown() == "back","from its own side a near miss does (%s, %s)"%[shown(),game.hud.caption])
	game.model.release_item("bin")

func long_part() -> void:
	game.model.carry_item("bar");game._spawn_loose("bar")
	var carried: WorkshopPart = game.loose.bar;game.loose.erase("bar");carried.held = true;carried.position = Vector3(0,.4,.7)
	var solid := CollisionShape3D.new();var box := BoxShape3D.new();box.size = game.source.bar.mesh.size;solid.shape = box;carried.add_child(solid)
	game.components.held_body = carried
	await frames(2)
	for x in [0.0,.45,-.65]:
		aim(game,Vector3(0,.4,1.5),Vector3(x,.4,0))
		expect(shown() == "bar","a long part is aimed at anywhere along its place (%.2f: %s, %s)"%[x,shown(),game.hud.caption])
	clicked("at the bar's end",["bar"])

func finish() -> void:
	var passed = checks.all(func(c):return c.passed)
	print("FORGIVING_AIM ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
