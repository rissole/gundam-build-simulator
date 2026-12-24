extends RefCounted
## Synthesized machine sounds shared by the crane ride and the rig control kit
## (rig design language A6.4): short one-shots and one looped hum, made once
## and cached. No sound files.
const RATE = 22050
static var _cache: Dictionary = {}

static func wav(samples: PackedFloat32Array, loop: bool = false) -> AudioStreamWAV:
	var stream = AudioStreamWAV.new();stream.format = AudioStreamWAV.FORMAT_16_BITS;stream.mix_rate = RATE
	var bytes = PackedByteArray();bytes.resize(samples.size()*2)
	for i in samples.size():bytes.encode_s16(i*2,int(clampf(samples[i],-1,1)*32767))
	stream.data = bytes
	if loop:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0;stream.loop_end = samples.size()
	return stream

## One cached stream by name: clang, clunk, snap, kick, toll, tick, clack, thud, scrape, hiss, hum.
static func stream(name: String) -> AudioStreamWAV:
	if not _cache.has(name):
		match name:
			"clang":_cache[name] = _clang()
			"clunk":_cache[name] = _clunk()
			"snap":_cache[name] = _snap()
			"kick":_cache[name] = _kick()
			"toll":_cache[name] = _toll()
			"tick":_cache[name] = _tick()
			"clack":_cache[name] = _clack()
			"thud":_cache[name] = _thud()
			"scrape":_cache[name] = _scrape()
			"hiss":_cache[name] = _hiss()
			"hum":_cache[name] = _hum()
			_:push_error("Unknown rig sound: "+name);return null
	return _cache[name]

static func _shape(seconds: float, voice: Callable) -> PackedFloat32Array:
	var samples = PackedFloat32Array();samples.resize(int(seconds*RATE))
	for i in samples.size():samples[i] = voice.call(float(i)/RATE)
	return samples

## Magnet clamp: a bright inharmonic strike with a quick ring.
static func _clang() -> AudioStreamWAV:
	return wav(_shape(.5,func(t):return (sin(TAU*410*t)+.7*sin(TAU*1093*t)+.45*sin(TAU*2157*t)+.3*sin(TAU*3311*t))*exp(-t*9)*minf(1,t*600)*.22))

## Seating, a detent or a stop: a low, damped thump.
static func _clunk() -> AudioStreamWAV:
	return wav(_shape(.4,func(t):return (sin(TAU*(70+60*exp(-t*30))*t)+.4*sin(TAU*180*t)*exp(-t*40))*exp(-t*11)*minf(1,t*400)*.45))

## A toggle clamp going over centre: a sharp click with a metal tail.
static func _snap() -> AudioStreamWAV:
	return wav(_shape(.22,func(t):return (sin(TAU*1650*t)*.6+sin(TAU*2870*t)*.35+sin(TAU*160*t)*exp(-t*25)*.8)*exp(-t*38)*minf(1,t*2500)*.4))

## A sprung handle hitting its stop: a deep blow, the bar's ring and the
## spring still quivering.
static func _kick() -> AudioStreamWAV:
	return wav(_shape(.6,func(t):return (sin(TAU*(48+85*exp(-t*45))*t)*exp(-t*13)*1.1+(sin(TAU*330*t)*.5+sin(TAU*871*t)*.35)*exp(-t*22)+sin(TAU*(118*t+.5*sin(TAU*23*t)))*exp(-t*7)*.22)*minf(1,t*1500)*.55))

## A ram's bronze nose on a steel axle: a heavy blow, then the axle's ring. Its
## player's pitch climbs as less of the axle stands free.
static func _toll() -> AudioStreamWAV:
	return wav(_shape(1.3,func(t):return (sin(TAU*(52+70*exp(-t*38))*t)*exp(-t*14)*1.15+(sin(TAU*468*t)*.5+sin(TAU*1217*t)*.3*exp(-t*3)+sin(TAU*2243*t)*.16*exp(-t*7))*exp(-t*4.2))*minf(1,t*1400)*.5))

## A handwheel's ratchet pawl: a tiny dry tick.
static func _tick() -> AudioStreamWAV:
	return wav(_shape(.05,func(t):return (sin(TAU*3200*t)+.5*sin(TAU*5100*t))*exp(-t*160)*minf(1,t*4000)*.22))

## Locked: a short wooden-sounding knock against the stop.
static func _clack() -> AudioStreamWAV:
	return wav(_shape(.12,func(t):return (sin(TAU*620*t)+.6*sin(TAU*940*t))*exp(-t*55)*minf(1,t*3000)*.38))

## A hard stop or an obstruction: deep and dead, no ring.
static func _thud() -> AudioStreamWAV:
	return wav(_shape(.25,func(t):return sin(TAU*(55+30*exp(-t*40))*t)*exp(-t*18)*minf(1,t*600)*.5))

## A slide moving along its guide: filtered grit (deterministic noise).
static func _scrape() -> AudioStreamWAV:
	var rng = RandomNumberGenerator.new();rng.seed = 7
	var last := 0.0
	var samples = PackedFloat32Array();samples.resize(int(.3*RATE))
	for i in samples.size():
		var t := float(i)/RATE
		last = lerpf(last,rng.randf_range(-1,1),.18)
		samples[i] = last*sin(PI*t/.3)*.35
	return wav(samples)

## An air brake letting go: a burst of bright noise that dies away.
static func _hiss() -> AudioStreamWAV:
	var rng = RandomNumberGenerator.new();rng.seed = 11
	var last := 0.0
	var samples = PackedFloat32Array();samples.resize(int(.45*RATE))
	for i in samples.size():
		var t := float(i)/RATE
		var noise := rng.randf_range(-1,1)
		samples[i] = (noise-last)*exp(-t*9)*minf(1,t*200)*.16
		last = lerpf(last,noise,.5)
	return wav(samples)

## Hydraulic hum, looped; its player's pitch follows the machine's speed.
static func _hum() -> AudioStreamWAV:
	# Whole cycles of every partial in 0.5 s, so the loop has no seam.
	return wav(_shape(.5,func(t):return (sin(TAU*96*t)*.5+sin(TAU*192*t)*.25+sin(TAU*290*t)*.12+sin(TAU*24*t)*sin(TAU*96*t)*.15)*.5),true)
