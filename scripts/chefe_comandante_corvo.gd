class_name ChefeComandanteCorvo
extends "res://scripts/chefe_ciclo.gd"
## Comandante Corvo, chefão da Fase 10 e fim da jornada.

const FERRO := Color(0.12, 0.14, 0.16)
const OURO := Color(1.0, 0.62, 0.22)
const FISSURA := Color(0.75, 0.18, 0.12)

var comandante: Node3D
var maquina: Node3D
var nucleos: Array[MeshInstance3D] = []
var joaquim: Tropeiro
## Com o modelo do Blender (maquina_tempo.glb) a plataforma ocupa o centro: o Joaquim fica atrás dela.
var _joaquim_z := 1.5
var _mat_nucleo: StandardMaterial3D
var _mat_apagado: StandardMaterial3D


func build(p_world: WorldGen, p_player: Player, p_dados: Dictionary, _sounds: Dictionary) -> void:
	world = p_world
	player = p_player
	dados = p_dados
	recarga = {"fissura": 2.0, "pulso": 3.0, "espelho": 4.0}
	_rng.seed = 1871
	_mat_nucleo = Rig.mat(OURO, 0.9)
	_mat_nucleo.emission_enabled = true
	_mat_nucleo.emission = OURO
	_mat_nucleo.emission_energy_multiplier = 2.0
	_mat_apagado = Rig.mat(FERRO, 0.9)
	_build_corpo()
	maquina.global_position = _chao(centro)
	joaquim.global_position = _chao(centro + Vector3(0, 0, _joaquim_z))
	configurar(nucleos, _mat_apagado, ["fissura", "espelho", "pulso"])


func _build_corpo() -> void:
	maquina = Node3D.new()
	maquina.name = "MaquinaDoTempo"
	add_child(maquina)
	var b := MeshBuf.new()
	Props.box(b, Vector3(0, 1.5, 0), Vector3(3.2, 1.5, 0.35), FERRO)
	for k in 4:
		var ang := TAU * k / 4.0
		var p := Vector3(cos(ang) * 2.1, 1.5 + sin(ang) * 1.2, 0)
		Props.tube(b, PackedVector3Array([Vector3(0, 1.5, 0), p]), 0.08, OURO, 8)
		var n := MeshInstance3D.new()
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.22
		cyl.bottom_radius = 0.22
		cyl.height = 0.18
		n.mesh = cyl
		n.material_override = _mat_nucleo
		n.position = p
		n.rotation.z = PI * 0.5
		maquina.add_child(n)
		nucleos.append(n)
	var mi := MeshInstance3D.new()
	mi.mesh = b.to_mesh(Props.vc_mat())
	maquina.add_child(mi)
	# O modelo do Blender (maquina_tempo.glb: plataforma de 8 m, anel e engrenagens) cobre a placa de código;
	# os 4 núcleos (o ponto fraco) ficam acesos em cima dos 4 encaixes dele. Sem o .glb, vale a placa.
	var modelo := Modelos.criar("cenario/maquina_tempo")
	if modelo != null:
		var esc := 0.8
		modelo.scale = Vector3.ONE * esc
		mi.queue_free()
		maquina.add_child(modelo)
		var encaixes := [Vector3(2.43, 0.92, -1.85), Vector3(-2.43, 0.92, -1.85), Vector3(1.75, 0.92, 2.63), Vector3(-1.75, 0.92, 2.63)]
		for k in nucleos.size():
			nucleos[k].rotation = Vector3.ZERO
			nucleos[k].scale = Vector3(1.5, 3.0, 1.5)
			nucleos[k].position = (encaixes[k] as Vector3) * esc + Vector3(0, 0.75, 0)
		_joaquim_z = 5.0

	# O modelo do Blender (comandante_corvo.glb); sem ele, o Tropeiro por código.
	comandante = ChefeCorpo.novo("comandante_corvo", 1.25)
	if comandante != null:
		add_child(comandante)
	else:
		var t := Tropeiro.new()
		t.name = "Comandante"
		t.poncho_override = Color(0.08, 0.06, 0.05)
		t.hat_override = Color(0.05, 0.05, 0.05)
		add_child(t)
		t.build(1871)
		comandante = t
	joaquim = Tropeiro.new()
	joaquim.name = "JoaquimDaMaquina"
	add_child(joaquim)
	joaquim.build(1871)


func _rondar() -> void:
	var ang := _relogio * 0.25
	comandante.global_position = _chao(centro + Vector3(cos(ang), 0, sin(ang))*4)
	_olhar(comandante, player.global_position)


func _preparar(alvo: Vector3) -> void:
	match ataque:
		"fissura":
			_marcar(centro, alvo, 1.8)
		"espelho":
			_marcar(comandante.global_position, alvo, 2)
		"pulso":
			_marcar(alvo, alvo, 3.0)


func _atingiu() -> bool:
	if ataque == "pulso" and player.global_position.y - _chao(player.global_position).y > 0.28:
		return false
	return super()


func _janela(atingiu: bool) -> float:
	if ataque != "pulso":
		return super(atingiu)
	if atingiu:
		_resposta = "Pulso recebido"
		return 3.5
	if super._atingiu():
		# Estava dentro do disco, mas acima da onda no instante do impacto.
		_resposta = "Salto preciso"
		return 8.0
	_resposta = "Pulso evitado"
	return 6.0


func _abre(_atingiu_jogador: bool) -> bool:
	return ataque == "pulso"


func _corpos() -> Array[Node3D]:
	return [maquina, comandante]


func _finalizar() -> void:
	comandante.hide()
