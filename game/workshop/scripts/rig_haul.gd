extends RefCounted
## Degrees travelled down from vertical. The crank takes over at dead centre.
var angle := 0.0
var goal := 0.0
var snapped := false
var home := false

func pull(pixels: float) -> void:
	if not snapped:goal = clampf(goal+pixels*.55,0,112.5)

func tick(delta: float, held: bool) -> void:
	if snapped:
		angle = move_toward(angle,0 if home else 112.5,delta*300)
		if angle == (0.0 if home else 112.5):
			home = not home
			snapped = false
			goal = angle
	elif not held:
		goal = 112.5 if home else 0.0
		angle = move_toward(angle,goal,delta*136)
	else:
		angle = move_toward(angle,goal,delta*(90 if angle<26 else 45))
		snapped = angle<=67.5 if home else angle>=68.0

func restore(down: bool) -> void:
	home = down
	angle = 112.5 if down else 0.0
	goal = angle
	snapped = false
