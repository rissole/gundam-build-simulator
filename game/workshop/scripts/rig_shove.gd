extends RefCounted
## Open angle, with a damped final ten degrees.
var angle := 100.0
var speed := 0.0
var demand := 0.0

func pull(pixels: float) -> void:
	demand = clampf(demand-pixels*.5,-100,100)

func tick(delta: float, held: bool) -> void:
	if held:
		var limit := 12.0 if angle<=10 and demand<0 else 60.0
		speed = clampf(demand/maxf(delta,.00001),-limit,limit)
		demand -= speed*delta
	else:
		demand = 0
		speed = move_toward(speed,0,delta*15)
	if angle<=10:speed = maxf(-12,speed)
	angle = clampf(angle+speed*delta,0,100)
	if angle in [0.0,100.0]:speed = 0
