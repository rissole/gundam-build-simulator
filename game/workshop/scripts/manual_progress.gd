extends RefCounted
## Chapter order, live step status and the tracked step. Recomputes only when
## the build or a machine's manual state changes, then emits `updated`.
## Builds of one definition are interchangeable, in one chapter or in several: the
## steps for the same page of such builds name an order ("1 of 2"), not a build.
## Each refresh binds them to builds, the furthest built first.
signal updated
const Objectives = preload("res://scripts/manual_objectives.gd")
## Stands for a page's rows until they are read.
const UNREAD = {"current":0}

var game: Node
var pinned: Dictionary = {}:
	set(value):pinned = value;_tracked = null
## tracked() is read several times a frame; it only changes on refresh or a pin.
var _tracked = null
## Interchangeable builds in the order they were begun, then picked up. Not saved: it only
## decides between builds equally far on.
var _claims: Array[String] = []
## Authored step key -> the build it currently names.
var _bound: Dictionary = {}
var _data: Dictionary = {}
var _status: Dictionary = {}
## The rows are a machine's own, which has no pages to read (standalone()).
var _alone := false
var _evaluation: Dictionary = {}
var _order: Array[Dictionary] = []
## Pages are fixed data, some 1,600 of them, read again after every action: what one tracks is kept,
## and so is the reading of a page of fitted pieces only, which with every slot full is always the same.
var _slots_of: Dictionary = {}
var _fitted_page: Dictionary = {}
var _queued: bool = false

## The parts to fetch before the tracked step (manual_list.gd).
var list: RefCounted

func _init(workshop: Node) -> void:
	game = workshop
	list = preload("res://scripts/manual_list.gd").new(workshop)
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json"))
	if parsed is Dictionary:_data = parsed
	if game.model.assemblies.has("chest_base"):
		var start: int = game.model.definitions.assemblies[game.model.assemblies.chest_base.definition].delivery_start
		for chapter in _data.chapters:
			for entry in chapter.get("steps",[]):_bind_delivery(entry,start)
		for procedure in _data.procedures.values():_bind_delivery(procedure.first,start)
	refresh()
	game.model.changed.connect(mark_dirty)
	if game.equipment.has_signal("manual_state_changed"):game.equipment.manual_state_changed.connect(mark_dirty)

func _bind_delivery(entry: Array, start: int) -> void:
	if entry[0]=="chest":
		entry[0] = "chest_base"
		entry[1] += start

## Several changes in one frame recompute once, at the end of that frame.
func mark_dirty() -> void:
	if _queued:return
	_queued = true
	_flush.call_deferred()

## Not again if somebody has read it since.
func _flush() -> void:
	if _queued:_update()

func _update() -> void:
	_queued = false
	refresh()
	updated.emit()

## The manual the player holds: "none", "orientation" or "robot". Without the
## orientation room (model fixtures), the robot manual is always held.
func owned() -> String:
	var registry = game.get("equipment")
	var room = registry.get_equipment("orientation") if registry != null else null
	return "robot" if room == null else str(room.manual)

# Standalone machine pages follow the physical stops, including reversals
# and restored saves. No assembly slots or independent completion flags.
func standalone() -> Node:
	var registry = game.get("equipment")
	return registry.get_equipment("arm_mast") if registry!=null else null

func _machine_chapter(machine: Node) -> Dictionary:
	var book: Dictionary = _data.standalone[machine.job.book() if machine.job!=null else "arm_ring" if machine.ring!=null else "arm_bone" if machine.build!=null else machine.equipment_id]
	var steps := []
	for page in book.pages:
		steps.append({"owner":machine.equipment_id,"authored":machine.equipment_id,
			"page":steps.size(),"title":page.title,"definition":page})
	return {"id":machine.equipment_id,"title":book.title,"steps":steps,"after":[]}

func chapters() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var authored: Array = _data.get("chapters",[]) if _data.get("chapters") is Array else []
	var held := owned()
	var machine := standalone()
	if machine!=null:
		if held=="robot" and not machine.empty:result.append(_machine_chapter(machine))
		return result
	for chapter in authored:
		if not chapter is Dictionary:continue
		# Each chapter belongs to one book; only the held book's chapters show.
		if str(chapter.get("manual","robot")) != held:continue
		# Story chapters are read, never tracked: see contents().
		if chapter.has("story"):continue
		var entries: Array = chapter.get("steps",[]) if chapter.get("steps") is Array else []
		if not _owners_present(entries):continue
		var steps: Array = []
		for entry in entries:
			var step := _make_step(entry,true)
			if step.is_empty():continue
			steps.append(step)
		var after: Array = chapter.get("after",[]) if chapter.get("after") is Array else []
		result.append({"id":str(chapter.get("id","")),"title":str(chapter.get("title","")),"after":after.duplicate(),"steps":steps})
	return result

## The held book in authored order: tracked chapters as chapters() gives them,
## and story chapters as {"id", "title", "story": [{"title", "paragraphs",
## "image"}]}. Story pages have no status and never show in the step panel.
func contents() -> Array[Dictionary]:
	if standalone()!=null:return chapters()
	# A book's story chapters come first, in authored order, then exactly the
	# tracked chapters() list, so browsing and tracking never disagree.
	var result: Array[Dictionary] = []
	var authored: Array = _data.get("chapters",[]) if _data.get("chapters") is Array else []
	var held := owned()
	for chapter in authored:
		if not chapter is Dictionary or str(chapter.get("manual","robot")) != held:continue
		if not chapter.get("story") is Array:continue
		var pages: Array = chapter.story.filter(func(page):return page is Dictionary)
		if not pages.is_empty():result.append({"id":str(chapter.get("id","")),"title":str(chapter.get("title","")),"story":pages})
	result.append_array(chapters())
	return result

## Story text with live counts: {steps} is the robot manual's tracked steps,
## {parts} the robot's part pieces (the orientation room's own parts excluded),
## so the numbers never go stale as content changes.
func story_text(text: String) -> String:
	if not ("{steps}" in text or "{parts}" in text):return text
	var steps := 0
	var authored: Array = _data.get("chapters",[]) if _data.get("chapters") is Array else []
	for chapter in authored:
		if chapter is Dictionary and str(chapter.get("manual","robot")) == "robot" and chapter.get("steps") is Array:steps += chapter.steps.size()
	var orientation_kinds: Array = []
	var orientation = JSON.parse_string(FileAccess.get_file_as_string("res://assets/orientation-content.json"))
	if orientation is Dictionary:orientation_kinds = orientation.get("parts",{}).keys()
	var parts := 0
	for uid in game.model.items:
		if not str(game.model.items[uid].kind) in orientation_kinds:parts += 1
	return text.replace("{steps}",str(steps)).replace("{parts}",str(parts))

## The first story page of the held book as {"chapter", "page"}, or {}.
func first_story() -> Dictionary:
	for chapter in contents():
		if chapter.has("story"):return {"chapter":chapter.id,"page":0}
	return {}

## Stable page references come from chapter order, never completion history.
## Procedures register their first page and machine list in manual-chapters.
func procedure(owner: String, page: int) -> Dictionary:
	var manual=_manual(owner)
	if page<0 or page>=manual.size():return {}
	var id=str(manual[page].get("procedure",""))
	var spec: Dictionary=_data.get("procedures",{}).get(id,{})
	if spec.is_empty():return {}
	var first: Array=spec.get("first",[])
	if first.size()!=2:return {}
	for index in _order.size():
		var row: Dictionary=_order[index]
		if str(row.authored)!=str(first[0]) or int(row.page)!=int(first[1]):continue
		return {"id":id,"title":str(spec.title),"machines":spec.machines,
			"repeat":str(_find(owner,page).get("authored",owner))!=str(first[0]) or page!=int(first[1]),
			"number":index+1,"step":_public(row),"label":"Procedure: p.%d — %s"%[index+1,spec.title]}
	return {}

func reference_steps() -> Array[Dictionary]:
	if standalone()!=null:return []
	var result: Array[Dictionary] = []
	var reference: Dictionary = _data.get("reference",{}) if _data.get("reference") is Dictionary else {}
	var entries: Array = reference.get("steps",[]) if reference.get("steps") is Array else []
	for entry in entries:
		var step := _make_step(entry)
		if step.is_empty():continue
		result.append(step)
	return result

func reference_title() -> String:
	var reference: Dictionary = _data.get("reference",{}) if _data.get("reference") is Dictionary else {}
	return str(reference.get("title","Recovery"))

func refresh() -> void:
	_tracked = null
	list.changed()
	if standalone()==null:_rebind()
	if not pinned.is_empty():pinned.owner = _pinned_owner()
	var built := chapters()
	var flat: Array = []
	var rows: Array[Dictionary] = []
	var total_for: Dictionary = {}
	var done_for: Dictionary = {}
	for chapter in built:
		var steps: Array = chapter.steps
		var count := steps.size()
		total_for[str(chapter.id)] = count
		done_for[str(chapter.id)] = 0
		for index in count:
			var step: Dictionary = steps[index]
			flat.append({"owner":step.owner,"page":step.definition,"key":_key(step.owner,step.page)})
			rows.append({"owner":step.owner,"authored":step.authored,"page":int(step.page),"title":str(step.title),"definition":step.definition,"chapter":chapter,"index":index+1,"count":count})
	var machine := standalone()
	_alone = machine!=null
	if machine!=null:
		_order = rows
		_status.clear()
		_evaluation.clear()
		var cue: String = machine.guide.cue.trim_suffix("true").trim_suffix("false")
		var active := rows.find_custom(func(row):return cue in row.definition.cues)
		for i in rows.size():
			var key := _key(machine.equipment_id,i)
			_status[key] = "done" if active<0 or i<active else ("in_progress" if i==active else "locked")
		return
	# A page with a piece still to fit is not done, so its rows are only read
	# below, if the page is open, or when somebody asks: evaluation().
	var evaluations: Array = []
	var empty: Array[bool] = []
	var states: Dictionary = {}
	for step in flat:
		var filled: Dictionary = game.model.assemblies[step.owner].slots
		var open := false
		for sid in _page_slots(step.key,step.page):
			if str(filled.get(sid,"")).is_empty():open = true;break
		empty.append(open)
		evaluations.append(UNREAD if open else _read_full(step,states))
	var done: Array = Objectives.done_states(game,flat,evaluations)
	for i in rows.size():
		if done[i]:done_for[str(rows[i].chapter.id)] = int(done_for[str(rows[i].chapter.id)])+1
	var finished: Dictionary = {}
	for id in total_for:finished[id] = int(done_for[id]) == int(total_for[id])
	_status.clear()
	_evaluation.clear()
	_order = rows
	var chapter_id := ""
	var waiting := false
	for i in rows.size():
		var row: Dictionary = rows[i]
		if str(row.chapter.id) != chapter_id:
			chapter_id = str(row.chapter.id)
			waiting = false
		var key := _key(str(row.owner),int(row.page))
		var state := "ready"
		if done[i]:state = "done"
		elif _locked(row,i,done,finished):state = "locked"
		else:
			if empty[i]:evaluations[i] = Objectives.evaluate(game,str(row.owner),row.definition,states)
			if _started(row,evaluations[i],waiting and not _pinned(row)):state = "in_progress"
		if state in ["ready","in_progress"]:waiting = true
		_status[key] = state
		if not is_same(evaluations[i],UNREAD):_evaluation[key] = evaluations[i]
	_tracked = null

## A page with every slot full.
func _read_full(step: Dictionary, states: Dictionary) -> Dictionary:
	if not _fitted_page.has(step.key):
		var rows = step.page.get("objectives")
		var pieces: bool = rows is Array and not rows.is_empty() and rows.all(func(row):return row is Dictionary and str(row.get("op","")) in ["fit","seat"] and not row.has("machine") and not row.has("via"))
		_fitted_page[step.key] = Objectives.evaluate(game,str(step.owner),step.page,states) if pieces else null
	var known = _fitted_page[step.key]
	return Objectives.evaluate(game,str(step.owner),step.page,states) if known == null else known

func status(owner: String, page: int) -> String:
	return str(_status.get(_key(owner,page),""))

func evaluation(owner: String, page: int) -> Dictionary:
	var key := _key(owner,page)
	if _status.has(key) and not _evaluation.has(key) and not _alone:
		_evaluation[key] = Objectives.evaluate(game,owner,_manual(owner)[page])
	return _evaluation.get(key,{})

func tracked() -> Dictionary:
	if _tracked == null:_tracked = _find_tracked()
	return _tracked.duplicate()

func _find_tracked() -> Dictionary:
	if not pinned.is_empty() and standalone()==null:
		var row := _find(_pinned_owner(),int(pinned.get("page",-1)))
		if not row.is_empty() and status(str(row.owner),int(row.page)) != "done":return _public(row)
	for want in ["in_progress","ready"]:
		for row in _order:
			if status(str(row.owner),int(row.page)) == want:return _public(row)
	return {}

func complete() -> bool:
	if standalone()!=null:return standalone().guide.cue=="done"
	return not _order.is_empty() and _order.all(func(row):return game.model.kept_out(str(row.owner)) == "passed_over" or status(str(row.owner),int(row.page)) == "done")

## A pin holds the build's own page, whichever of its twins gets further. Until one is
## picked up for it, it holds the step, and so the twin picked up.
func pin(owner: String, page: int) -> void:
	var row := _find(owner,page)
	pinned = {"authored":str(row.get("authored",owner)),"owner":owner,"page":page}
	_update()

func _pinned_owner() -> String:
	var owner := str(pinned.get("owner",""))
	var authored := str(pinned.get("authored",""))
	return owner if _claims.has(owner) else str(_bound.get(_key(authored,int(pinned.get("page",-1))),authored))

func _pinned(row: Dictionary) -> bool:
	return not pinned.is_empty() and _pinned_owner() == str(row.owner) and int(pinned.get("page",-1)) == int(row.page)

func unpin() -> void:
	pinned = {}
	_update()

func chapter_progress(chapter: Dictionary) -> Vector2i:
	var id := str(chapter.get("id",""))
	var done_n := 0
	var total := 0
	for row in _order:
		if str(row.chapter.id) != id:continue
		total += 1
		if status(str(row.owner),int(row.page)) == "done":done_n += 1
	return Vector2i(done_n,total)

func step_for_part(kind: String) -> Dictionary:
	if standalone()!=null:return {}
	for row in _order:
		if status(str(row.owner),int(row.page)) == "done":continue
		if _empty_accepts(row,kind):
			return {"owner":row.owner,"page":int(row.page),"title":str(row.title),"definition":row.definition,"chapter":row.chapter}
	return {}

func _owners_present(entries: Array) -> bool:
	for entry in entries:
		if not entry is Array or entry.is_empty():return false
		if not game.model.assemblies.has(str(entry[0])):return false
	return true

func _make_step(entry, bound: bool = false) -> Dictionary:
	if not entry is Array or entry.size() < 2:return {}
	var authored := str(entry[0])
	if not game.model.assemblies.has(authored):return {}
	var page := int(entry[1])
	var owner := str(_bound.get(_key(authored,page),authored)) if bound else authored
	var manual := _manual(owner)
	if page < 0 or page >= manual.size() or not manual[page] is Dictionary:return {}
	var definition: Dictionary = manual[page]
	var title := str(definition.get("title",""))
	if entry.size() >= 3:title = str(entry[2])
	return {"owner":owner,"authored":authored,"page":page,"title":title,"definition":definition}

## Steps for one page of several builds sharing a definition, whichever chapters name them: the
## player may take any of them first.
func _interchangeable_groups() -> Array[Array]:
	var groups: Array[Array] = []
	var by_page: Dictionary = {}
	var authored: Array = _data.get("chapters",[]) if _data.get("chapters") is Array else []
	for chapter in authored:
		if not chapter is Dictionary or bool(chapter.get("distinct",false)):continue
		var entries: Array = chapter.get("steps",[]) if chapter.get("steps") is Array else []
		for entry in entries:
			if not entry is Array or entry.size() < 2 or not game.model.assemblies.has(str(entry[0])):continue
			var owner := str(entry[0])
			var group := str(game.model.assemblies[owner].definition)+"#"+str(int(entry[1]))
			if not by_page.has(group):by_page[group] = []
			if not by_page[group].has(owner):by_page[group].append(owner)
	for group in by_page:
		if by_page[group].size() > 1:groups.append([int(str(group).get_slice("#",1)),by_page[group]])
	return groups

## All pages of a build go together, the furthest built first: the manual never goes back
## to a twin only just begun, in play or after a load. Between equals, the one picked up first.
func _rebind() -> void:
	_bound.clear()
	var groups := _interchangeable_groups()
	var parts: Dictionary = {}
	var pages: Dictionary = {}
	for group in groups:
		for owner in group[1]:
			var filled: Dictionary = game.model.assemblies[owner].slots
			var slots := _page_slots(_key(owner,group[0]),_manual(str(owner))[group[0]])
			var fitted := slots.filter(func(sid):return not str(filled.get(sid,"")).is_empty()).size()
			# Finished pages up to the first unfinished one.
			if fitted == slots.size() and pages.get(owner,0) == int(group[0]):pages[owner] = int(group[0])+1
			parts[owner] = int(parts.get(owner,0))+fitted
	# Alike in pieces, one already in its place is further than one still being tried on its stand.
	for owner in parts:
		if not str(game.model.assemblies[owner].parent).is_empty():pages[owner] = int(pages.get(owner,0))+1
	for owner in parts:
		var untouched: bool = parts[owner] == 0 and str(game.model.assemblies[owner].location) == "loose"
		if untouched:_claims.erase(owner)
		elif not _claims.has(owner):_claims.append(owner)
	# Hung together before either was begun, the one begun first goes first: level
	# with its finished twin, a build still to be turned or tapped keeps its own step.
	var begun: Array[String] = _claims.filter(func(owner):return int(parts.get(owner,0)) > 0)
	begun.append_array(_claims.filter(func(owner):return int(parts.get(owner,0)) == 0))
	_claims = begun
	for group in groups:
		var members: Array = group[1]
		var place: Dictionary = {}
		for i in members.size():
			var claim := _claims.find(members[i])
			place[members[i]] = [-pages.get(members[i],0),-parts[members[i]],claim if claim >= 0 else _claims.size(),i]
		var order := members.duplicate()
		order.sort_custom(func(a,b):return place[a] < place[b])
		for i in members.size():_bound[_key(str(members[i]),int(group[0]))] = order[i]

func _manual(owner: String) -> Array:
	if not game.model.assemblies.has(owner):return []
	var definition := str(game.model.assemblies[owner].get("definition",""))
	var assemblies: Dictionary = game.model.definitions.assemblies
	if not assemblies.has(definition):return []
	var manual = assemblies[definition].get("manual",[])
	return manual if manual is Array else []

func _locked(row: Dictionary, index: int, done: Array, finished: Dictionary) -> bool:
	if game.model.kept_out(str(row.owner)) == "passed_over":return true
	var after: Array = row.chapter.get("after",[]) if row.chapter.get("after") is Array else []
	for id in after:
		if not bool(finished.get(str(id),false)):return true
	# What the page as a whole waits for (a finished knee cylinder to hang).
	if row.definition.has("requires_state") and not Objectives.proves(game,row.definition.requires_state):return true
	var slots := _page_slots(_key(str(row.owner),int(row.page)),row.definition)
	if slots.is_empty():
		if int(row.index) > 1 and not bool(done[index-1]):return true
		return false
	var mine: Dictionary = {}
	for sid in slots:mine[str(sid)] = true
	var owner := str(row.owner)
	var filled: Dictionary = game.model.assemblies[owner].slots
	for sid in slots:
		var requires = game.model.slot_definition(owner,str(sid)).get("requires",[])
		if not requires is Array:continue
		for required in requires:
			var rid := str(required)
			if mine.has(rid):continue
			if str(filled.get(rid,"")).is_empty():return true
	return false

## A machine standing as a page wants (the leg still held by the hip and foot clamps)
## starts it only when nothing earlier in its chapter is waiting: machines rest where
## the last page left them, and the manual would skip ahead. The page's own pieces
## start it out of order, and so does a crane trip, which names its load.
func _started(row: Dictionary, evaluation: Dictionary, waiting: bool) -> bool:
	if bool(evaluation.get("started",false)) and (not waiting or _trip_started(row.definition,evaluation.ticked)):return true
	if _hung_for(str(row.owner),int(row.page),row.definition):return true
	var filled: Dictionary = game.model.assemblies[str(row.owner)].slots
	for sid in _page_slots(_key(str(row.owner),int(row.page)),row.definition):
		if not str(filled.get(str(sid),"")).is_empty():return true
	return false

func _trip_started(page: Dictionary, ticked: Array) -> bool:
	var scope: Dictionary = page.get("machine_scope",{})
	for i in ticked.size():
		var machine := str(page.objectives[i].get("machine",""))
		if ticked[i] and scope.get(machine,{}).has("task"):return game.equipment.get_equipment(machine).trip_begun(str(scope[machine].task))
	return false

## A build's first page is its preparation; hanging it at a station starts it.
func _hung_for(owner: String, page: int, definition: Dictionary) -> bool:
	return page == 0 and str(definition.get("view","")) == "prepare" and str(game.model.assemblies[owner].location).begins_with("station:")

func _page_slots(key: String, page: Dictionary) -> Array:
	if not _slots_of.has(key):_slots_of[key] = _tracked_slots(page)
	return _slots_of[key]

func _tracked_slots(page: Dictionary) -> Array:
	var result: Array = []
	if page.has("objectives"):
		var objectives: Array = page.get("objectives",[]) if page.get("objectives") is Array else []
		for objective in objectives:
			if not objective is Dictionary:continue
			var op := str(objective.get("op",""))
			if op in ["fit","operate"]:
				var listed: Array = objective.get("slots",[]) if objective.get("slots") is Array else []
				for sid in listed:result.append(str(sid))
			elif op == "seat" and not str(objective.get("slot","")).is_empty():result.append(str(objective.get("slot","")))
	else:
		var listed: Array = page.get("slots",[]) if page.get("slots") is Array else []
		for sid in listed:result.append(str(sid))
	return result

func _empty_accepts(row: Dictionary, kind: String) -> bool:
	var page: Dictionary = row.definition
	var owner := str(row.owner)
	var filled: Dictionary = game.model.assemblies[owner].slots
	var slots: Array = []
	if page.has("objectives"):
		var objectives: Array = page.get("objectives",[]) if page.get("objectives") is Array else []
		for objective in objectives:
			if not objective is Dictionary or str(objective.get("op","")) != "fit":continue
			var listed: Array = objective.get("slots",[]) if objective.get("slots") is Array else []
			for sid in listed:slots.append(str(sid))
	else:
		var listed: Array = page.get("slots",[]) if page.get("slots") is Array else []
		for sid in listed:slots.append(str(sid))
	for sid in slots:
		if not str(filled.get(sid,"")).is_empty():continue
		if str(game.model.slot_definition(owner,sid).get("accepts","")) == kind:return true
	return false

func _find(owner: String, page: int) -> Dictionary:
	for row in _order:
		if str(row.owner) == owner and int(row.page) == page:return row
	return {}

func _public(row: Dictionary) -> Dictionary:
	return {"owner":row.owner,"page":int(row.page),"title":str(row.title),"definition":row.definition,"chapter":row.chapter,"index":int(row.index),"count":int(row.count)}

func _key(owner: String, page: int) -> String:
	return owner+"#"+str(page)
