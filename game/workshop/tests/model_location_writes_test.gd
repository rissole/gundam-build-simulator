extends "res://tests/kit/harness.gd"
## AssemblyModel keeps an item location index. Live item locations change only
## inside assembly_model.gd (rules, or set_item_location for staging); a direct
## `.location =` write elsewhere would leave the index stale. Source scan only.
const ALLOWED = ["res://scripts/assembly_model.gd",
	# Writes a captured copy of the model for the save file, never the live items.
	"res://scripts/workshop_save.gd"]
func _initialize() -> void:call_deferred("run")

func run() -> void:
	var write := RegEx.create_from_string("(items(\\[[^\\]]+\\]|\\.[A-Za-z_]\\w*)\\.location|\\b(item|record|beam)\\.location)\\s*=[^=]")
	var found: Array[String] = []
	for folder in ["res://scripts","res://tests","res://tests/kit"]:
		for file in DirAccess.get_files_at(folder):
			if not file.ends_with(".gd"):continue
			var path: String = folder+"/"+file
			if path in ALLOWED or path == "res://tests/model_location_writes_test.gd":continue
			var lines: PackedStringArray = FileAccess.get_file_as_string(path).split("\n")
			for n in lines.size():
				if write.search(lines[n]) != null:found.append("%s:%d"%[path.get_file(),n+1])
	expect(found.is_empty(),"no direct item location writes outside the model: "+str(found))
	var passed=checks.all(func(c):return c.passed)
	print("MODEL_LOCATION_WRITES ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
