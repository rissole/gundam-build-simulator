extends RefCounted
## Saved positions are the four stable rests. During a snatch the magnets
## finish the current pull even if the hand comes off the bar.
const REST := [.845,.64,.32,0.0]
var index := 0
var gap := .845
var snatch := 0.0

func restore(stop: int) -> void:
	index = stop
	gap = REST[index]
	snatch = 0

func tick(delta: float, direction: int) -> void:
	var at: float = REST[index]
	if snatch>0:
		snatch = maxf(snatch-delta,0)
		gap = lerpf(at-.02,REST[index+1],smoothstep(0,.35,.35-snatch))
		if snatch==0:restore(index+1)
	elif direction>0 and index<3:
		gap = move_toward(gap,at-.02,delta*.1)
		if gap<=at-.02:snatch = .35
	elif direction<0 and index>0:
		gap = move_toward(gap,REST[index-1],delta*.1)
		if gap>=REST[index-1]:restore(index-1)
	else:gap = move_toward(gap,at,delta*.5)
