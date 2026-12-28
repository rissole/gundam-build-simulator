extends "res://tests/kit/rig_input_section.gd"
## Machine work by real input: left-foot ankle and pitch drive STEP 1, "Raise the core
## prop" (playtest 2026-12-29: the arrow stood over the prop's ghost, 2.5 m from the hand
## chain that raises it). The arrow is on the chain from across the bay, at it and aimed
## at it, on the prop's ghost only while the chain is in hand, and leads off the screen's
## edge, clear of the HUD, whichever way the player turns.
var jig: Node
var guide: Node
var marker: Node

func run() -> void:
	if not await begin("actuator"):return finish("CUE_ARROW_CONTROL_INPUT")
	jig=game.equipment.get_equipment("foot_jig");guide=game.manual_control_guidance;marker=game.manual_cue_marker
	var step: Dictionary=game.manual_progress.tracked()
	expect(step.title=="Raise the core prop" and int(step.index)==1,"the page is STEP 1, Raise the core prop")
	var chain: Vector3=jig.kit.grip_point("prop")
	var ghost: AABB=preload("res://scripts/manual_cue_marker.gd").bounds_of(jig.ghost)
	driver.stage_pose("across the bay",Vector3(chain.x-9,.05,chain.z-1));driver.look(chain);await frames(3)
	expect(jig.ghost.visible and not ghost.grow(.2).has_point(chain),"the prop's ghost shows, away from the chain")
	expect(on(chain) and marker.marker.visible and guide.visible_controls.has(guide.marked),"from across the bay the arrow is on the glowing hand chain: %s, chain %s"%[marker.pointed,chain])
	await turned(chain)
	if await approach(jig,"kit:prop","K01 core prop"):
		await frames(3)
		expect(on(jig.kit.grip_point("prop")) and marker.marker.visible,"at the chain and aimed at it, the arrow is still there: "+str(marker.pointed))
		var links: Rect2=marker._drawn(preload("res://scripts/manual_cue_marker.gd").bounds_of(guide.marked))
		expect(links.has_area() and not marker.marker.covers().intersects(links) and not marker.marker.covers().intersects(game.hud.target_panel.get_global_rect()),"beside the chain %s and its prompt, over neither: %s"%[links,marker.marker.covers()])
		driver.key(KEY_E);await frames(3)
		expect(game.desktop_input.held_control().get("kit_id","")=="prop" and marker.pointed is Vector3 and ghost.has_point(marker.pointed),"the chain in hand, the arrow is on the prop's ghost: %s in %s"%[marker.pointed,ghost])
		expect(marker.marker.visible or marker.edge_arrow.visible,"in view, or the way to it is")
		await haul(KEY_S,25)
		expect(jig.prop_stop()=="between" and ghost.has_point(marker.pointed),"hauled part way, it stays on the ghost")
		await let_go();await frames(3)
		expect(on(jig.kit.grip_point("prop")),"let go part way, it is back on the chain: "+str(marker.pointed))
		driver.key(KEY_E);await frames(1);driver.key(KEY_S)
		for tick in 900:
			await frames(1)
			if jig.prop_stop()=="prep":break
		driver.key(KEY_S,false);await let_go();await frames(20)
		var now: Dictionary=game.manual_progress.tracked()
		expect(jig.prop_stop()=="prep" and (now.title!=step.title),"raised to PREP, the manual goes on: "+str(now.title))
	await between_two()
	finish("CUE_ARROW_CONTROL_INPUT")

func on(at: Vector3) -> bool:return marker.pointed is Vector3 and marker.pointed.is_equal_approx(at)

## STEP 12, Roll pins: walked up to with the gaze held midway between the two retainers' places,
## alike and as near (2026-12-29: the arrow went from one to the other 38 times).
func between_two() -> void:
	var walk=preload("res://tests/kit/manual_walk.gd").new(game)
	await walk.walk("actuator",9999,12,1);walk.close();await frames(3)
	var step: Dictionary=game.manual_progress.tracked()
	expect(step.title=="Roll pins" and int(step.index)==12,"the page is STEP 12, Roll pins: "+str(step.title))
	for kind in ["washer","h-24060","h-24070"]:game.components.collect(kind)
	var shelf: Vector3=game.storage.aim_point(game.bins["fa-209"])
	await driver.stage_aim("at the retainers' shelf",shelf,Vector3(shelf.x+1.3,.05,shelf.z));await frames(3)
	driver.tap(KEY_E);await frames(6)
	var goals: Array=game.manual_placement_guidance.placements()
	expect(goals.size()==2 and game.manual_placement_guidance.sources.is_empty(),"a retainer in hand, its two places glow: "+str(goals.map(func(goal):return goal.sid)))
	if goals.size()!=2:return
	var seats: Array=goals.map(func(goal):return game.components.slot_point(goal.owner,goal.sid))
	var middle: Vector3=(seats[0]+seats[1])*.5
	driver.stage_pose("across the bay",Vector3(middle.x+9.2,.05,seats[0].z));driver.look(middle);await frames(3)
	var marks: Array=[marker.pointed];var aims:=0;var was:="";var colours:=0;var colour: Color=marker.marker.color
	driver.key(KEY_W)
	for tick in 600:
		await frames(1);driver.look(middle)
		var sid:=str(game.target.get("sid",""))
		if sid!=was:aims+=1;was=sid
		if marks[-1]!=marker.pointed:marks.append(marker.pointed)
		if marker.marker.color!=colour:colours+=1;colour=marker.marker.color
		if game.player.global_position.x-middle.x<1.4:break
	driver.key(KEY_W,false);await frames(3)
	print("BETWEEN aim changed ",aims," times, arrow at ",marks," colours ",colours," end ",game.player.global_position)
	expect(marks.size()<=2 and marks.all(func(at):return at in seats),"walked in midway between them, the arrow moves once at most, while the aim changes %d times: %s"%[aims,marks])
	expect(colours<=2,"nor does its colour flicker (%d changes)"%colours)
	driver.look(seats[1] if marker.pointed==seats[0] else seats[0]);await frames(2)
	expect(game.target.get("type","")=="component" and marker.pointed==game.components.slot_point(game.target.owner,game.target.sid),"aimed straight at the other, the arrow is on it at once: "+str(marker.pointed))

## Turned right round on the spot by the mouse, looking level, up and down: the cone or the
## edge arrow shows in every frame, never both, and the arrow is whole on screen, off the
## crosshair, the step panel, the prompt and the pocket bar.
func turned(chain: Vector3) -> void:
	var view: Rect2=game.camera.get_viewport().get_visible_rect()
	var eye: Vector3=game.camera.global_position
	var dark:=0;var both:=0;var edged:=0;var flips:=0;var right:=false
	var over: Dictionary={}
	game.hud.present_target("Hand chain","E","Haul",Vector2(view.size.x*.75,view.get_center().y),true)
	var prompt: Rect2=game.hud.target_panel.get_global_rect()
	expect(game.hud.manual.is_visible_in_tree() and prompt.has_area(),"the step panel and a prompt are up")
	for pitch in [0.0,.6,-.7]:
		for turn in 72:
			driver.look_angles(turn*TAU/72+.01,pitch);await frames(1)
			var cone: bool=marker.marker.visible;var edge: bool=marker.edge_arrow.visible
			if cone and edge:both+=1
			if not cone and not edge:dark+=1
			if not edge:continue
			edged+=1
			var reach: float=marker.edge_arrow.reach()
			var box:=Rect2(marker.edge_arrow.position,Vector2.ZERO).grow(reach)
			var hits: Dictionary={"screen edge":not view.encloses(box.grow(-.5)),"crosshair":box.has_point(view.get_center()),"step panel":box.grow(-1).intersects(game.hud.manual.get_global_rect()),
				"prompt":game.hud.target_panel.visible and box.grow(-1).intersects(game.hud.target_panel.get_global_rect()),"pocket bar":box.intersects(game.hud.pocket_bar.action_bar.get_global_rect())}
			for name in hits:
				if hits[name]:over[name]=int(over.get(name,0))+1
	expect(edged>100 and dark==0 and both==0,"turning right round, the cone or the edge arrow shows, never both (%d edge, %d neither, %d both)"%[edged,dark,both])
	expect(over.is_empty(),"the edge arrow is whole on screen and off the HUD: "+str(over))
	# A prompt where the arrow over the chain would stand: it points from another side.
	driver.look(chain);await frames(2)
	var stood: Rect2=marker.marker.covers()
	game.hud.present_target("Hand chain","E","Haul",stood.position,true);game.hud.target_panel.global_position=stood.position
	var in_way: Rect2=game.hud.target_panel.get_global_rect()
	marker.clear();guide.update()
	expect(marker.marker.visible and in_way.intersects(stood) and not marker.marker.covers().intersects(in_way),"a prompt over the arrow's place %s moves it aside: %s"%[in_way,marker.marker.covers()])
	expect(marker.edge_arrow.length>=view.size.y*.08,"it is %.0f px long on a %.0f px view (25 before)"%[marker.edge_arrow.length,view.size.y])
	# Straight behind, a small turn to either side: it keeps its side.
	var away: Vector3=eye-chain
	var back: float=atan2(-away.x,-away.z)
	driver.look_angles(back);await frames(2)
	right=marker.edge_arrow.position.x>view.get_center().x
	for turn in [.1,-.1,.12,-.12,.05,-.08]:
		driver.look_angles(back+turn);await frames(1)
		if (marker.edge_arrow.position.x>view.get_center().x)!=right:flips+=1
	expect(flips==0,"with the chain straight behind, the arrow keeps its side as the player sways (%d flips)"%flips)
