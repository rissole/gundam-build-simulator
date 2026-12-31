extends "res://tests/chest_rails_chairs_input_test.gd"
func named() -> String:return "CHEST_RAILS_GAUGE_INPUT"
func pages() -> Array:return ["The round gauge"]

func frame_number() -> int:return 0

func run() -> void:
	started=Time.get_ticks_msec()
	adopt(await boot_workshop(stage()))
	prepare()
	await frames(6)
	var gauge: Node=game.equipment.get_equipment("dock_gauge")
	for i in 5*frame_number():gauge.supplied_command(gauge.current)
	await frames(3)
	var start: int=gauge.index
	var end: int=1 if start==0 else start+5
	for i in range(start,end):
		var key: String=gauge.current
		var before: float=gauge.depth()
		var entries: Array=gauge.controls()
		expect(not entries.is_empty(),"control for "+key)
		if entries.is_empty():break
		if gauge.screws.get(key)=="H-10060__CH014":
			var entry: Dictionary=entries[0]
			expect(not game.targeting.can_see(entry.point,entry.allowed,entry.allow_body_hit,.065,Vector3(-9.343,.921,9.257)),"nose arm hides the second head")
		var reached:=await aim_from_floor(key,func():return entries[0].point,func():return target().get("controller")==gauge and target().get("action")==key and game.targeting.offered_key=="Hold E")
		expect(reached,"reach "+key+" "+shown())
		if not reached:break
		driver.key(KEY_E)
		await frames(3)
		if key=="push":
			var rail: Node3D=game.runtime.node("dock_narrow")
			var x:=rail.global_position.x
			await move_mouse(Vector2.UP*155)
			expect(gauge.caught and gauge.progress>0 and gauge.progress<.2,"the loose chair binds")
			expect(target().verb=="Pull back" and gauge.contacts.all(func(c):return c.visible),"both keys light and cue reverses under E")
			expect(not game.equipment.get_equipment("chest_lift").action_error("down").is_empty(),"the gauge blocks lowering")
			await saves("gauge binding",func(twin):
				var copy: Node=twin.equipment.get_equipment("dock_gauge")
				return copy.caught and is_equal_approx(copy.depth(),gauge.depth()) and copy.carriage.global_position.distance_to(gauge.carriage.global_position)<.00001)
			await move_mouse(Vector2.DOWN*20)
			expect(target().verb=="Push" and gauge.spring>0,"cue reverses on release under E")
			await frames(23)
			expect(gauge.aligned and is_equal_approx(absf(rail.global_position.x-x),.002),"ease back to centre the rails")
			await move_mouse(Vector2.UP*265)
			expect(is_equal_approx(gauge.depth(),-.53),"the pilot reaches the socket")
			var hand: Node=game.equipment.get_equipment("seat_work")
			var eye: Node3D=hand._mesh("dock_nose","CH-174__001")
			var rest: Transform3D=game.runtime.local_slot_pose("dock_nose","CH-174__001",false)
			expect(eye!=null and is_equal_approx(rest.origin.z-eye.position.z,.065),"the pilot opens the shutter")
		elif key.begins_with("back"):
			await move_mouse(Vector2.DOWN*60)
			expect(gauge.depth()>before and gauge.index==i,"part withdrawal")
			await move_mouse(Vector2.DOWN*60)
		else:
			await driver.circle(1.25,90,16)
		driver.key(KEY_E,false)
		await frames(4)
		expect(gauge.index==i+1,key+" completes at "+str(game.camera.global_position)+" progress "+str(gauge.progress))
		if gauge.index!=i+1:break
	expect(gauge.index==end,"gauge stops at the right frame")
	if end==gauge.order.find("feed"):expect(not gauge.in_dock() and not gauge.visible,"gauge clear")
	await saves(first_page())
	finish(named())
