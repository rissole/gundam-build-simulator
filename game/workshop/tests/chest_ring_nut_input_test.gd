extends "res://tests/chest_posts_input_test.gd"
## The neck's ring nut by real input: put into the spoke's thread and wound home with the mouse circled, crouched beside
## the trestles and looking up between the webs. Until it is home the lock screw waits. The rest is supplied.
const NEST := "chest_nest"
const NUT := "CH-358__001"

func run() -> void:
	if not await start("chest_neck"):finish_as("CHEST_RING_NUT_INPUT");return
	bind();threads=game.equipment.get_equipment("thread_wind");driver=PlayerDriver.new(game)
	Staging.fill(game,"chest_gear",game.runtime.definition("chest_gear").slots.keys())
	var manual: Array=game.runtime.definition(NEST).manual;var page: int=manual.size()-1
	for before in page:Staging.fill(game,NEST,manual[before].slots)
	await frames(6)
	Staging.fill(game,NEST,[NUT]);await frames(6)
	var name:=NEST+"."+NUT;var after: String=manual[page].slots.back()
	# As a hand leaves it: a supplied one is wound home already.
	threads.home[name]=0.0;threads._draw(name);game.model.changed.emit();await frames(4)
	var seat: Vector3=(game.assembly_node(NEST).global_transform*game.runtime.local_slot_pose(NEST,NUT,false)).origin
	var piece: Node3D=threads._piece(name)
	expect(absf(seat.y-piece.global_position.y-.05)<.002,"on the first thread it hangs .05 under its seat: %.3f"%(seat.y-piece.global_position.y))
	expect(game.equipment.slot_state_error(NEST,after)=="Screw on the ring nut","the lock screw waits until it is home: "+game.equipment.slot_state_error(NEST,after))
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("command","")=="wind","the manual asks for it to be screwed on: "+str(row).left(200))
	var stands: Array=stood_round(seat)
	await answers(name,stands,"standing","Crouch")
	driver.tap(KEY_C);await frames(20)
	await answers(name,stands,"crouched","Stand up")
	var from: Array=[]
	for feet in stands:
		await driver.stage_aim("the nut from below",threads._spot(name),feet);await frames(3)
		driver.look(threads._spot(name));await frames(2)
		if game.target.get("action","")=="wind:"+name and game.targeting.offered_key=="Hold E":from.append(feet)
	expect(from.size()>=4,"crouched, it is offered from %d of %d stands on the floor round it: %s"%[from.size(),stands.size(),game.hud.target_label.text])
	print("offered from ",from.map(func(feet):return (feet-seat).snapped(Vector3.ONE*.01)))
	if from.is_empty():finish_as("CHEST_RING_NUT_INPUT");return
	await looked_at(name,from[from.size()/2])
	expect(threads.arrows.ghost.visible and threads.arrows.ghost.get_child_count()==3,"arrowheads show which way: %d"%threads.arrows.ghost.get_child_count())
	var arrow: Transform3D=threads.arrows.ghost.get_child(1).global_transform.orthonormalized()
	var before: Vector3=piece.global_basis.x;var low: float=piece.global_position.y
	driver.key(KEY_E);await frames(2)
	await driver.circle(.3,60,72)
	var out: Vector3=(arrow.origin-piece.global_position).slide(Vector3.UP).normalized()
	expect(arrow.basis.x.dot(Vector3.UP.cross(out))>.5 and before.cross(piece.global_basis.x).y>0.0 and piece.global_position.y>low+.0025,"clockwise from below, as they point, it goes up: %.3f"%(piece.global_position.y-low))
	driver.key(KEY_E,false);await frames(4)
	expect(threads.home[name]>.05 and threads.home[name]<1.0,"let go, it stays: %.2f"%threads.home[name])
	await looked_at(name,from[from.size()/2])
	driver.key(KEY_E);await frames(2)
	for i in 12:
		if threads.home[name]==1.0:break
		await driver.circle(1.0)
	driver.key(KEY_E,false);await frames(4)
	expect(threads.home[name]==1.0 and threads._piece(name).global_position.distance_to(seat)<.002,"it draws the spoke tight: %.2f"%threads.home[name])
	expect(threads.controls().is_empty() and not threads.arrows.ghost.visible,"and is no more offered")
	expect(game.equipment.slot_state_error(NEST,after).is_empty(),"now the lock screw goes in: "+game.equipment.slot_state_error(NEST,after))
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as("CHEST_RING_NUT_INPUT")

## Wherever they stand round it, the nut glows and an aim at it is answered: it turns, or a word how to come to see it.
func answers(name: String, stands: Array, how: String, word: String) -> void:
	var guide: Node=game.manual_control_guidance;var silent: Array=[];var dark: Array=[];var said: Array=[]
	for i in range(0,stands.size(),5):
		await looked_at(name,stands[i]);await frames(20)
		var line: String="Hold E" if game.targeting.offered_key=="Hold E" else game.hud.target_label.text.get_slice("\n",1)
		if line.is_empty():silent.append(stands[i])
		elif not said.has(line):said.append(line)
		# In hand's reach and aimed at, its outline is the pickup's.
		if guide.on_foot_mark()!=threads._piece(name) or not (line=="Hold E" or threads._piece(name) in guide.visible_controls):dark.append(stands[i])
	expect(silent.is_empty() and word in said,"%s, it answers wherever they stand: %s, silent at %s"%[how,said,silent])
	expect(dark.is_empty(),"%s, it glows wherever they stand: %s"%[how,dark])

func looked_at(name: String, feet: Vector3) -> void:
	await driver.stage_aim("the nut from below",threads._spot(name),feet);await frames(3)
	driver.look(threads._spot(name));await frames(4)
