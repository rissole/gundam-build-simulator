extends "res://tests/kit/floor_hoist_section.gd"
## The floor hoist at rack B1's hoist bay (tools/chest_racks.py), by real input from its home
## just before it. Its arm pumped up clear, it is rolled in between the rear feet and the deck
## over them; the upper foot comes off the rack, is drawn out and stood on the floor, touching
## nothing on its way, and the hoist is turned and driven away. The second foot, which goes
## into the chest turned over, lies so and hangs by the eyes on its other face. The arm under
## the deck and the hook against a post stop it, each with its reason. Supplied: the hoist
## back at its home, and the walks round it.
const FEET:=["CH-107__001","CH-107__002"]
const PLATE:="CH-363__001"
## The bay's front, and the underside of its beam.
const FRONT:=-10.05
const BEAM:=1.24
## The deepest the hanging foot has stood in anything, how far it came, and what the hoist said.
var deepest:=0.0
var said: Array[String]=[]
var home: Transform3D

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST_RACK");return
	hoist=game.equipment.get_equipment("floor_hoist");home=hoist.global_transform;uid=FEET[0]
	await frames(5)
	await all_carried()
	offered();quick()
	await too_high()
	await in_and_up();await out_and_down();await away()
	uid=FEET[1];hoist._stand(home);await frames(4)
	await in_and_up();await out_and_down()
	await against_post()
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_RACK")

func watch() -> void:
	if not hoist.load_uid.is_empty() and not hoist.seated:deepest=maxf(deepest,hoist._load_depth(hoist._hang()))
	if not hoist.blocked_reason.is_empty() and not said.has(hoist.blocked_reason):said.append(hoist.blocked_reason)

func over() -> float:return hoist._flat(hoist._stands(uid).origin-hoist.hook()).length()
## Beside the hoist's mast, where the eyes in the bay can be aimed at.
func beside() -> Vector3:return hoist.to_global(Vector3(-.85,0,-.75))

func offered() -> void:
	expect(hoist._depth(home)==0.0 and home.origin.distance_to(Vector3(-8.4,0,24.63))<.001,"its home before the rack is clear: "+str(hoist._met))
	expect(hoist.waiting.has(FEET[0]) and hoist.waiting.has(PLATE),"it can take the upper foot and the plate: "+str(hoist.waiting.keys()))
	expect(game.model.machine_takes("ch-363"),"the shelf says what takes the plate")
	# What it can't reach from above another machine has to bring, or the shelf says nothing.
	var beyond: Array=game.model.support_definitions.floor_hoist.out_of_reach
	expect(hoist._shelf_part("ch-222")!=null and not hoist.waiting.has("CH-222__001") and beyond.has("ch-222"),"the shoulder block's shelf has no room over it: "+str(beyond))
	expect(game.model.support_definitions.parts_trolley.parts.has("ch-222") and game.model._machine_move("Lift","ch-222").contains("parts trolley"),"so the parts trolley fetches it")
	for kind in beyond:
		var brought: bool=game.model.support_definitions.parts_trolley.parts.has(kind)
		expect(game.model.machine_takes(kind)==brought and (not brought or game.model._machine_move("Lift",kind).contains("parts trolley")),kind+"'s shelf points to the parts trolley, or to nothing: "+game.model._machine_move("Lift",kind))

## Every change of the model asks it what is on the shelves: that may not cost a part of a frame.
func quick() -> void:
	var times: Array=[]
	for i in 21:
		var from:=Time.get_ticks_usec();hoist._reconcile();times.append((Time.get_ticks_usec()-from)/1000.0)
	times.sort()
	expect(times[10]<1.0,"a change of the model costs it %.2f ms"%times[10])

## The way each copy goes into the chest: the first as it is drawn, the second turned over about its own z.
func upright() -> bool:
	var up: Vector3=hoist.bodies[uid].get_node("Part").global_basis.y
	return up.y>.99 if uid==FEET[0] else up.y<-.99

## Pumped up level with the deck, the arm can't go in: the bar and the foot both say to lower it, and that is enough.
func too_high() -> void:
	said.clear();await pump(func():return hoist.height>.99)
	await push(KEY_W,func():return not said.is_empty(),300)
	expect(said==["Lower the hook"] and told(said[0]),"too high, the arm stops at the rack and says to lower it: "+str(said))
	expect(game.manual_control_guidance._lit_entries({}).map(func(entry):return entry.action)==["lower"],"the lowering knob glows")
	expect(over()>hoist.BESIDE and hoist._hook_error(uid)=="Lower the hook","the foot asks for the same: "+hoist._hook_error(uid))
	said.clear();await let_down(func():return hoist.height<.8)
	expect(hoist.height<.8 and said.is_empty(),"it goes down there: %.2f %s"%[hoist.height,said])
	await push(KEY_W,func():return over()<hoist.BESIDE,300)
	expect(over()<hoist.BESIDE and said.is_empty(),"and rolls in, %.2f m from the eyes %s"%[over(),said])
	hoist._stand(home);await frames(4)

func in_and_up() -> void:
	said.clear();deepest=0.0
	var left: int=game.model.count_at("ch-107","bin");var stood: Vector3=hoist._stands(uid).origin
	var shown: Transform3D=hoist._shelf_part("ch-107").global_transform
	await pump(func():return hoist.height>.75)
	await push(KEY_W,func():return hoist.hook().x<stood.x+.05)
	expect(over()<hoist.BESIDE and said.is_empty(),"rolled in from its home, the hook is %.2f m beside the eyes %s"%[over(),said])
	expect(hoist._under()==uid,"of the foot and the plate above it, the hook is at the foot")
	if hoist._hook_error(uid).begins_with("Lower"):await let_down(func():return hoist._hook_error(uid).is_empty())
	await hook_on(beside())
	expect(game.model.items[uid].location=="support:floor_hoist" and game.model.count_at("ch-107","bin")==left-1,"the foot is off the rack's stock")
	expect(upright(),"it lies the way up it goes into the chest")
	expect((hoist.bodies[uid].get_node("Part").global_transform.origin as Vector3).distance_to(shown.origin)<.02 and hoist.bodies[uid].get_node("Part").global_basis.is_equal_approx(shown.basis),"where the rack showed it, as it lay")
	await pump(func():return not said.is_empty(),4)
	expect(said==["Blocked by the chest rack"] and told(said[0]),"the arm stops under the beam and says why: "+str(said))
	expect(game.manual_control_guidance._lit_entries({}).map(func(entry):return entry.action)==["push"],"the push bar glows")
	expect(hoist.height+.30<BEAM and not hoist.seated and hoist._gap()>.02,"the foot hangs %.3f m over what it lay on"%hoist._gap())
	said.clear()

func out_and_down() -> void:
	var from: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(from)>1.25)
	expect(hoist.global_position.distance_to(from)>1.2 and said.is_empty(),"drawn back %.2f m out of the bay %s"%[hoist.global_position.distance_to(from),said])
	await ticks(240)
	expect(deepest==0.0,"it touched nothing on its way: %.4f"%deepest)
	await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(hoist.laid[uid].origin.y-.08)<.01,"let down, it stands on the floor: %.3f"%hoist.laid[uid].origin.y)
	await unhook(beside())
	expect(upright(),"the same way up")
	if uid==FEET[0]:
		var next: Transform3D=hoist._stands(FEET[1])
		expect(hoist.waiting.has(FEET[1]) and absf(next.origin.y-.36)<.002 and (hoist._slung(FEET[1]).affine_inverse()*Vector3.ZERO).y<0,"the rack offers the next foot, by the eyes on its other face")

## With the foot on the floor, the usual 1.15 m stance would put the
## operator's heels in C2. Take the bar a little closer for the first turn.
func behind() -> Vector3:
	if hoist.laid.has(FEET[0]) and hoist.global_position.x > -7.6:
		return hoist.to_global(Vector3(0,0,1.0))
	return super()

## Start the turn before backing so the operator clears C2. Pull forward
## again to leave room for the handles to swing past the stored chest.
func away() -> void:
	said.clear()
	await pump(func():return hoist.height>hoist._stands(uid).origin.y+hoist._reach(uid)+.1)
	await push(KEY_D,func():return absf(wrapf(hoist.global_rotation.y-home.basis.get_euler().y,-PI,PI))>.87)
	var from: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(from)>.5)
	expect(hoist.global_position.distance_to(from)>.5 and said.is_empty(),"backs along the aisle: "+str(said))
	from=hoist.global_position
	await push(KEY_W,func():return hoist.global_position.distance_to(from)>.30)
	await push(KEY_D,func():return absf(wrapf(hoist.global_rotation.y-home.basis.get_euler().y,-PI,PI))>1.4)
	expect(absf(wrapf(hoist.global_rotation.y-home.basis.get_euler().y,-PI,PI))>1.4 and said.is_empty(),"turned clear of the foot and C2: "+str(said))
	from=hoist.global_position
	await push(KEY_W,func():return hoist.global_position.distance_to(from)>1.5)
	expect(hoist.global_position.distance_to(from)>1.45 and said.is_empty(),"turned, it drives off %.2f m from %s, nothing in its way %s"%[hoist.global_position.distance_to(from),from,said])
	# The foot goes on to the chest: out of the second one's way.
	hoist.laid[uid].origin.x=-5.0;hoist.laid[uid].origin.z+=3.0;hoist._reconcile()

## The hook run against a post stops the hoist, and it says of what to clear it.
func against_post() -> void:
	hoist.laid[uid].origin.x=-5.0;hoist.laid[uid].origin.z-=2.0;hoist._reconcile()
	var post: float=game.storage.racks.data.hoist_bay[1]-.03
	hoist._stand(Transform3D(home.basis,Vector3(home.origin.x+.4,0,post)));await frames(4)
	said.clear()
	await push(KEY_W,func():return not said.is_empty(),200)
	var short: float=hoist.hook().x-.06-FRONT
	expect(short>-.05 and short<.06,"the hook stops %.3f m before the post"%short)
	expect(said==["Blocked by the chest rack"] and told(said[0]),"and says why: "+str(said))

## Whatever waits for the hoist, on racks and shelves, lies on something solid: hooked on, it hangs on nothing yet, and
## free once it is up. Each is taken as the hook takes it, so that its own stock is gone from under it, and put back.
func all_carried() -> void:
	var was: Dictionary=hoist.capture();var afloat:=[];var caught:=[]
	var asked: Array=hoist.waiting.keys()
	var reached: int=hoist._copies().size()-game.model.support_definitions[hoist.SUPPORT].out_of_reach.size()
	for one in asked:
		hoist.laid[one]=hoist.waiting[one];hoist._take(one)
		game.model.set_item_location(one,"support:"+hoist.SUPPORT);game.model.changed.emit();await ticks(8)
		if not hoist.seated or not hoist._carried():afloat.append(one)
		hoist._bob.y+=.12
		if hoist._carried():caught.append(one)
		hoist.load_uid="";hoist.seated=false;hoist.laid.erase(one)
		game.model.set_item_location(one,"bin");game.storage.refresh();game.model.changed.emit();await ticks(4)
	hoist.apply(was);await frames(4)
	expect(asked.size()==reached and reached>0 and hoist.waiting.keys()==asked,"all %d of %d kinds were asked and wait again: %s"%[asked.size(),reached,hoist.waiting.keys()])
	expect(afloat.is_empty(),"all that waits for the hoist lies on something: "+str(afloat))
	expect(caught.is_empty(),"and hangs free once it is up: "+str(caught))
