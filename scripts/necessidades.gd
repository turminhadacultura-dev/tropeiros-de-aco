class_name Necessidades
extends RefCounted

var dados: Dictionary

func _init(bolsa: Inventario) -> void:
	dados = bolsa.dados
	dados.merge({"fome": 1.0, "sede": 1.0})

func passar(segundos: float, correndo: bool) -> void:
	var tempo := segundos * (1.25 if correndo else 1.0)
	dados.fome = maxf(0.0, dados.fome - tempo / 900.0)
	dados.sede = maxf(0.0, dados.sede - tempo / 720.0)

func fraco() -> bool:
	return dados.fome <= 0 or dados.sede <= 0

func frio(fase: int) -> bool:
	return fase == 9 and dados.equipado.get("roupa") != "inverno"

func ritmo(fase: int) -> float:
	return (0.82 if fraco() else 1.0) * (0.88 if frio(fase) else 1.0)
