extends "res://tests/kit/floor_hoist_section.gd"
## A piece fetched off a rack by the floor hoist, by real input: rolled in before it, hooked on, lifted free, driven out
## (out(), the test's own way) and stood on the floor, touching nothing. Supplied: the hoist before the rack, facing it,
## and the walks round it.
## How far it has to roll in.
var roll:=1.5
var deepest:=0.0
var said: Array[String]=[]

func watch() -> void:
	if not hoist.load_uid.is_empty() and not hoist.seated:deepest=maxf(deepest,hoist._load_depth(hoist._hang()))
	if not hoist.blocked_reason.is_empty() and not said.has(hoist.blocked_reason):said.append(hoist.blocked_reason)

func over() -> float:return hoist._flat(hoist._stands(uid).origin-hoist.hook()).length()
func beside() -> Vector3:return hoist.to_global(Vector3(-.85,0,-.75))

## Drives it clear of the rack with the load on the hook.
func out() -> void:pass

func fetched(piece: String, into: Vector3) -> void:
	uid=piece;said.clear();deepest=0.0
	var eyes_at: Vector3=hoist._stands(uid).origin
	var kind: String=game.model.items[uid].kind;var left: int=game.model.count_at(kind,"bin")
	expect(hoist.waiting.has(uid),"%s waits for the hoist: %s"%[uid,hoist.waiting.keys()])
	# The hook hangs before the machine's own origin: stand it so that it has that far to roll.
	var facing:=Basis.looking_at(into,Vector3.UP)
	hoist.height=float(hoist.data.hook[0]) # from the bottom, wherever the save left it
	hoist._stand(Transform3D(facing,Vector3.ZERO));await frames(2)
	var hook: Vector3=hoist.hook();hook.y=0
	hoist._stand(Transform3D(facing,Vector3(eyes_at.x,0,eyes_at.z)-hook-into*roll));await frames(4)
	expect(hoist._depth(hoist.global_transform)==0.0,uid+": the ground before the rack is clear "+str(hoist._met))
	await pump(func():return hoist.height>eyes_at.y+maxf(.12,hoist._reach(uid)-hoist._give(uid)),60)
	await push(KEY_W,func():return over()<hoist.BESIDE*.6 or not said.is_empty())
	expect(over()<hoist.BESIDE and said.is_empty(),"%s: rolled in, the hook is %.2f m beside the eyes %s"%[uid,over(),said])
	expect(hoist._under()==uid,"%s is what the hook is over: %s"%[uid,hoist._under()])
	if hoist._hook_error(uid).begins_with("Lower"):await let_down(func():return hoist._hook_error(uid).is_empty())
	await hook_on(beside())
	expect(game.model.count_at(kind,"bin")==left-1,uid+" is off the rack's stock")
	var low: float=hoist.height
	await pump(func():return hoist.height>low+.16 or not said.is_empty(),30)
	expect(not hoist.seated and said.is_empty(),"%s hangs free: %s"%[uid,said])
	await out()
	await ticks(60)
	expect(deepest==0.0,"%s touched nothing on its way: %.4f"%[uid,deepest])
	await let_down(func():return hoist.seated)
	await unhook(beside())

func yaw() -> float:return wrapf(hoist.global_rotation.y,-PI,PI)
func moves(code: Key, metres: float, what: String) -> void:
	var from: Vector3=hoist.global_position
	await push(code,func():return hoist.global_position.distance_to(from)>metres or not said.is_empty())
	expect(hoist.global_position.distance_to(from)>metres and said.is_empty(),"%s: %s, %.2f m %s"%[uid,what,hoist.global_position.distance_to(from),said])
func turns(code: Key, angle: float, what: String) -> void:
	var from:=yaw()
	await push(code,func():return absf(wrapf(yaw()-from,-PI,PI))>angle or not said.is_empty())
	expect(absf(wrapf(yaw()-from,-PI,PI))>angle and said.is_empty(),"%s: %s, %.2f rad %s"%[uid,what,absf(wrapf(yaw()-from,-PI,PI)),said])
