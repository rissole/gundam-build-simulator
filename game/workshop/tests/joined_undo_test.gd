extends "res://tests/kit/rig_input_section.gd"
## Z on a build already joined to a bigger one (found 2026-12-25: "Invalid child
## assembly."). The forefoot may be wound onto its hinge with its lever clevis still to
## fit; the manual then asks for the clevis on the forefoot's own page, and Z took off the
## bushings its hinge turns on. Its save no longer loaded. Now Z takes off the clevis
## pieces fitted since, and leaves on what holds the forefoot. The player's own Z; the
## building is supplied.
const FRONT="forefoot"

func undone() -> String:
	game.hud.toast_label.text=""
	driver.key(KEY_Z);driver.key(KEY_Z,false);await frames(6)
	return game.hud.toast_label.text

func run() -> void:
	if not await begin("foot_drives"):finish("JOINED_UNDO");return
	var error: String=stages._foot_fill(FRONT,["H01"])
	if error.is_empty():error=stages.jog(game.equipment.get_equipment("foot_jig"),"carriage-")
	var a: Dictionary=game.model.assemblies[FRONT]
	expect(error.is_empty() and a.parent=="foot","supplied: bushed, the forefoot is wound onto its hinge: "+error)
	await frames(8)
	var needed: Array=game.model.definitions.assemblies[a.definition].milestones.joinable
	expect(needed.size()<a.slots.size() and needed.all(func(sid):return not a.slots[sid].is_empty()),"its clevis is still to fit")
	expect(game.hud.manual_id==FRONT,"the manual asks for it on the forefoot's page, got "+game.hud.manual_id)
	var history: Array=a.history.duplicate(true)
	var said: String=await undone()
	expect(a.history==history and a.parent=="foot" and game.model.integrity_errors().is_empty(),"Z leaves the forefoot whole: "+"; ".join(game.model.integrity_errors()))
	expect(said.begins_with("Leave the ") and said.ends_with(" on."),"and says so: \"%s\""%said)
	# A piece fitted since comes off as ever.
	var clevis: String=a.slots.keys().filter(func(sid):return sid not in needed and game.model.slot_definition(FRONT,sid).get("requires",[]).all(func(under):return not a.slots[under].is_empty()))[0]
	stages._fill(FRONT,[clevis]);await frames(4)
	expect(a.history.back().slot==clevis,"supplied: "+clevis+" fitted on the joined forefoot")
	said=await undone()
	expect(a.slots[clevis].is_empty() and a.history==history,"Z takes that off again, saying \"%s\""%said)
	said=await undone()
	expect(a.history==history and said.begins_with("Leave the "),"and then no more: \"%s\""%said)
	var saved: Array=game.model.restore(JSON.parse_string(JSON.stringify(game.model.capture())))
	expect(saved.is_empty(),"the foot loads again: "+str(saved))
	finish("JOINED_UNDO")
