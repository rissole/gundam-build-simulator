extends "res://tests/kit/harness.gd"
## The platform kit's stairs, rails and drop bars in the running workshop
## (design/game/rig-redesign/platform-kit.md; user rule 2026-12-23: "make
## stairs just look visually like stairs, but actually be invisible ramps so
## you can easily climb up them"). In the foot stage, where the hip galleries
## and both leg rig walkways stand at home:
## 1. Every stair is a hidden ramp of 41 degrees or less, flush within 10 mm
##    with the surface at its foot and with its deck at the head; it has no
##    visible ramp and no solid step.
## 2. Every rail run has posts at most 1.5 m apart, its top rail at 1.10 m and
##    its mid rail at 0.55 m over its deck.
## 3. The player walks up and down every stair with real input (W held; and
##    Shift+W sprinting on a hip stair and a leg rig stair), never jumping, and
##    ends on the deck, then the floor.
## 4. A leg rig walkway off its lowest working height closes both drop bars:
##    walked up at HIGH, the player stops at the stair-head bar, on the stair.
## 5. The hip galleries' rails stop the player: walked from mid-deck at the
##    outer rail and an end rail, and sideways off the stair halfway up, the
##    player stays up (review 2026-12-23: rails that look solid must be).
## 6. Once the hip is on the gantry the hip galleries are put away (hidden, no
##    collision); later crane trips end where they stand (user, 2026-12-23).
const Driver=preload("res://tests/kit/player_driver.gd")
const PlatformKit=preload("res://scripts/platform_kit.gd")
var game: Node
var driver

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop("foot")
	driver=Driver.new(game)
	await frames(5)
	var flights: Array=_flights()
	expect(flights.size()==4,"four stairs: two hip galleries, two leg rig walkways ("+str(flights.size())+")")
	for flight in flights:_check_ramp(flight)
	_check_rails()
	# Walk every stair; sprint the shallow hip stair and the steep leg one.
	for k in flights.size():
		await _walk(flights[k],false)
		if k in [0,2]:await _walk(flights[k],true)
	await _high_walkway()
	await _hip_rails()
	await _galleries_put_away()
	var passed=checks.all(func(check):return check.passed)
	print("PLATFORM_KIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## Each stair: its ramp body, the walking surface at its foot, the deck height
## at its head, and a start (0.6 m before the foot) and goal (on the deck).
func _flights() -> Array:
	var out: Array=[]
	var hip=game.equipment.get_equipment("hip_rig")
	for p in hip.spec.platforms:
		for k in p.stairs.size():
			var flight: Dictionary=p.stairs[k]
			var frame: Transform3D=PlatformKit.stair_frame(p,flight)
			var depth: float=(p.deck[1]-p.deck[0]) if str(flight.edge).begins_with("x") else (p.deck[3]-p.deck[2])
			var ramp: Node=hip.find_child("%s_stair%d_StairRamp"%[p.id,k],true,false)
			out.append({"name":str(p.id),"ramp":ramp,"foot_y":0.0,"top":float(p.top),"start":frame*Vector3(-.6,0,0),"goal":frame*Vector3(float(flight.run)+depth/2,0,0),"leg":""})
	var rail=game.equipment.get_equipment("leg_rail")
	var cradle=rail.layout.cradle
	var g: Dictionary=rail.spec.galleries
	var x0: float=rail.layout.cradle.pieces.TransferTable.body.global_position.x
	for side in [-1,1]:
		var name: String="Gallery"+("L" if side<0 else "R")
		var cx: float=x0+side*(float(g.stair.x[0])+float(g.stair.x[1]))/2
		out.append({"name":name,"ramp":cradle.pieces[name+"_StairRamp"].body,"foot_y":float(rail.spec.table.thickness),"top":float(g.heights[1]),
			"start":Vector3(cx,0,float(g.stair.z[0])-.6),"goal":Vector3(cx,0,float(g.z[0])+1.0),"leg":"gallery_l" if side<0 else "gallery_r"})
	return out

## The ramp's walking surface ends: its top face's low and high edge mids.
func _check_ramp(flight: Dictionary) -> void:
	var ramp: CollisionObject3D=flight.ramp
	expect(ramp!=null,flight.name+" has a hidden stair ramp")
	if ramp==null:return
	var shape: CollisionShape3D=null
	for child in ramp.get_children():if child is CollisionShape3D:shape=child
	var box: BoxShape3D=shape.shape
	var xf: Transform3D=shape.global_transform
	var top_ends: Array=[]
	for along in [Vector3(box.size.x/2,0,0),Vector3(0,0,box.size.z/2)]:
		if (along.x>0 and box.size.x<box.size.z) or (along.z>0 and box.size.z<box.size.x):continue
		for sgn in [-1,1]:top_ends.append(xf*(along*sgn+Vector3(0,box.size.y/2,0)))
	top_ends.sort_custom(func(a,b):return a.y<b.y)
	var lo: Vector3=top_ends[0];var hi: Vector3=top_ends[1]
	var angle: float=rad_to_deg(atan2(hi.y-lo.y,Vector2(hi.x-lo.x,hi.z-lo.z).length()))
	expect(angle<=41.0+.05,"%s stair ramp is %.1f degrees (41 at most)"%[flight.name,angle])
	expect(absf(lo.y-flight.foot_y)<=.013,"%s ramp foot is flush with the surface under it (%.3f)"%[flight.name,lo.y-flight.foot_y])
	expect(absf(hi.y-flight.top)<=.01,"%s ramp head is flush with its deck (%.3f)"%[flight.name,hi.y-flight.top])
	var drawn:=false
	for child in ramp.get_children():if child is MeshInstance3D and child.is_visible_in_tree():drawn=true
	var visual=ramp.get_parent().get_node_or_null(NodePath(str(ramp.name).trim_suffix("Collision")))
	if visual is MeshInstance3D and visual.is_visible_in_tree():drawn=true
	expect(not drawn,flight.name+" ramp is hidden under the treads")

## Rail runs (kit pieces "<run>_post<k>", "<run>_rail110", "<run>_rail55").
func _check_rails() -> void:
	var runs: Dictionary={}
	var tops: Dictionary={}
	for node in game.find_children("*","Node3D",true,false):
		if not node.has_meta("platform_kit_pieces") or not node.is_visible_in_tree():continue
		for piece in node.get_meta("platform_kit_pieces"):
			var id: String=piece.id
			var xf: Transform3D=node.global_transform*piece.xf
			var m:=RegEx.create_from_string("^(.*)_post(\\d+)$").search(id)
			if m!=null:
				var run: String=m.get_string(1)
				if not runs.has(run):runs[run]=[]
				runs[run].append(xf.origin)
			for h in [110,55]:
				if id.ends_with("_rail%d"%h):tops[id]=xf.origin.y
	var checked:=0
	for run in runs:
		var posts: Array=runs[run]
		if not tops.has(run+"_rail110"):continue
		checked+=1
		posts.sort_custom(func(a,b):return a.x+a.z<b.x+b.z)
		var widest:=0.0
		for k in range(1,posts.size()):widest=maxf(widest,Vector2(posts[k].x-posts[k-1].x,posts[k].z-posts[k-1].z).length())
		expect(widest<=PlatformKit.POST_GAP+.01,"%s posts at most 1.5 m apart (%.2f)"%[run,widest])
		var deck: float=tops[run+"_rail110"]-PlatformKit.RAIL_TOP
		expect(absf(tops[run+"_rail55"]-deck-PlatformKit.RAIL_MID)<.005,run+" mid rail at 0.55 m")
	expect(checked>=10,"the rail runs were found ("+str(checked)+")")

## Walk from 0.6 m before the stair's foot onto its deck and back, W held
## (Shift too when sprinting); the driver never presses Space.
func _walk(flight: Dictionary, sprint: bool) -> void:
	var how: String=("sprinting " if sprint else "walking ")+flight.name
	driver.stage_pose("stair foot: "+how,flight.start+Vector3(0,.02,0))
	await driver.frames(8)
	if sprint:driver.key(KEY_SHIFT)
	var up: bool=await driver.walk(flight.goal,600)
	var y: float=game.player.global_position.y
	expect(up and absf(y-flight.top)<.03,"%s: up the stair onto the deck (y %.2f, deck %.2f)"%[how,y,flight.top])
	var down: bool=await driver.walk(flight.start,600)
	y=game.player.global_position.y
	if sprint:driver.key(KEY_SHIFT,false)
	expect(down and absf(y-flight.foot_y)<.03,"%s: back down to the floor (y %.2f)"%[how,y])

## A leg walkway at HIGH (and just off LOW): its end bar and stair-head bar
## are closed. Walked up, the player stops on the stair at its head bar.
func _high_walkway() -> void:
	var rail=game.equipment.get_equipment("leg_rail")
	var cradle=rail.layout.cradle
	var g: Dictionary=rail.spec.galleries
	for value in [0.0,1.0,1.06,2.0]:
		rail.gallery_l=value;rail._pose()
		await frames(2)
		var bar: CollisionObject3D=cradle.pieces.GalleryL_StairBar.body
		var gate: CollisionObject3D=cradle.pieces.GalleryL_Gate.body
		var deck: Dictionary=cradle.pieces.GalleryL_Deck
		var top: float=deck.body.global_position.y+deck.shape.shape.size.y/2
		var at_low: bool=top<=float(g.heights[1])+.02
		if at_low:
			expect(absf(top-float(g.heights[1]))<.01 and bar.collision_layer==0,"walkway %.2f: the stair meets the deck at its head, bar open"%value)
		else:
			expect(bar.collision_layer!=0 and gate.collision_layer!=0,"walkway %.2f (deck %.2f): stair-head bar and end bar closed"%[value,top])
		var pivot: Node3D=cradle.walkways[-1].head_bar
		var raised: bool=pivot.transform.basis.z.dot(pivot.get_meta("rest").basis.z)<.5
		expect(raised==at_low,"walkway %.2f: the stair-head bar is drawn %s"%[value,"raised" if at_low else "across the stair"])
	var flight: Dictionary=_flights()[2]
	driver.stage_pose("left walkway stair foot, walkway HIGH",flight.start+Vector3(0,.02,0))
	await driver.frames(8)
	await driver.walk(flight.goal,240)
	var at: Vector3=game.player.global_position
	expect(at.z<float(g.stair.z[1]) and at.z>float(g.stair.z[1])-.6 and at.y>1.0 and game.player.is_on_floor(),"walkway HIGH: the player stops at the stair-head bar, on the stair (%s)"%str(at))
	var back: bool=await driver.walk(flight.start,600)
	expect(back and absf(game.player.global_position.y-flight.foot_y)<.03,"walkway HIGH: back down the stair")
	rail.gallery_l=1.0;rail._pose()

## The hip's location staged directly (test staging, no model rules), then put back.
func _galleries_put_away() -> void:
	var hip=game.equipment.get_equipment("hip_rig")
	var root: Node3D=hip.galleries
	var solid:=func() -> bool:return root.get_children().any(func(b):return b is StaticBody3D and b.collision_layer!=0)
	expect(root.is_visible_in_tree() and solid.call(),"hip galleries stand while the hip is on the heavy module rig")
	var home: String=game.model.assemblies.pelvis.location
	game.model.assemblies.pelvis.location="support:pelvis_gantry";game.model.changed.emit()
	await frames(2)
	expect(not root.visible and not solid.call(),"hip galleries are put away once the hip is on the gantry")
	game.model.assemblies.pelvis.location=home;game.model.changed.emit()
	await frames(2)
	expect(root.visible and solid.call(),"hip galleries stand again with the hip back on the rig")

func _hip_rails() -> void:
	var hip=game.equipment.get_equipment("hip_rig")
	for p in hip.spec.platforms:
		var d: Array=p.deck;var top: float=p.top
		# Away from the stair opening on the outer edge (it arrives at the rear).
		var mid:=Vector3((d[0]+d[1])/2,top+.02,d[2]+.4)
		var outer: float=d[0]-2.0 if p.edges.get("x-","")=="rail" else d[1]+2.0
		for aim in [["outer rail",Vector3(outer,0,mid.z)],["end rail",Vector3(mid.x,0,d[2]-2.0)]]:
			driver.stage_pose("hip deck, front end: "+str(p.id),mid)
			await driver.frames(6)
			await driver.walk(aim[1],120)
			var y: float=game.player.global_position.y
			expect(absf(y-top)<.03,"%s: the %s stops the player on the deck (y %.2f)"%[p.id,aim[0],y])
		var flight: Dictionary=p.stairs[0]
		var frame: Transform3D=PlatformKit.stair_frame(p,flight)
		var run: float=flight.run
		for side in [-1,1]:
			driver.stage_pose("hip stair halfway: "+str(p.id),frame*Vector3(run/2,top/2+.03,0))
			await driver.frames(6)
			await driver.walk(frame*Vector3(run/2,0,side*2.0),120)
			var y: float=game.player.global_position.y
			expect(y>top/2-.25,"%s: the stair rail stops the player halfway up (side %d, y %.2f)"%[p.id,side,y])
