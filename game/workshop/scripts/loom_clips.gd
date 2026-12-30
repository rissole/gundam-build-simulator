extends RefCounted
## A stiff loom over its clips (engine_frame.gd): it lies in those it has been pressed into and stands
## off the others, tilted in between.
var spots: Array[Vector3] = []
var home: Array = []
var drawn: Array = []

func _init(places: Array) -> void:
	for at in places:spots.append(AssemblyRuntime.vec(at))
	put(0.0)

func put(value: float) -> void:
	home = spots.map(func(_at):return value);drawn = home.duplicate()

static func share(of: Array) -> float:return of.reduce(func(sum,value):return sum+value,0.0)/of.size()
func open() -> Array:return range(spots.size()).filter(func(k):return drawn[k] < 1.0)

## Its pose over `seat`, `far` off it along `out` at every open clip: the plane nearest to all of those heights.
func pose(seat: Transform3D, out: Vector3, far: float) -> Transform3D:
	var across := out.cross(Vector3.RIGHT if absf(out.x) < .9 else Vector3.UP).normalized()
	var along := out.cross(across)
	var sums := Basis(Vector3.ZERO,Vector3.ZERO,Vector3.ZERO);var wanted := Vector3.ZERO
	for k in spots.size():
		var at: Vector3 = seat.basis*spots[k]
		var row := Vector3(1.0,at.dot(across),at.dot(along))
		for column in 3:sums[column] += row*row[column]
		wanted += row*far*(1.0-drawn[k])
	var plane: Vector3 = sums.inverse()*wanted
	var turn := Basis(Quaternion(out,(out-across*plane.y-along*plane.z).normalized()))
	return Transform3D(turn*seat.basis,seat.origin+out*plane.x)
