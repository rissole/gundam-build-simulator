extends "res://tests/wrong_part_input_test.gd"
## The payoff for finishing something (second playtest, 2026-12-29, PT11): the
## last part of a bench build, then the last screw of the foot, by real input. The
## hall dims, the light runs along the piece, and the hall's own light comes back
## exactly, also when a menu opens in the middle.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const ID := "adapter"
var payoff: Node
var env: Environment
var before: Dictionary

func run() -> void:
	if not await begin("actuator"):finish("PAYOFF_INPUT");return
	bind()
	await piece()
	await succession()
	await quiet()
	game.free();await frames(2)
	if not await begin("foot_sole"):finish("PAYOFF_INPUT");return
	bind()
	await section()
	finish("PAYOFF_INPUT")

func bind() -> void:
	payoff=game.payoff;env=game.get_world_3d().environment
	payoff.cancel();before=light()

## All that lights the hall; the manual's pictures have lamps of their own.
func light() -> Dictionary:
	var found:={"exposure":env.tonemap_exposure,"ambient":env.ambient_light_energy,"sky":env.sky,"background":env.background_color}
	for lamp in game.find_children("*","Light3D",true,false):
		if lamp.get_world_3d()==game.get_world_3d():found[str(game.get_path_to(lamp))]=[lamp.light_energy,lamp.light_color,lamp.visible,lamp.light_cull_mask]
	return found

func copies() -> int:
	return game.find_children("*","MeshInstance3D",true,false).filter(func(mesh):return mesh.material_override is ShaderMaterial and mesh.material_override.shader==payoff.SHADER).size()

## Seconds of play in physics ticks; the darkest the hall was, and how far the band ran.
func watch(seconds: float) -> Dictionary:
	var seen:={"darkest":1.0,"head":-1.0,"brightest":0.0}
	for tick in ceili(seconds*60):
		await physics_frame
		seen.darkest=minf(seen.darkest,env.tonemap_exposure/payoff.bright)
		seen.brightest=maxf(seen.brightest,env.tonemap_exposure/payoff.bright)
		for entry in payoff.running:seen.head=maxf(seen.head,entry.material.get_shader_parameter("head"))
	return seen

func piece() -> void:
	expect(game.automation.suspend_at_station(ID,"prep7").is_empty(),"supplied: the adapter hangs at a bench")
	stages._fill(ID,["FA-205__001"]);await frames(4)
	expect(payoff.running.is_empty() and not payoff.is_processing(),"a part that finishes nothing brings no payoff")
	game.components.collect("fa-205");await frames(4)
	var sid:="FA-205__002"
	for feet in stands(ID,sid):
		driver.stage_pose(sid,feet);await frames(1)
		driver.look(game.components.slot_point(ID,sid));await frames(20)
		driver.click();await frames(1)
		if game.model.milestone(ID,"prepared"):break
	expect(game.model.milestone(ID,"prepared"),"a click fits the last bushing: "+game.hud.toast_label.text)
	await frames(2)
	expect(payoff.running.size()==1 and payoff.running[0].owner==ID and copies()==3,"the light goes on all three pieces: %d"%copies())
	var from: Vector3=game.player.global_position
	driver.key(KEY_S)
	var seen: Dictionary=await watch(1.0)
	driver.key(KEY_S,false)
	expect(game.player.global_position.distance_to(from)>.5,"the player walks on meanwhile: %.2f m"%game.player.global_position.distance_to(from))
	expect(absf(seen.darkest-payoff.DIM)<.02 and seen.head>.2,"the hall dims to %.2f and the band runs"%seen.darkest)
	seen=await watch(1.4)
	expect(seen.head>1.0,"to the far end")
	rests("2.4 s on")

func rests(when: String) -> void:
	var now:=light()
	var changed: Array=now.keys().filter(func(id):return now[id]!=before.get(id))
	expect(changed.is_empty() and now.size()==before.size(),when+" every light is exactly as it was: "+str(changed.map(func(id):return [id,before.get(id),now[id]])))
	expect(copies()==0 and payoff.running.is_empty() and not payoff.is_processing(),when+" nothing of it is left")

func succession() -> void:
	payoff.celebrate(ID);await watch(.8)
	payoff.celebrate("pitch");var seen: Dictionary=await watch(1.0)
	expect(seen.brightest<.5,"a second one soon after keeps the hall dark: %.2f"%seen.brightest)
	payoff.celebrate(ID);await frames(2)
	expect(payoff.running.filter(func(entry):return entry.owner==ID).size()==1,"the same piece again starts over instead of doubling")
	await watch(2.3);rests("after three in a row")
	# In a menu, where a save or a stage is chosen.
	payoff.celebrate(ID);await watch(.6)
	expect(env.tonemap_exposure<payoff.bright,"dark when Esc is pressed")
	driver.tap(KEY_ESCAPE);await frames(2,false)
	expect(game.paused,"the menu opens");rests("in the menu")
	driver.tap(KEY_ESCAPE);await frames(4)
	# The piece goes while it is lit.
	payoff.celebrate(ID);await watch(.4)
	expect(game.model.move_assembly(ID,"held").is_empty(),"picked up while lit");await watch(2.2);rests("picked up")

func quiet() -> void:
	game.staging=true;game._milestone(ID);await frames(4)
	expect(payoff.running.is_empty() and env.tonemap_exposure==payoff.bright,"nothing while a stage is prepared")
	game.staging=false

func section() -> void:
	for step in stages_before_armour():
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	var last: Array=stages._step_slots("foot",["A"])
	# The last page is the outer guard; one of its screws is left to the player.
	var page: Array=game.runtime.definition("foot").manual.filter(func(entry):return entry.title=="Outer guard")[0].objectives[-1].slots
	stages._fill("foot",last.filter(func(sid):return sid!=page[-1]));await frames(6)
	payoff.cancel();before=light()
	var kind: String=game.model.slot_definition("foot",page[-1]).accepts
	game.model.stock_pocket(kind);driver.select_kind(kind);await frames(2)
	for feet in stands("foot",page[-1]):
		driver.stage_pose(page[-1],feet);await frames(1)
		driver.look(game.components.slot_point("foot",page[-1]));await frames(2)
		if game.target.get("sid","")!=page[-1]:continue
		driver.click();await frames(1)
		if game.model.milestone("foot","complete"):break
	expect(game.model.milestone("foot","complete"),"a click fits the foot's last screw: "+game.hud.toast_label.text)
	await frames(3)
	expect(payoff.running.size()==1 and payoff.running[0].owner=="foot" and payoff.running[0].section,"the finished foot gets the longer payoff")
	expect(copies()>20 and copies()<=payoff.MOST_DRAWS,"on at most %d of its pieces: %d"%[payoff.MOST_DRAWS,copies()])
	var seen: Dictionary=await watch(2.4)
	expect(absf(seen.darkest-payoff.DIM)<.02 and seen.head>.5,"dark while the band runs the foot's length")
	await saved()
	await watch(2.2);rests("4.6 s on")

## Saved with the light on, the foot loads finished and unlit.
func saved() -> void:
	var path:="user://payoff-%d.json"%OS.get_process_id()
	expect(not payoff.running.is_empty() and Roundtrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"it saves with the light on")
	var twin: Node=await Roundtrip.boot_isolated(self,path)
	expect(twin.restored_save and twin.model.milestone("foot","complete"),"the finished foot loads")
	expect(twin.payoff.running.is_empty() and twin.payoff.due.is_empty() and twin.get_world_3d().environment.tonemap_exposure==payoff.bright,"what was finished before brings no payoff")
	twin.get_parent().free();Roundtrip.Save.delete(path)

func stages_before_armour() -> Array:
	var jig: Node=game.equipment.get_equipment("foot_jig");var foot_rig: Node=game.equipment.get_equipment("foot_carrier")
	return [func():return stages.jog(jig,"roll+"),func():return stages._foot_fill("foot",["P"]),func():return stages.jog(jig,"roll-"),
		func():return stages.jog(foot_rig,"lift+"),func():return stages.command(jig,"clamps")]
