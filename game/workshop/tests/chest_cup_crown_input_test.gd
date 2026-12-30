extends "res://tests/kit/bed_input.gd"
## Rim and petals supplied. Fetch the crown, its screws and the first rim screw.
func _initialize() -> void:call_deferred("run")

const CUP = "chest_cup"
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_cup"))
	expect(game.model.transfer_supported_assembly(CUP,"cup_rack","cup_trestles").is_empty(),"rim on trestles")
	var pages=game.runtime.definition(CUP).manual
	Staging.fill(game,CUP,pages[1].slots)
	await frames(6)
	game.manual_progress.pin(CUP,2)
	for sid in pages[2].slots:
		await put(CUP,sid)
		if not filled(CUP,sid):finish("CROWN");return
	game.manual_progress.pin(CUP,3)
	var first=pages[3].slots[0]
	await put(CUP,first)
	if filled(CUP,first):await tighten()
	finish("CROWN")

func floors(point: Vector3) -> Array:
	var feet=[]
	for i in 12:
		feet.append(Vector3(-5.5,.04,19.685)+Vector3.BACK.rotated(Vector3.UP,i*TAU/12)*1.0)
	feet.sort_custom(func(a,b):return point.distance_squared_to(a)<point.distance_squared_to(b))
	return feet

func tighten() -> void:
	var tool=game.equipment.get_equipment("cup_tools")
	var point=tool.controls()[0].point
	stand=Vector3.ZERO
	var seen=await aim_from_floor("Tighten",func():return point,func():return target().get("action")=="tighten" and game.automation.access_error().is_empty())
	expect(seen,"tighten offered "+shown())
	if not seen:return
	expect(game.manual_control_guidance.objective.get("command")=="tighten","grip lit")
	driver.click()
	await frames(1)
	for n in 26:
		var event=InputEventMouseMotion.new()
		event.relative=Vector2.RIGHT.rotated(n*TAU/8)*20
		game.automation.send(event)
		await frames(1)
		if n==4:await saves("rim screws",func(other):return is_equal_approx(other.equipment.get_equipment("cup_tools").stroke,tool.stroke) and tool.stroke>0)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(4)
	expect(game.model.milestone(CUP,"ready"),"eight tight "+toast())
	expect(tool.stroke==0.0 and tool.validate(tool.capture()).is_empty(),"extra circles leave no travel")
	tool.apply({"stroke":.169154})
	expect(tool.stroke==0.0 and tool.validate(tool.capture()).is_empty(),"restore clears old travel after screw eight")

func aim(label:String, point:Vector3, feet:Vector3) -> void:
	await super(label,point,feet)
	if (label.contains("H-16100") or label=="Tighten") and not game.crouched:
		driver.tap(KEY_C)
		await frames(20)
		driver.look(point)
		await frames(3)
