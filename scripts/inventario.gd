class_name Inventario
extends RefCounted

static var catalogo: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/itens.json"))
var itens := catalogo
var dados: Dictionary

func _init(flags: Dictionary) -> void:
	if not flags.has("inventario"):
		flags["inventario"] = {
			"bolsa": {"rebenque": 1, "cantil": 1, "rapadura": 2, "charque": 1},
			"equipado": {"arma": "rebenque"}, "goles": 4, "coletas": {}
		}
	dados = flags["inventario"]
	dados.merge({"crua": false})  # a água do cantil veio do rio e ainda não foi fervida
	for id in ["botas", "borduna", "facao", "madrinha"]:
		if flags.get("item_" + id, false) and contar(id) == 0:
			adicionar(id)
			equipar(id)

func contar(id: String) -> int:
	return int(dados.bolsa.get(id, 0))

func adicionar(id: String, qtd := 1) -> void:
	if itens.has(id) and qtd > 0:
		dados.bolsa[id] = contar(id) + qtd if itens[id].empilha else 1

func remover(id: String, qtd := 1) -> bool:
	if qtd <= 0 or contar(id) < qtd or not itens[id].empilha:
		return false
	dados.bolsa[id] = contar(id) - qtd
	return true

func equipar(id: String) -> bool:
	if contar(id) == 0 or itens[id].tipo not in ["arma", "roupa", "calçado"]:
		return false
	dados.equipado[itens[id].tipo] = id
	return true

func usar(id: String, perto_do_fogo: bool) -> String:
	if contar(id) == 0:
		return ""
	var item: Dictionary = itens[id]
	if equipar(id):
		return "Equipado · " + item.nome
	if id == "pinhao":
		if not perto_do_fogo:
			return "Chegue perto do fogo de uma toca ou pouso."
		remover(id)
		adicionar("assado")
		return "Pinhão assado. Já pode comer."
	if id == "cantil":
		if dados.goles <= 0:
			return "Cantil vazio. Olhe para a água na margem e aperte E."
		if dados.crua:
			if perto_do_fogo:
				dados.crua = false
				return "Água fervida. Já pode beber."
			return "Água do rio, crua. Ferva o cantil no fogo de uma toca ou pouso."
		if dados.sede >= 0.99:
			return "Chico já matou a sede."
		dados.goles -= 1
		dados.sede = minf(1.0, dados.sede + item.efeito)
		return "Restam %d de 4 goles." % dados.goles
	if item.tipo == "comida":
		if dados.fome >= 0.99:
			return "Chico está satisfeito."
		remover(id)
		dados.fome = minf(1.0, dados.fome + item.efeito)
		return "Chico comeu " + item.nome.to_lower() + "."
	return "A madrinha acompanha a tropa."


## O conselho acompanha a bruaca no salvamento. Cada era tem seus próprios sinais.
func recebeu_conselho(fase: int) -> bool:
	return dados.get("conselhos", []).has(fase)


func partilhar_charque(fase: int) -> bool:
	if recebeu_conselho(fase) or not remover("charque"):
		return false
	if not dados.has("conselhos"):
		dados.conselhos = []
	dados.conselhos.append(fase)
	return true
