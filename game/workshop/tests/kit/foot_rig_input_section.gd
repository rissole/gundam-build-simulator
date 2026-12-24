extends "res://tests/kit/rig_input_section.gd"
## Whole foot rig runs through the player's input (foot_rig_*_input tests): the
## buttons, the drive lever and the cradle's ring worked from the one stand at
## their post, each run at its own speed from stop to stop. What it carries
## stays in sight from there the whole way. Mechanical evidence only.
const SEE := .6

## The foot's box in its own frame, measured once.
var foot_box: AABB

## What the foot rig carries, boxed: the foot, else its own solids and pallet.
func load_box() -> AABB:
	var boxes: Array=[]
	if carrier.carrying():
		var foot: Node3D=game.runtime.node("foot")
		if not foot_box.has_volume():
			for id in ["foot"]+game.runtime.descendants("foot"):
				for shape in game.runtime.node(id).find_children("*","CollisionShape3D",true,false):
					if not shape.disabled and shape.shape!=null:boxes.append(foot.global_transform.affine_inverse()*shape.global_transform*shape.shape.get_debug_mesh().get_aabb())
			foot_box=boxes.reduce(func(all,box):return all.merge(box))
		return foot.global_transform*foot_box
	else:
		for record in carrier.motion_geometry(carrier.path):
			if not record.id in ["FootCarrierMast","FootCarrierBogie"]:boxes.append(record.world*AABB(-record.shape.size/2,record.shape.size))
	return boxes.reduce(func(all,box):return all.merge(box))

## The share of the load's box that nothing hides from the player's eye. Once
## the foot is seated it hides what is behind it like anything else.
func seen(eye: Vector3 = game.camera.global_position) -> float:
	var box:=load_box()
	var own: Array[RID]=[game.player.get_rid()];own.append_array(carrier.hardware);own.append_array(carrier.layout.cradle.pallet_rids())
	if carrier.carrying():
		for id in ["foot"]+game.runtime.descendants("foot"):preload("res://scripts/motion_sweep.gd").collect_rids(game.runtime.node(id),own)
	var clear:=0;var count:=0
	for k in 27:
		var mark: Vector3=box.position+box.size*Vector3(k%3+.5,(k/3)%3+.5,k/9+.5)/3.0
		if mark.y<.05:continue
		count+=1
		if game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye,mark,PhysicsLayers.ALL,own)).is_empty():clear+=1
	# Home low, all of it is under the floor.
	return float(clear)/count if count>0 else 1.0

## What the ring would hit over its whole turn from here, by the kit's own
## boxes (rig_ring.gd swept): the review sweeps it only where a stage starts,
## and there it is refused and stands still.
func ring_hits() -> Array:
	var mine: Array[RID]=[game.player.get_rid()];mine.append_array(carrier.kit_sweep_exclusions("turn"));mine.append_array(carrier.layout.cradle.pallet_rids())
	var samples: Array=carrier.kit.own.turn.swept();var hits: Array=[]
	if samples.size()<10:return ["the ring is refused here: %d pose"%samples.size()]
	var query:=PhysicsShapeQueryParameters3D.new();query.collision_mask=game.WORLD_MASK;query.exclude=mine;query.shape=BoxShape3D.new()
	for k in samples.size():
		for piece in samples[k]:
			query.shape.size=piece[1];query.transform=carrier.kit.parts.turn.root.global_transform*piece[2]
			for hit in game.get_world_3d().direct_space_state.intersect_shape(query,2):hits.append("%s on %s at %d of 9"%[piece[0],hit.collider.name,k])
	return hits

func ring_clear(label: String) -> void:
	var hits:=ring_hits()
	expect(hits.is_empty(),label+": the ring's whole turn is clear "+str(hits.slice(0,4)))

## Runs until the foot rig stops by itself. {seconds, quarter: how far through
## its run a quarter of a second takes it, seen: the least share in sight}.
func watch(field: String, to: float, most: float = 10.0) -> Dictionary:
	var from: float=float(carrier.get(field));var ticks:=0;var quarter:=0.0;var least:=1.0
	while ticks<most*Engine.physics_ticks_per_second:
		await frames(1);ticks+=1
		if ticks==Engine.physics_ticks_per_second/4:quarter=absf(float(carrier.get(field))-from)/absf(to-from)
		if ticks%20==0:least=minf(least,seen())
		if is_equal_approx(float(carrier.get(field)),to) or not carrier.moving:break
	return {"seconds":float(ticks)/Engine.physics_ticks_per_second,"quarter":quarter,"seen":least}

func _ran(label: String, field: String, to: float, seconds: float, run: Dictionary, sight: float) -> bool:
	expect(float(carrier.get(field))==to and carrier.blocked_reason.is_empty(),label+": it runs to its stop (%s %.4f) %s"%[field,float(carrier.get(field)),carrier.blocked_reason])
	expect(absf(run.seconds-seconds)<=.5 and run.quarter<.09,label+": in %.1f s, not %.1f, and it starts slowly (%.3f of the way in a quarter second)"%[seconds,run.seconds,run.quarter])
	expect(run.seen>=sight,label+": %d%% of the load or more stays in sight"%roundi(run.seen*100))
	return float(carrier.get(field))==to

## One press of Up or Down, stop to stop.
func whole_lift(way: int, label: String, field: String, to: float, seconds: float, sight: float = SEE) -> bool:
	var id: String="up" if way>0 else "down"
	if not await press(carrier,"kit:"+id,label,"Raise" if way>0 else "Lower"):return false
	var ran:=_ran(label,field,to,seconds,await watch(field,to),sight)
	await frames(6)
	expect(not carrier.moving and carrier.jog.is_empty() and carrier.kit.parts.up.lamp_state==1,label+": it stands there, lamp green")
	return ran

## The lever pulled (+1) or pushed (-1) and held, stop to stop.
func whole_drive(way: int, label: String, field: String, to: float, seconds: float, sight: float = SEE) -> bool:
	if not await take(carrier,"drive",label,"Drive"):return false
	await look_to(grip(carrier,"drive")+handle_frame(carrier,"drive").basis.x*way*.5,4)
	var ran:=_ran(label,field,to,seconds,await watch(field,to),sight)
	await frames(2)
	expect(carrier.kit.grab.get("spent",false),label+": the lever kicks back at the stop")
	await let_go();await frames(20)
	return ran

## The ring hauled hand over hand to its stop: 34 degrees a haul, held between.
func whole_tip(way: int, label: String, to: float, sight: float = SEE) -> bool:
	var hauls:=0;var least:=1.0
	while carrier.path!=to and hauls<5:
		hauls+=1
		var from: float=carrier.kit_value("turn")
		if not await take(carrier,"turn","%s, haul %d"%[label,hauls],"Tip"):return false
		await pull(way*34.0,20,92)
		least=minf(least,seen())
		var turned: float=(carrier.kit_value("turn")-from)*way
		await let_go();await frames(4)
		expect(carrier.path==to or absf(turned-34.0)<1.0,"%s, haul %d: as far as the arm reaches (%.1f degrees) %s"%[label,hauls,turned,carrier.blocked_reason])
		expect(not carrier.moving,"%s, haul %d: let go, it holds"%[label,hauls])
	expect(carrier.path==to and hauls==3 and carrier.kit.parts.turn.lamp_state==1,label+": three hauls bring it to its stop, lamp green (%d, path %.3f)"%[hauls,carrier.path])
	expect(least>=sight,label+": %d%% of the load or more stays in sight"%roundi(least*100))
	return carrier.path==to
