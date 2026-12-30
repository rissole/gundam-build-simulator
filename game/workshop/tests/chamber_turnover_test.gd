extends "res://tests/kit/crane_ride_check.gd"
## The first chamber turned over by crane, then its rings, with the rider's own keys: the frame
## comes down round the load, grips it, the platform's button turns it while E is held, and only
## the right way up does it land. Flight uses the same swept steps as the other ridden crane
## tests. The rings hang level already; their screws are chamber_ring_screws_test's.
const Refusal = preload("res://scripts/refusal.gd")
const CHAMBER := "booster_chamber_1"
const RINGS := "booster_ring_1"
var frames_: Node

func run() -> void:
	if await begin("booster_turnover"):
		bind()
		frames_ = game.equipment.get_equipment("chamber_frames")
		if await chamber_over() and await rings_over():
			expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish_as("CHAMBER_TURNOVER")

func tracked() -> Array:
	var now: Dictionary = game.manual_progress.tracked()
	return [now.get("owner",""),int(now.get("page",-1))]

func lit() -> Array:return game.manual_control_guidance.visible_controls

func button() -> Node3D:return frames_.kit.parts.over.root

## The button from the deck, as the rider looks at it.
func at_button(label: String) -> bool:
	driver.look(frames_.kit.grip_point("over"));await frames(2)
	expect(game.target.get("controller") == frames_ and game.target.get("action") == "kit:over",label+"the rider aims at the turning button: %s %s"%[game.target.get("action",""),_said(prompt())])
	return game.target.get("controller") == frames_

## Aboard, the empty frame hangs up under the hook. Over the load, held C sets the frame round it.
func fetched(key: String, label: String) -> bool:
	expect(crane.next_route() == key,label+"it is the next pickup: "+crane.next_route())
	var error: String = await teleport_to_crane()
	expect(error.is_empty() and ride.rider() != null and crane.task == key,label+"teleport aboard: "+error)
	if not error.is_empty() or crane.task != key:return false
	expect(frames_.parts.frame.visible and frames_.reel == 1.0 and bottom() > .12,label+"its frame hangs clear of the floor: %.2f"%bottom())
	await board()
	expect(ride.request("operate").is_empty() or ride.controls_ui.is_open,label+"at the controls")
	var pickup: Vector3 = ride._pickup_beam().origin
	# As high as the trip itself: the frame hangs far under the hook, and the foot clamp stands on the way to Workbench 4.
	var high: float = maxf(CRUISE,crane.up_y)
	if not await fly_legs([[Vector3(ride.hook.x,high,ride.hook.z),"rise"],[Vector3(pickup.x,high,pickup.z),"crossing"],[pickup+Vector3.UP*.5,"descent"]],label):return false
	await board()
	expect(ride.in_pickup_zone() and ride.ghost_ready,label+"pickup lights green")
	await hold_key(KEY_C,func():return ride.docked())
	expect(ride.docked(),label+"down to the load: "+ride.blocked_reason)
	if not ride.docked():return false
	expect(frames_.reel > 0.0 and ride.action_error("magnets") == "Wait for the frame",label+"no grip while the frame comes down: "+ride.action_error("magnets"))
	comes_down_clear(label)
	await hold_key(KEY_W,func():return frames_.reel == 0.0,240)
	expect(frames_.reel == 0.0,label+"the frame is down round it")
	if not await at_button(label):return false
	expect(prompt().detail == "Engage the magnets" and prompt().key.is_empty(),label+"it has nothing to turn yet: "+_said(prompt()))
	if not await engage(label):return false
	expect(frames_.grip < 1.0,label+"the frame starts to grip")
	await travel(240,func():return frames_.grip == 1.0)
	return frames_.grip == 1.0

## All the way down, open, the frame's own metal passes clear of the load, its supports and the bed.
func comes_down_clear(label: String) -> void:
	var own: Array = drawn(frames_.parts.frame)
	var others: Array = drawn(game.assembly_node(crane.uid))
	var latch: Node = game.equipment.get_equipment("ring_catch")
	if latch.rings.has(crane.uid):others += drawn(latch.rings[crane.uid].support)
	else:
		for shown in game.leg_layout.blockout.get_children():others += drawn(shown).filter(func(piece):return (piece.global_position-crane.source_pose.origin).length() < 3.0)
	expect(own.size() > 5 and others.size() > 5,label+"there are pieces to compare: %d %d"%[own.size(),others.size()])
	var reel: float = frames_.reel
	var met := {}
	for at in [1.0,.95,.9,.85,.8,.7,.6,.5,.4,.3,.2,.1,.05,0.0]:
		frames_.reel = at;frames_.refresh_rig()
		for hit in crossings(own,others)+crossings(others,own):met[hit] = at
	expect(met.is_empty(),label+"the frame comes down clear of everything: "+str(met))
	frames_.reel = reel;frames_.refresh_rig()

func drawn(root: Node) -> Array:
	return ([root] if root is MeshInstance3D else [])+root.find_children("*","MeshInstance3D",true,false).filter(func(piece):return piece.is_visible_in_tree() and piece.mesh != null)

var _solid := {}
var _corners := {}
## Which of `ones`' edges go through which of `others`' faces.
func crossings(ones: Array, others: Array) -> Array:
	var result := []
	for one: MeshInstance3D in ones:
		var box: AABB = one.global_transform*one.get_aabb()
		for other: MeshInstance3D in others:
			if not box.intersects(other.global_transform*other.get_aabb()):continue
			if not _corners.has(one.mesh):_corners[one.mesh] = one.mesh.get_faces()
			if not _solid.has(other.mesh):_solid[other.mesh] = other.mesh.generate_triangle_mesh()
			var into: Transform3D = other.global_transform.affine_inverse()*one.global_transform
			var bounds: AABB = other.get_aabb()
			var faces: PackedVector3Array = into*(_corners[one.mesh] as PackedVector3Array)
			for i in range(0,faces.size(),3):
				var hit := false
				for j in 3:
					var from: Vector3 = faces[i+j];var to: Vector3 = faces[i+(j+1)%3]
					if from.is_equal_approx(to) or not bounds.intersects_segment(from,to):continue
					if not _solid[other.mesh].intersect_segment(from,to).is_empty():hit = true;break
				if hit:result.append("%s through %s"%[one.get_path().get_concatenated_names().right(60),other.get_path().get_concatenated_names().right(60)]);break
	return result

func bottom() -> float:
	var low := INF
	for piece in frames_.parts.frame.find_children("*","MeshInstance3D",true,false):
		if not piece.is_visible_in_tree():continue
		for corner in piece.mesh.get_faces():low = minf(low,(piece.global_transform*corner).y)
	return low

## Space up to where the load may turn, the button lit there; held it turns, let go it stays.
func turned(id: String, label: String) -> bool:
	if not await at_button(label):return false
	expect(prompt().detail == Refusal.RAISE_CRANE,label+"on its place it can't be turned: "+_said(prompt()))
	await board()
	await driven(label+"still low, ")
	await hold_key(KEY_SPACE,func():return ride.phase == "fly")
	expect(ride.carrying(),label+"lift: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not ride.carrying():return false
	# Not turned, it doesn't land, and the button is what the refusal lights.
	var trip: Dictionary = frames_._trip()
	await hold_key(KEY_SPACE,func():return frames_.turn_ready())
	expect(frames_.turn_ready() and ride.ghost_ready,label+"high enough, its ghost goes green: "+frames_.kit_error("over",1))
	await frames(6)
	expect(lit().any(func(node):return button().is_ancestor_of(node)),label+"and the button is lit: "+str(lit()))
	if not await at_button(label):return false
	expect(prompt().verb == "Turn over",label+"it offers the turn: "+_said(prompt()))
	arrows_true(label)
	await seen_from_the_deck(label)
	clear_of_rider(label)
	driver.key(KEY_E)
	await travel(600,func():return frames_.over > .5)
	driver.key(KEY_E,false);await frames(45)
	var half: float = frames_.over
	expect(half > .45 and half < .75,label+"let go half way it stays there: %.2f %s"%[half,frames_.blocked_reason])
	if half <= 0.0:return false
	await frames(20)
	expect(is_equal_approx(frames_.over,half),label+"and doesn't drift: %.6f %.6f"%[half,frames_.over])
	var hung: Transform3D = ride.load_frame
	var saved: Dictionary = crane.capture()
	expect(crane.validate(saved).is_empty(),label+"a save half way: "+str(crane.validate(saved)))
	crane.apply(saved);frames_.apply({})
	await frames(2)
	expect(ride.carrying() and ride.load_frame.is_equal_approx(hung) and is_equal_approx(frames_.over,half),label+"loaded, it hangs as it did: %s %.6f %.6f"%[ride.load_frame.is_equal_approx(hung),half,frames_.over])
	await board()
	if not await at_button(label):return false
	arrows_true(label+"half way, loaded: ")
	await seen_from_the_deck(label+"half way, ")
	# Near the end they run together: fewer, and none on top of another.
	driver.key(KEY_E)
	await travel(600,func():return frames_.over > .9)
	driver.key(KEY_E,false);await frames(45)
	var last: Array = frames_.arrows.ghost.get_children().filter(func(head):return head.visible)
	expect(frames_.over < 1.0 and frames_.arrows.ghost.is_visible_in_tree() and last.size() == 1,label+"near the end one arrowhead shows the rest: %.3f %d"%[frames_.over,last.size()])
	await seen_from_the_deck(label+"near the end, ")
	if not await at_button(label):return false
	driver.key(KEY_E)
	await travel(600,func():return frames_.over == 1.0)
	# The landing is asked about a few times a second (ride.ASK_TICKS).
	driver.key(KEY_E,false);await frames(ride.ASK_TICKS+2)
	expect(frames_.over == 1.0 and frames_.manual_proves({"owner":CHAMBER,"turned":"chamber" if id == CHAMBER else "rings"}),label+"held again it goes all the way: %.3f %s"%[frames_.over,frames_.blocked_reason])
	expect(ride.load_frame.basis.is_equal_approx(crane.receiver_pose.basis),label+"as it lands")
	expect(prompt().key.is_empty(),label+"and no further: "+_said(prompt()))
	return frames_.over == 1.0

## With the crane's controls in hand the arrow is on the load's ghost, never on Operate.
func driven(label: String) -> void:
	var guide: Node = game.manual_control_guidance
	var marker: Node3D = game.manual_cue_marker
	for i in 20:
		await frames(1)
		var ghost: Variant = frames_.manual_target(guide.objective)
		if ride.controls_ui.is_open and guide.marked == null and ghost is AABB and marker.pointed is Vector3 and ghost.has_point(marker.pointed):continue
		expect(false,label+"driving, the arrow is on the ghost: %s %s %s"%[guide.marked,marker.pointed,ghost]);return
	expect(true,label+"driving, the arrow is on the ghost")

## Before the button is pressed three arrowheads on the hoop, in the rider's view, show the way it goes.
func arrows_true(label: String) -> void:
	var heads: Array = frames_.arrows.ghost.get_children().filter(func(head):return head.visible)
	expect(frames_.arrows.ghost.is_visible_in_tree() and heads.size() == 3,label+"arrowheads show the turn: %d"%heads.size())
	if heads.size() != 3:return
	var axis: Vector3 = frames_._axis(ride.load_frame)
	var to_load: Transform3D = ride.load_frame.affine_inverse()
	for head in heads:
		var now: Vector3 = head.global_position
		var turn: float = frames_._over_at(ride.load_frame)
		# Where that spot of the load is now, and just further on: the head lies on that arc.
		var was: Vector3 = to_load*now
		var on: Transform3D = frames_._turned(turn+.01,axis)
		expect((on*was-now).normalized().dot(head.global_basis.x.normalized()) > .9,label+"the way the load goes there")
		expect(game.camera.is_position_in_frustum(now) or absf((game.camera.global_position-now).normalized().dot(head.global_basis.y.normalized())) > .3,label+"flat to the rider")

## Wherever the rider stands on the deck, looking at the button, a whole arrowhead is on the screen, or
## the edge arrow leads to where the load goes.
func seen_from_the_deck(label: String) -> void:
	var screen: Rect2 = game.camera.get_viewport().get_visible_rect()
	var cue: Node3D = game.manual_cue_marker
	var asked := 0;var led := 0;var missed: Array = []
	for x in [-.38,0.0,.38]:
		for z in [-.38,0.0,.38]:
			game.player.global_position = ride._deck_world()+Vector3(x,.05,z);game.player.velocity = Vector3.ZERO
			await frames(3)
			driver.look(frames_.kit.grip_point("over"));await frames(4)
			if game.target.get("action") != "kit:over":continue
			asked += 1
			var whole: Array = frames_.arrows.ghost.get_children().filter(func(head):
				return head.visible and Array(frames_.arrows.head.mesh.get_faces()).all(func(corner):
					var at: Vector3 = head.global_transform*corner
					return not game.camera.is_position_behind(at) and screen.has_point(game.camera.unproject_position(at))))
			if not whole.is_empty():continue
			led += 1
			if not cue.edge_arrow.visible or not screen.encloses(cue.edge_arrow.covers()):missed.append([x,z])
	expect(asked >= 5 and missed.is_empty(),label+"from %d places on the deck the way shows, %d of them by the edge arrow: %s"%[asked,led,missed])
	keep_aboard();await frames(3)
	await at_button(label)
	# With as much zoom as there is it still shows. In a view far narrower than that, nothing of it does:
	# the edge arrow leads to it, beside the button's own.
	for i in 24:driver.wheel(false)
	await frames(4)
	expect(frames_.out_of_view == null and game.camera.fov < 50,label+"zoomed in, it shows still: %s"%game.camera.fov)
	game.camera.fov = 12
	await frames(4)
	expect(frames_.out_of_view is Vector3 and cue.edge_arrow.visible and cue.marker.visible and screen.encloses(cue.edge_arrow.covers()),label+"out of view, the edge arrow leads to it: %s %s %s"%[game.camera.fov,frames_.out_of_view,cue.edge_arrow.visible])
	game.camera.fov = 75
	await frames(4)
	expect(frames_.out_of_view == null and not cue.edge_arrow.visible,label+"and out again it is gone")

## The crane's sweep leaves its rider out: all the way round, the load and its frame stay off the
## platform and off anyone standing on it.
func clear_of_rider(label: String) -> void:
	var axis: Vector3 = frames_._axis(ride.load_frame)
	var deck: Vector3 = ride._deck_world()
	var pieces: Array = drawn(game.assembly_node(crane.uid))+drawn(frames_.parts.frame)
	var reach := 0.0
	for piece in pieces:
		for i in 8:reach = maxf(reach,axis.distance_to(piece.global_transform*piece.get_aabb().get_endpoint(i)))
	var near := INF
	for shape in ride.body.find_children("*","CollisionShape3D",true,false):
		if shape.disabled:continue
		var box: AABB = shape.global_transform*shape.shape.get_debug_mesh().get_aabb()
		near = minf(near,axis.distance_to(axis.clamp(box.position,box.end)))
	# A rider anywhere on the deck, up to two metres tall.
	var rider := AABB(deck-Vector3(.55,0,.55),Vector3(1.1,2.0,1.1))
	near = minf(near,axis.distance_to(axis.clamp(rider.position,rider.end)))
	expect(reach < near,label+"it turns clear of the platform and its rider: %.2f of %.2f"%[reach,near])

## Down in the landing zone, off the magnets, and the frame up off the load before the hook goes.
func landed(key: String, label: String) -> bool:
	await board()
	expect(ride.in_landing_zone() and ride.ghost_ready,label+"landing lights green: %s %s %s"%[ride.load_frame.origin,ride.landing().origin,ride._asked])
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty() or not crane.blocked_reason.is_empty(),1200)
	expect(crane._installed(),label+"down on its place: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not crane._installed():return false
	expect(not ride.lamps.is_empty() and ride.lamps.all(func(lamp):return lamp.visible),label+"its landing lamps stand on the bed: "+str(ride.lamps.map(func(lamp):return [lamp.visible,lamp.global_position])))
	driver.look(ride.magnets_cap.global_position);await frames(2)
	expect(game.target.get("action") == "ride:magnets" and game.target.get("label") == "Magnets · Release",label+"aim at Release")
	driver.tap(KEY_E);await frames(2)
	expect(crane.attached_count() == 0 and crane._installed(),label+"release leaves it standing")
	var guide: Node = game.manual_control_guidance
	await comes_back(label)
	var height: float = ride._deck_world().y
	expect(guide.objective.get("command","") == ("away" if key == RINGS else "clear") and frames_.manual_refusal(guide.objective).is_empty(),label+"the manual wants the crane raised first: "+str(guide.objective))
	game.scripted_controls[KEY_SPACE] = true;await frames(4)
	expect(ride.phase != "fly" and ride.blocked_reason == "Wait for the frame",label+"the hook waits for its frame: "+ride.blocked_reason)
	await travel(600,func():return ride._deck_world().y > height+1)
	game.scripted_controls[KEY_SPACE] = false;await frames(2)
	expect(ride.phase == "fly" and frames_.reel == 1.0,label+"and lifts away: "+ride.blocked_reason)
	if key == RINGS:expect(guide.objective.get("op","") == "fit",label+"then the screws: "+str(guide.objective.get("op","")))
	expect(crane.validate(crane.capture()).is_empty(),label+"a save now")
	ride.controls_ui.shut()
	game.player.global_position = PlayerDriver.on_pad(crane);game.player.velocity = Vector3.ZERO
	await frames(4)
	return ride.phase == "fly"

## Off the platform before the hook is up, the teleporter brings the player back to it, not to the next trip.
func comes_back(label: String) -> void:
	var guide: Node = game.manual_control_guidance
	var asked: Dictionary = guide.objective
	var trip: String = crane.task
	ride.controls_ui.shut()
	var at: Vector3 = ride._deck_world()
	var error: String = await teleport_to_crane()
	await frames(4)
	expect(error.is_empty() and ride.rider() != null and crane.task == trip and ride._deck_world().is_equal_approx(at) and not crane.raised,label+"stepped off, they come back to the same hook: %s %s"%[error,crane.task])
	expect(guide.objective == asked and not lit().is_empty(),label+"still to be raised: %s %s"%[guide.objective.get("command",""),lit()])
	await board()

func chamber_over() -> bool:
	var label := "chamber: "
	expect(tracked() == [CHAMBER,11],label+"the manual turns it over: "+str(tracked()))
	if not await fetched("chamber_over_1",label):return false
	await hold_key(KEY_SPACE,func():return ride.phase == "fly")
	# Straight back down, it is still the wrong way up.
	await fly_to(ride.landing().origin,label+"to the landing")
	await board()
	var said: Array = await heard([KEY_C],60)
	expect("Turn the chamber over" in said and not crane._installed() and ride.phase == "fly",label+"not turned, it doesn't land: "+str(said))
	await fly_to(crane.source_pose.origin+Vector3.UP*.3,label+"back down over its pads")
	if not await turned(CHAMBER,label):return false
	await fly_to(ride.landing().origin,label+"down to the landing")
	if not await landed(CHAMBER,label):return false
	expect(game.model.assemblies[CHAMBER].location == "support:chamber_bed_over_1" and game.assembly_node(CHAMBER).global_basis.y.y < -.999,label+"it stands on its guide vanes")
	expect(tracked() == [CHAMBER,12],label+"the manual goes on: "+str(tracked()))
	return true

func rings_over() -> bool:
	var label := "rings: "
	var stand: String = game.runtime.definition(RINGS).only_station
	var latch: Node = game.equipment.get_equipment("ring_catch")
	latch.rings[RINGS].made.erase("lift");game.equipment.get_equipment("work_stands").set_pose(stand,Basis(Vector3.RIGHT,1.2))
	await frames(4)
	expect("Turn the ring" in crane._ready_error("rings_over_1"),label+"not level, the crane can't have them: "+crane._ready_error("rings_over_1"))
	game.equipment.get_equipment("work_stands").set_pose(stand,Basis.IDENTITY)
	latch.physics(.02);await frames(3)
	expect(crane._ready_error("rings_over_1").is_empty(),label+"level, it can: "+crane._ready_error("rings_over_1"))
	if not await fetched("rings_over_1",label):return false
	if not await turned(RINGS,label):return false
	var dest: Vector3 = ride.landing().origin;var at: Vector3 = ride.load_frame.origin
	var high: float = maxf(at.y,dest.y)
	if not await fly_legs([[Vector3(at.x,high,at.z),"loaded rise"],[Vector3(dest.x,high,at.z),"transverse carry"],[Vector3(dest.x,high,dest.z),"line up"],[dest,"loaded descent"]],label):return false
	if not await landed(RINGS,label):return false
	expect(game.model.assemblies[CHAMBER].slots.ring == RINGS and game.model.milestone(CHAMBER,"ringed"),label+"they lie on the flare")
	# The crane sent on to its next load, the page still asks for the screws and nothing before them.
	var error: String = await teleport_to_crane()
	await frames(4)
	var guide: Node = game.manual_control_guidance
	expect(error.is_empty() and crane.task != "rings_over_1" and tracked() == [CHAMBER,12] and guide.objective.get("op","") == "fit",label+"on its next trip, the screws are still asked for: %s %s %s"%[error,crane.task,guide.objective.get("command",guide.objective.get("op",""))])
	return true
