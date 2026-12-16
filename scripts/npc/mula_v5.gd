class_name MulaV5
extends Mule
## As mulas V5 do Blender (16/12/2026): corpo contínuo com esqueleto e passo de quatro tempos (1,375 s em laço),
## um `.glb` por mula, todos feitos por `exportar_nova_pasta.py -- mula_v5:<nome>`.
##   madrinha  -> 4 pelagens (mula_v5_madrinha, _baia, _castanha, _tordilha), com coleira e cincerro
##   carga     -> 4 cargas (mula_v5_carga_balaios, _barril, _bruacas, _fardos)
##   sela      -> mula_v5_adulta (a que leva o tropeiro montado)
## Tem a mesma cara do `Mule` (body, saddle_xf, attach_rider, animate); `MulaV5.nova()` devolve a do Blender e,
## se o `.glb` não existir, a mula de peças de sempre.

const MADRINHAS := ["mula_v5_madrinha", "mula_v5_madrinha_baia", "mula_v5_madrinha_castanha", "mula_v5_madrinha_tordilha"]
const CARGAS := ["mula_v5_carga_balaios", "mula_v5_carga_barril", "mula_v5_carga_bruacas", "mula_v5_carga_fardos"]
const SELA := "mula_v5_adulta"

var _passo: AnimationPlayer


## O modelo (sem a pasta) que vale para o tipo e a semente.
static func modelo_de(p_kind: String, seed_value: int) -> String:
	var lista: Array
	match p_kind:
		"madrinha":
			lista = MADRINHAS
		"sela":
			return SELA
		_:
			lista = CARGAS
	return lista[absi(seed_value) % lista.size()]


## A mula do Blender para o tipo, ou a mula de peças se faltar o `.glb`. Chame `build` depois.
static func nova(p_kind: String, seed_value: int) -> Mule:
	if Modelos.tem("personagens/" + modelo_de(p_kind, seed_value)):
		return MulaV5.new()
	return Mule.new()


func build(p_kind: String, seed_value: int, sounds: Dictionary) -> void:
	kind = p_kind
	_rng.seed = seed_value
	_sounds = sounds
	var I := Transform3D()
	body = piv(self, I, I)
	neck = piv(body, I, I)
	head = piv(neck, I, I)
	var mula := Modelos.criar("personagens/" + modelo_de(kind, seed_value))
	body.add_child(mula)
	_passo = mula.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _passo != null and _passo.has_animation("Animation"):
		_passo.get_animation("Animation").loop_mode = Animation.LOOP_LINEAR
		_passo.play("Animation")
		_passo.speed_scale = 0.0
		_passo.seek(_rng.randf() * 1.375, true)   # cada mula começa num ponto do passo
	saddle_xf = Transform3D(Basis(), Vector3(0, 1.6, 0.05))
	hoof_player = AudioStreamPlayer3D.new()
	hoof_player.bus = "Efeitos"
	hoof_player.unit_size = 3.0
	hoof_player.max_distance = 28.0
	hoof_player.volume_db = -10.0
	add_child(hoof_player)
	if kind == "madrinha":
		bell_player = AudioStreamPlayer3D.new()
		bell_player.bus = "Efeitos"
		bell_player.stream = sounds["bell"]
		bell_player.unit_size = 6.0
		bell_player.max_distance = 70.0
		bell_player.volume_db = -6.0
		bell_player.position = Vector3(0, 1.0, -0.9)
		add_child(bell_player)


func animate(dist: float, dt: float, detail: bool) -> void:
	_t += dt
	var moving := clampf(dist / maxf(dt, 0.0001) / 1.2, 0.0, 1.0)
	_move = lerpf(_move, moving, clampf(dt * 4.0, 0.0, 1.0))
	if advance(dist, STRIDE) and _move > 0.3 and detail:
		_play_hoof()
		if bell_player and _quarter % 2 == 0:
			bell_player.pitch_scale = _rng.randf_range(0.96, 1.04)
			bell_player.play()
	if rider and rider.has_method("animate_riding"):
		rider.call("animate_riding", _move, phase, dt)
	if _passo != null:
		_passo.speed_scale = _move * 1.1 if detail else 0.0
