extends "res://tests/chest_ribs_hand_input_test.gd"
## Use the real drawer, hand and mouse for these pages only.
func pages() -> Array:return ["Neck cable","The first plug"]
func named() -> String:return "CHEST_DOCK_PLUG_INPUT"

func floors(point: Vector3) -> Array:
	var found: Array = []
	for radius in [1.25,1.6,.85,1.9]:
		for turn in 16:
			var at: Vector3 = point*Vector3(1,0,1)+Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)*radius
			at.y = .25 if absf(at.x+7.4)<1.5 and at.z>9 and at.z<12 else .05
			found.append(at)
	return found

func stage() -> String:return "chest_dock_cables"
func first_page() -> String:return "Neck cable"

func span() -> Vector2i:return Vector2i(0,9999)
func start_index(manual: Array) -> int:return manual.find_custom(func(row):return row.title==first_page())
func prepare() -> void:pass

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop(stage()))
	trolley = game.equipment.get_equipment("parts_trolley")
	chest_lift = game.equipment.get_equipment("chest_lift")
	prepare()
	var threads: Node = game.equipment.get_equipment("thread_wind")
	var manual: Array = game.runtime.definition(BASE).manual
	for index in range(start_index(manual),manual.size()):
		var page: Dictionary = manual[index]
		if page.title not in pages():
			Staging.fill(game,BASE,page.slots)
			for sid in page.slots:threads.supplied(BASE,sid)
			continue
		await frames(5)
		var current := -1
		for row in page.objectives:
			if row.get("machine","")=="chest_lift":
				var post: Vector3=chest_lift.boom.global_position
				await aim("the pendant",button("Up"),Vector3(post.x+.1,.05,post.z-1.6))
				driver.key(KEY_E);await frames(5)
				expect(chest_lift.way==1,"held Up starts the lift")
				driver.key(KEY_E,false);await frames(3)
				preload("res://scripts/build_stages.gd").new(game).supply_chest_height(chest_lift,"up")
				await frames(4)
				expect(chest_lift._at_stop(1),"raise the chest: "+chest_lift.blocked_reason)
			elif row.get("machine","")=="chest_stands":
				var stands: Node=game.equipment.get_equipment("chest_stands")
				if not stands._up():
					var pedal: Vector3=stands.pedal.global_position
					await aim("pedal",pedal,pedal*Vector3(1,0,1)+Vector3(.65,.05,-.6))
					driver.tap(KEY_E)
					await frames(4)
					expect(stands.way==1,"the pedal raises the stands")
					var stopped:=preload("res://scripts/build_stages.gd").new(game).settle(stands)
					expect(stopped.is_empty() and stands._up(),"raise the stands "+stopped)
					await frames(3)
			elif row.op == "fit":
				if current<0 and span().x>0:
					var prefix: Array=page.slots.slice(0,span().x)
					Staging.fill(game,BASE,prefix)
					expect(prefix.all(func(sid):return filled(BASE,sid)),"supply the earlier pieces")
				for sid in row.slots:
					current=page.slots.find(sid)
					if current>=span().y:break
					if current<span().x:continue
					await put(BASE,sid)
					if not filled(BASE,sid):finish(named());return
			elif current>=span().x and current<span().y:
				var key: String = row.completed_by.state.keys()[0].trim_prefix("wound:")
				var reached := await aim_from_floor(key,func():return threads._spot(key),func():return target().get("action","")=="wind:"+key and game.targeting.offered_key=="Hold E")
				expect(reached,"reach "+key)
				if not reached:finish(named());return
				driver.key(KEY_E);await frames(4)
				if row.command in ["pull","across","slide","press","squeeze","drive"]:
					await stroke(threads,key,row.command)
				else:
					if stage()=="chest_dock_cage":await driver.circle(float(threads.places[key].spec.turns)+.5,90,16)
					else:await driver.circle(float(threads.places[key].spec.turns)+.5)
				driver.key(KEY_E,false);await frames(5)
				expect(threads.home[key]==1.0,key+" at "+str(threads.home[key]))
				if threads.home[key]!=1.0:finish(named());return
		if span().y>=page.slots.size():expect(page_done(BASE,index),page.title+" complete")
		if page.title==pages().back():break
	await saves(pages().back())
	finish(named())

func move_mouse(motion: Vector2) -> void:
	var event:=InputEventMouseMotion.new()
	event.relative=motion
	game.automation.send(event)
	await frames(2)

func stroke(threads: Node,key: String,command: String) -> void:
	var pixels: float={"drive":85,"press":100,"squeeze":130,"across":150,"pull":220,"slide":220}[command]
	var way: Vector2={"drive":Vector2.DOWN,"press":Vector2.DOWN,"squeeze":Vector2.RIGHT,"across":Vector2.RIGHT*float(threads.places[key].spec.get("side",1))}.get(command,Vector2.UP)
	expect(threads.home[key]==0.0,key+" holding still")
	await move_mouse(way)
	expect(is_equal_approx(threads.home[key],1.0/pixels),key+" one pixel")
	await move_mouse(way*(pixels*.5-1))
	expect(is_equal_approx(threads.home[key],.5),key+" half stroke")
	await move_mouse(-way*pixels*.1)
	driver.key(KEY_E,false)
	await frames(3)
	expect(is_equal_approx(threads.home[key],.4),key+" reverse and release")
	var saved: Dictionary=JSON.parse_string(JSON.stringify(threads.capture()))
	expect(threads.validate(saved).is_empty(),key+" valid partial save")
	threads.home[key]=0.0
	threads.apply(saved)
	expect(is_equal_approx(threads.home[key],.4),key+" partial load")
	var reached:=await aim_from_floor(key,func():return threads._spot(key),func():return target().get("action","")=="wind:"+key and game.targeting.offered_key=="Hold E")
	expect(reached,key+" take hold again")
	driver.key(KEY_E)
	await frames(3)
	await move_mouse(way*(pixels*.6-1))
	expect(is_equal_approx(threads.home[key],1.0-1.0/pixels),key+" one pixel left")
	await move_mouse(way*1.01)
