class_name Modelos
extends RefCounted
## Encaixe dos modelos feitos no Blender (pasta art/modelos/).
##
## Se o arquivo da peça existe (por exemplo art/modelos/cenario/rancho_casa.glb),
## o jogo usa o modelo; se não existe, continua com a peça feita por código.
## Assim dá para trocar uma coisa de cada vez sem nunca quebrar o jogo.
## A lista de peças, com tamanhos e regras, está em art/modelos/LISTA.md.

const DIR := "res://art/modelos/"
const EXTS := [".glb", ".gltf", ".blend"]

static var _cache := {}


## Caminho do arquivo da peça (sem extensão, ex.: "cenario/rancho_casa"), ou "".
static func caminho(nome: String) -> String:
	if _cache.has(nome):
		return _cache[nome]
	var found := ""
	if OS.get_cmdline_user_args().has("--sem_modelos"):   # para comparar com as peças por código
		_cache[nome] = found
		return found
	for ext: String in EXTS:
		# ResourceLoader.exists também funciona no APK, onde só fica o arquivo importado.
		if ResourceLoader.exists(DIR + nome + ext):
			found = DIR + nome + ext
			break
	_cache[nome] = found
	return found


static func tem(nome: String) -> bool:
	return caminho(nome) != ""


## Cria a peça, ou devolve null se ela ainda não foi feita no Blender.
## Com `colisao`, toda malha vira parede sólida, a não ser que o modelo já traga
## colisão própria (no Blender, objetos com nome terminado em "-col" ou "-colonly").
static func criar(nome: String, colisao: bool = false) -> Node3D:
	var p := caminho(nome)
	if p == "":
		return null
	var cena := load(p) as PackedScene
	if cena == null:
		push_warning("Modelo não abriu: " + p)
		return null
	var n := cena.instantiate() as Node3D
	if n == null:
		push_warning("Modelo sem raiz 3D: " + p)
		return null
	if colisao and n.find_children("*", "CollisionObject3D", true, false).is_empty():
		for mi: Node in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).create_trimesh_collision()
	# O que se vê na vista Frontal do Blender (tecla 1) chega ao Godot virado
	# para +Z; no jogo a frente é −Z. Gira meia volta para a frente bater.
	var root := Node3D.new()
	root.name = nome.get_file()
	n.rotation.y = PI
	root.add_child(n)
	return root
