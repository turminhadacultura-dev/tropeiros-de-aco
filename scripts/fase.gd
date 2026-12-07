class_name Fase
extends RefCounted
## As fases do jogo. `data/fases.json` é a fonte da verdade: quem decide
## "como é a fase 4" é o arquivo, e não um if de nome de fase espalhado
## pelo código (Documento do Jogo §11). A fase que o jogo está mostrando
## agora é a `atual` — hoje a 2 (Caminho de Viamão), a única jogável.

const CAMINHO := "res://data/fases.json"

var lista: Array = []
var id_atual := 2
## A fase atual em cache (o `atual()` é chamado muitas vezes por quadro).
var _atual_cache: Dictionary = {}


func _init(p_atual: int = 2) -> void:
	id_atual = p_atual
	var f := FileAccess.open(CAMINHO, FileAccess.READ)
	if f == null:
		push_error("Fase: não achei %s" % CAMINHO)
		return
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if parsed is Array:
		lista = parsed as Array
	else:
		push_error("Fase: %s não é uma lista de fases" % CAMINHO)


## Troca a fase que o jogo está mostrando (para o menu de fases, no futuro).
func definir(id: int) -> void:
	id_atual = id
	_atual_cache = {}


## A fase de um número (1..10).
func fase(id: int) -> Dictionary:
	for e in lista:
		var d := e as Dictionary
		if int(d.get("id", 0)) == id:
			return d
	return {}


## A fase que o jogo está mostrando agora.
func atual() -> Dictionary:
	if _atual_cache.is_empty():
		_atual_cache = fase(id_atual)
	return _atual_cache


## O arquivo de fases carregou? Se não (o `fases.json` sumiu ou está
## corrompido), o jogo segue no visual antigo, como estava antes da Etapa 13.
func carregada() -> bool:
	return not lista.is_empty()


## "#RRGGBB" (ou "#RRGGBBAA") em cor.
static func cor(hex: String, padrao: Color = Color.WHITE) -> Color:
	var h := hex.strip_edges()
	if not h.begins_with("#"):
		return padrao
	return Color.from_string(h, padrao)


## Uma cor da paleta da fase (ou a cor padrão, se a fase não trouxer).
## A cor pode ser "#RRGGBB" ou uma lista com três números (0..1).
## O hex é uma cor de tela (sRGB) e fica como está: é o que o Godot espera de
## uma cor de tela (`fog_light_color`, `light_color`, uniforme `source_color`).
func cor_paleta(chave: String, padrao: Color = Color.WHITE) -> Color:
	var p := atual().get("paleta", {}) as Dictionary
	var v: Variant = p.get(chave, "")
	if v is Array:
		var a := v as Array
		if a.size() >= 3:
			return Color(float(a[0]), float(a[1]), float(a[2]), 1.0)
		return padrao
	return cor(str(v), padrao)


## A cor da paleta no espaço *linear* (o em que o shader multiplica).
## O hex (sRGB) vira linear; a lista `[r, g, b]` já são os números crus do
## shader e entram como estão (é assim que a Fase 2 guarda os valores antigos).
func cor_linear(chave: String, padrao: Color = Color.WHITE) -> Color:
	var p := atual().get("paleta", {}) as Dictionary
	var v: Variant = p.get(chave, "")
	if v is Array:
		var a := v as Array
		if a.size() >= 3:
			return Color(float(a[0]), float(a[1]), float(a[2]), 1.0)
		return padrao
	var h := str(v).strip_edges()
	if not h.begins_with("#") or (h.length() != 7 and h.length() != 9):
		return padrao
	return cor(h, padrao).srgb_to_linear()


## A cor da paleta como número cru, para os shaders que usam `vec3` sem
## `source_color` (o céu, o capim).
func cor_crua(chave: String, padrao: Color = Color.WHITE) -> Vector3:
	var c := cor_linear(chave, padrao)
	return Vector3(c.r, c.g, c.b)


## A cor da paleta como tinta de cor: o branco não muda nada e qualquer outra
## cor muda o tom sem apagar o brilho (divide pelo próprio brilho).
## A tinta é um *multiplicador* e mora no espaço linear, que é onde o shader
## multiplica: por isso a árvore e o capim da mesma fase ficam com o mesmo tom.
func tint(chave: String) -> Color:
	return _tinta(cor_linear(chave, Color.WHITE))


## A tinta do capim da fase (se a fase não trouxer a sua, usa a da folhagem).
func tint_capim() -> Color:
	var p := atual().get("paleta", {}) as Dictionary
	if str(p.get("capim", "")) == "":
		return tint("folhagem")
	return _tinta(cor_linear("capim", Color.WHITE))


## A tinta do capim como número cru (para o shader do chão).
func tint_capim_crua() -> Vector3:
	var t := tint_capim()
	return Vector3(t.r, t.g, t.b)


## Normaliza uma cor para virar tinta: o branco (e o cinza) ficam como estão.
func _tinta(c: Color) -> Color:
	if c.r >= 0.999 and c.g >= 0.999 and c.b >= 0.999:
		return Color.WHITE
	var lum := 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
	if lum <= 0.001:
		return Color.WHITE
	return Color(c.r / lum, c.g / lum, c.b / lum)


## O clima da fase (nuvens, neblina, chuva, neve, vento).
func clima_bool(chave: String) -> bool:
	var c := atual().get("clima", {}) as Dictionary
	return bool(c.get(chave, false))


## A densidade da fase (arvores, arbustos, grama, mata, vale, agua).
func densidade(chave: String, padrao: float = 1.0) -> float:
	var d := atual().get("densidade", {}) as Dictionary
	return float(d.get(chave, padrao))


## Um número de um bloco da fase (clima, densidade).
func num(bloco: String, chave: String, padrao: float) -> float:
	var b := atual().get(bloco, {}) as Dictionary
	return float(b.get(chave, padrao))


## A fase tem esta peça de cenário? (os props são os contenidos da era).
func tem_prop(nome: String) -> bool:
	var ps: Array = atual().get("props", [])
	return ps.has(nome)


## O que o gerador de mundo precisa saber desta fase.
func mundo() -> Dictionary:
	return {
		"mata": densidade("mata", 1.0),
		"vale": densidade("vale", 1.0),
		"agua": densidade("agua", 0.0),
	}


## Uma linha para o diário: em que fase o Chico está.
func linha() -> String:
	var d := atual()
	return "Fase %d de %d · %s · %s" % [id_atual, maxi(lista.size(), 1), str(d.get("titulo", "")), str(d.get("epoca", ""))]
