extends "res://tests/chest_base_beams_input_test.gd"
## What the floor hoist brings to the chest's skeleton, by real input from beside the pit: the rib feet, the knees and
## the spine's head, each slid from its shelf onto the parts trolley, hooked off its deck, lowered over what it stands
## on, let go. The hoist stays out of the pit. Supplied: the pages between, and the drives.
const WORK: Array = [["Rib feet","rib foot",{"ch-201":4}],["Rib knees","rib knee",{"ch-204-r":2,"ch-204-l":2}],["Column head","column head",{"ch-214":1}]]
var brought: Dictionary

func run() -> void:
	if not await begin("chest_ribs"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley")
	too_low="";off=.6
	var manual: Array=game.runtime.definition(BASE).manual
	var next_page: int=manual.find_custom(func(row):return row.title==WORK[0][0])
	for work in works():
		page_title=work[0];part=work[1];brought=work[2];first=true
		var page: int=manual.find_custom(func(row):return row.title==page_title)
		var supplied: Array=[]
		for before in range(next_page,page):supplied.append_array(manual[before].slots)
		next_page=page+1
		if not supplied.is_empty():Staging.fill(game,BASE,supplied);await frames(4)
		var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
		if page_title=="Column head":await crane_first()
		for sid in heavy:
			if not await bring(sid,sid==heavy.back() and page_title!="Rib knees"):finish(named());return
		if page_title=="Rib feet":await kept_out()
		Staging.fill(game,BASE,manual[page].slots);await frames(4)
		expect(game.manual_progress.status(BASE,page)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

## The knees and the spine's head have tests of their own (chest_knees_, chest_spine_hoist_input_test.gd).
func works() -> Array:return WORK.slice(0,1)

func named() -> String:return "CHEST_RIBS_HOIST_INPUT"

func fetch() -> void:
	await super()
	# A right knee at a left one's place.
	if hoist.load_uid=="CH-204-R__001":expect((await asks("CH-204-L__001",before("CH-204-L__001"))).contains("Wrong side"),"the other side's place says so: "+shown().replace("\n"," / "))

## Hooked on the deck, the chain still slack: full hands leave it there, a save brings it back there
## (chest_hoist_deck_input_test).
func kept_on_deck() -> void:
	var at: Transform3D=hoist._stands(uid)
	await stood(at.origin,Vector3.LEFT,at.origin.y+hoist._reach(uid));await hook_on(beside())
	await stood_behind();expect(asked()==["pump"],"hooked on the deck, the handle glows: "+str(asked()))
	if hoist.load_uid==uid:await full_hands();await loaded_again()
	if hoist.load_uid==uid:await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
	expect(trolley.holders.has(uid) and hoist.load_uid.is_empty(),"with empty hands it is the trolley's again: "+shown())

func full_hands() -> void:
	var place: Dictionary=hoist._place.duplicate()
	var pin: String=game.model.uids_at("bin").filter(func(id):return game.model.definitions.parts[game.model.items[id].kind].carry_class=="hand")[0]
	expect(game.model.carry_item(pin).is_empty(),"a part goes into the hands: "+pin);await frames(12)
	expect(not place.is_empty() and hoist._place.get("sid","")==place.sid,"with a part in the hands the hoist still knows where its own goes: %s, %s"%[place.get("sid",""),hoist._place.get("sid","")])
	await aim("unhook:",eyes,beside())
	expect(shown().contains("Hands full"),"and Unhook refuses: "+shown().replace("\n"," / "))
	await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid==uid and game.model.held_item()==pin,"E changes nothing")
	game.model.set_item_location(pin,"bin");await frames(5)

func loaded_again() -> void:
	var path:="user://ribs-hoist-%d.json"%OS.get_process_id()
	var error: String=RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),"hooked on the deck it saves: "+error)
	if not error.is_empty():return
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var other: Node3D=twin.equipment.get_equipment("floor_hoist");var deck: Node3D=twin.equipment.get_equipment("parts_trolley")
	for tick in 12:await physics_frame
	expect(deck.global_position.distance_to(trolley.global_position)<.01 and deck.pieces()==trolley.pieces(),"loaded, the trolley stands where it stood: %s with %d"%[deck.global_position,deck.pieces()])
	expect(other.seated and other.load_uid==uid and not other._cart_place().is_empty(),"and the part is hooked on its deck")
	# With the deck gone from under it the hook has it, and it stays on the hook.
	deck._stand(Transform3D(Basis.IDENTITY,deck.HOME))
	for tick in 30:await physics_frame
	expect(not other.seated and other.request("unhook:"+uid)=="Lower the %s"%part and twin.model.items[uid].location=="support:floor_hoist","with nothing under it, it is lowered before it is let go: "+str(twin.model.items[uid].location))
	twin.get_parent().free();DirAccess.remove_absolute(path)

## The ribs from their own side of the pit, the spine from behind it. South-west a post of the walkway's stair stands
## two centimetres in the hoist's way out, a metre behind it: there it comes in a little aside of that.
func way_in(sid: String) -> Vector3:
	var at: Vector3=game.components.slot_point(BASE,sid)
	if absf(at.x+7.4)<.5:return Vector3.BACK
	return Vector3(signf(at.x+7.4),0,0).rotated(Vector3.UP,deg_to_rad(6) if at.x<-7.4 and at.z>10.4 else 0.0)
func before(sid: String) -> Vector3:
	var at: Vector3=game.components.slot_point(BASE,sid)
	return at*Vector3(1,0,1)+way_in(sid)*.5+Vector3(0,.05,signf(at.z-10.4)*.95)

func loaded(sid: String) -> bool:
	var count:=0
	for kind in brought:
		var bin: Node3D=game.bins[kind];var out: Vector3=bin.global_basis.z*Vector3(1,0,1)
		var lit: Dictionary=await cue()
		expect(lit.fetch.any(func(row):return row.get("bin","")==kind),kind+" glows on its shelf: "+str(lit.fetch).left(300))
		await roll((bin.global_position+bin.global_basis.x*1.1)*Vector3(1,0,1)+out,atan2(-out.z,out.x)+PI/2)
		for n in brought[kind]:
			await aim("load:"+kind,func():return game.targeting._bin_point(bin),bin.global_position*Vector3(1,0,1)+out*1.75+Vector3.UP*.05)
			await driver.tap(KEY_E);await frames(100);count+=1
			expect(trolley.kinds().get(kind,0)==n+1,"%d of %s on the deck: %s"%[n+1,kind,game.hud.toast_label.text])
	expect((await asks(sid,before(sid))).contains("Bring the parts trolley"),"far off, the place asks for the trolley: "+shown())
	# Where the hoist has its room between the stair's posts for either end of the deck.
	await roll(AT_LIFT+Vector3(0,0,.33),PI/2)
	return trolley.pieces()==count

## With its platform left before the pit, the crane hangs in the hoist's way: the hoist names it and its control lights.
func crane_first() -> void:
	var crane: Node3D=game.equipment.get_equipment("service_crane");var was: Dictionary=crane.capture();var stood_at: Transform3D=hoist.global_transform
	crane.ride._bring("spine_foot");crane.ride.hook=crane._load_beam(crane.route.back()).origin;crane._refresh();await frames(4)
	crane.ride.hook+=(Vector3(-7.4,0,12.0)-crane.ride.platform.global_position)*Vector3(1,0,1);crane._refresh();await frames(4)
	await stood(Vector3(-7.4,0,12.6),Vector3.BACK,1.5)
	said.clear();await push(KEY_W,func():return not said.is_empty(),300)
	expect(said==["Move the crane"] and preload("res://scripts/refusal.gd")._shown.get(said[0],{}).get("machine","")=="service_crane","at the crane's platform the hoist stops and sends to the crane: %s at %s"%[said,hoist.global_position])
	crane.apply(was);hoist._stand(stood_at);await frames(4)

## Pushed on over the pit's edge, the hoist says to go round.
func kept_out() -> void:
	await stood(Vector3(-5.1,0,8.2),Vector3.RIGHT,1.5)
	hoist._stand(Transform3D(Basis(Vector3.UP,PI/2),Vector3(-4.75,0,9.9)));await frames(4)
	said.clear();await push(KEY_W,func():return not said.is_empty(),300)
	expect(said==["Go round the pit"],"over the pit's edge the hoist stops: "+str(said)+" at "+str(hoist.global_position))
