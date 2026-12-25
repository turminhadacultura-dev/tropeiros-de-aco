extends Node3D
## O aviso usa a frente e a cauda da composição real, inclusive no sentido inverso.
const P := preload("res://scripts/pecas_trilhos.gd")
var trem: Locomotiva
var distancia: float
var peca: Node3D
var legenda: Label3D
var toca: int
var chamou := false

func montar(t: Locomotiva, indice: int) -> void:
	trem = t
	toca = indice
	distancia = t.linha.s_perto(global_position).s
	if toca == -1:
		peca = P.caneca(self,Vector3.ZERO)
		return
	peca = Node3D.new()
	add_child(peca)
	for k in 12:
		P.bloco(peca,Vector3(0.19*(k%4),0.075,0.18*(k/4)),Vector3(0.13,0.11,0.12),Color("8c8173"))
	if toca == 5:
		P.bloco(self,Vector3(-0.86,0.32,0),Vector3(0.49,0.66,0.54),P.TABUA)
		P.caneca(peca,Vector3(-0.86,0.65,0))
	legenda = P.texto(self,"",Vector3(-0.6,1.88,0))

func ocupado() -> bool:
	if not trem.ativo:
		return false
	var falta := (distancia-trem.s_frente)*trem.sentido
	return falta >= -trem.comprimento-4.0 and falta <= Locomotiva.VELOCIDADE*2.3

func atualizar(jogador: Vector3, jogo) -> void:
	var d := jogador.distance_squared_to(global_position)
	if d>225:
		return
	var perigo := ocupado()
	var vibra := perigo or (trem.ativo and (distancia-trem.s_frente)*trem.sentido>0 and absf(distancia-trem.s_frente)<85)
	peca.position.y = absf(sin(Time.get_ticks_msec()*0.034))*0.085 if vibra else 0.0
	if toca < 0:
		return
	if toca==5 and d<100 and not chamou:
		chamou = true
		jogo._play(Ambience.make_whistle())
		jogo.ui.show_toast("Um assobio no capão… Confira a linha!",3.2)
	if perigo:
		legenda.text = "PARE  ·  Trem na passagem"
	elif vibra:
		legenda.text = "Brita tremendo · trem a caminho"
	else:
		legenda.text = ""
