extends Chefe
## Fases 5–10. Cada arena define a sequência, a área anunciada e a reação
## que abre uma oportunidade. Um acerto consome uma única oportunidade.
var alvos: Array[MeshInstance3D] = []
var _inativo: Material
var _ordem: Array[String] = []
var _passo := 0
var _antecipou := false
var _resposta := ""
const ATAQUES_DE_CORTE := ["correnteza", "chicote", "luz", "plumas", "turbina", "linha", "nevasca", "fissura", "espelho"]
var _relogio := 0.0
var _mirado: MeshInstance3D
var _origem := Vector3.ZERO
var _destino := Vector3.ZERO
var _largura := 0.0
var _zona := MeshInstance3D.new()
var _chamada := Label3D.new()
var _perigo := Chefe.mat_aviso()
var _seguro := Chefe.mat_aviso()


func configurar(pontos: Array[MeshInstance3D], apagado: Material, ordem: Array[String]) -> void:
	alvos = pontos
	_inativo = apagado
	_ordem = ordem
	_seguro.albedo_color = Color(0.2, 1.0, 0.52, 0.48)
	_zona.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_zona)
	_chamada.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_chamada.no_depth_test = true
	_chamada.font_size = 32
	_chamada.outline_size = 9
	add_child(_chamada)
	recolher()


func _chao(p: Vector3) -> Vector3:
	return Vector3(p.x, world.height_at(p.x, p.z), p.z)


func _olhar(no: Node3D, p: Vector3) -> void:
	var alvo := Vector3(p.x, no.global_position.y, p.z)
	if no.global_position.distance_squared_to(alvo) > 0.001:
		no.look_at(alvo, Vector3.UP)


func recolher() -> void:
	global_position = _chao(centro)
	estado = "guarda"
	ataque = ""
	_passo = 0
	_t = 1.8
	_relogio = 0.0
	_mirado = null
	_zona.hide()
	_chamada.hide()
	_expor(false)
	_rondar()


func _process(delta: float) -> void:
	if pausado or estado in ["guarda", "vencido"] or not is_instance_valid(player):
		return
	_descontar_recargas(delta)
	_relogio += delta
	_t -= delta
	match estado:
		"rondando":
			_rondar()
			if ia and _t <= 0 and recarga[_ordem[_passo]] <= 0:
				var proximo := _ordem[_passo]
				_passo = (_passo + 1) % _ordem.size()
				var alvo := _prever(proximo, player.global_position, player.velocity)
				forcar(proximo, alvo)
				_antecipou = alvo.distance_squared_to(player.global_position) > 0.04
		"aviso":
			if _t <= 0:
				_zona.hide()
				var atingiu := _atingiu()
				if atingiu:
					var dir := (player.global_position - _origem).slide(Vector3.UP).normalized()
					acertou.emit(ataque, dir * 4.0)
				if _abre(atingiu):
					_travar(atingiu)
				else:
					_retomar()
		"travado":
			if _t <= 0:
				_retomar()


## Só antecipa ataques secundários depois que o jogador acertou um ponto.
## A mira congela ao anunciar. Inverter o passo engana o adversário.
func _prever(a: String, pos: Vector3, velocidade: Vector3) -> Vector3:
	if a not in ATAQUES_DE_CORTE or pontos_restantes() == alvos.size():
		return pos
	return pos + (velocidade.slide(Vector3.UP) * 0.45).limit_length(2.5)


func leitura_luta() -> String:
	if estado == "travado":
		return _contagem(_resposta + "  [Q]")
	if estado == "aviso" and _antecipou:
		return _contagem("Mude de direção")
	return super()


func forcar(a: String, alvo: Vector3) -> void:
	if a == "travado":
		_travar()
		return
	if a == "vitoria":
		derrotar()
		return
	if not recarga.has(a):
		return
	_antecipou = false
	ataque = a
	estado = "aviso"
	_t = _ataque(a, "aviso", 1.5)
	recarga[a] = _ataque(a, "recarga", 5.0)
	_zona.material_override = _perigo
	_preparar(_chao(alvo))
	_chamada.text = dados.ataques[a].nome
	_chamada.modulate = Color("ffb593")
	_chamada.global_position = _destino + Vector3.UP * 2.6
	_chamada.show()


# O mesmo segmento orienta o aviso e a verificação de impacto.
func _marcar(de: Vector3, ate: Vector3, largura: float) -> void:
	_origem = _chao(de)
	_destino = _chao(ate)
	_largura = largura
	var eixo := (_destino - _origem).slide(Vector3.UP)
	if eixo.length_squared() < 0.001:
		var disco := CylinderMesh.new()
		disco.top_radius = largura
		disco.bottom_radius = largura
		disco.height = 0.04
		_zona.mesh = disco
	else:
		var faixa := BoxMesh.new()
		faixa.size = Vector3(largura * 2, 0.04, eixo.length())
		_zona.mesh = faixa
		_zona.rotation.y = atan2(eixo.x, eixo.z)
	_zona.global_position = (_origem + _destino) * 0.5 + Vector3.UP * 0.1
	_zona.show()


func _atingiu() -> bool:
	var eixo := (_destino - _origem).slide(Vector3.UP)
	var d := (player.global_position - _origem).slide(Vector3.UP)
	if eixo.length_squared() < 0.001:
		return d.length() < _largura
	var t := d.dot(eixo) / eixo.length_squared()
	return t >= 0 and t <= 1 and (d - eixo * t).length() < _largura


func _janela(_atingiu_jogador: bool) -> float:
	_resposta = "Acerte o ponto fraco"
	return 6.0


func _travar(atingiu := false) -> void:
	_zona.hide()
	estado = "travado"
	_t = _janela(atingiu)
	_expor(true)
	_chamada.text = "Golpeie agora [Q]"
	_chamada.modulate = Color("ffdb69")
	var menor := INF
	for ponto in alvos:
		var distancia := ponto.global_position.distance_squared_to(player.global_position)
		if ponto.visible and ponto.material_override != _inativo and distancia < menor:
			menor = distancia
			_chamada.global_position = ponto.global_position + Vector3.UP * 1.15
	_chamada.show()
	travou.emit(-1)
	_dizer("travado")


func _retomar() -> void:
	estado = "rondando"
	_t = 2.2
	ataque = ""
	_mirado = null
	_chamada.hide()
	_expor(false)


func _expor(aberto: bool) -> void:
	for i in alvos.size():
		var ponto := alvos[i]
		if ponto.material_override == _inativo:
			continue
		ponto.visible = aberto


func vulneravel() -> bool:
	return estado == "travado"


func pontos_restantes() -> int:
	var faltam := 0
	for ponto in alvos:
		if ponto.material_override != _inativo:
			faltam += 1
	return faltam


func alvo_do_golpe(p: Vector3, fwd: Vector3) -> String:
	_mirado = null
	if vulneravel():
		var menor := 2.5
		for ponto in alvos:
			if not ponto.visible or ponto.material_override == _inativo:
				continue
			var altura := ponto.global_position.y - p.y
			var d := (ponto.global_position - p).slide(Vector3.UP)
			if altura < -1.5 or altura > 4.5 or d.length() > menor:
				continue
			if d.length() > 0.55 and d.normalized().dot(fwd.slide(Vector3.UP).normalized()) < 0.35:
				continue
			_mirado = ponto
			menor = d.length()
		if _mirado != null:
			return "ponto_fraco"
	for corpo in _corpos():
		var d := corpo.global_position - p
		if corpo.visible and absf(d.y) < 2.8 and d.length() < 2.4 and d.normalized().dot(fwd) > 0.25:
			return "corpo"
	return ""


func acertar_ponto_fraco() -> int:
	if not vulneravel() or _mirado == null:
		return pontos_restantes()
	_mirado.material_override = _inativo
	_mirado.hide()
	if pontos_restantes() == 0:
		derrotar()
	else:
		_retomar()
	return pontos_restantes()


func derrotar() -> void:
	estado = "vencido"
	_zona.hide()
	_chamada.hide()
	_expor(false)
	for ponto in alvos:
		ponto.material_override = _inativo
	_finalizar()


func _rondar() -> void:
	pass

func _preparar(alvo: Vector3) -> void:
	_marcar(alvo, alvo, 3.0)

func _abre(_acertou: bool) -> bool:
	return false

func _corpos() -> Array[Node3D]:
	return []

func _finalizar() -> void:
	pass
