# Exporta o modelo aberto no Blender para o jogo Caminho das Tropas.
#
# Como usar:
#   1. Salve o .blend dentro de art/blender/<grupo>/<peça>.blend
#      (ex.: art/blender/cenario/rancho_casa.blend). O nome da peça está em art/modelos/LISTA.md.
#   2. Aba "Scripting" -> abra este arquivo (ou use o que já vem no MODELO-BASE.blend) -> Run Script.
#   3. Pronto: vai para art/modelos/cenario/rancho_casa.glb e o jogo passa a usar.
#
# Objetos cujo nome começa com REF_ (as referências de tamanho e os desenhos) não vão para o jogo.
# Objetos com nome terminado em -col viram só colisão (parede invisível) no Godot.

import os
import bpy

blend = bpy.data.filepath
if not blend:
    raise SystemExit("Salve o arquivo .blend em art/blender/<grupo>/<peça>.blend antes de exportar.")

pasta_blender = os.path.dirname(os.path.dirname(os.path.abspath(blend)))
if os.path.basename(pasta_blender) == "blender":
    raiz_blender = pasta_blender
else:  # .blend direto em art/blender/
    raiz_blender = os.path.dirname(os.path.abspath(blend))
rel = os.path.relpath(os.path.splitext(os.path.abspath(blend))[0], raiz_blender)
destino = os.path.join(os.path.dirname(raiz_blender), "modelos", rel + ".glb")
os.makedirs(os.path.dirname(destino), exist_ok=True)

escondidos = []
for ob in bpy.context.scene.objects:
    if ob.name.startswith("REF_") and not ob.hide_get():
        ob.hide_set(True)
        escondidos.append(ob)
try:
    opcoes = dict(
        filepath=destino,
        export_format="GLB",
        export_yup=True,
        use_visible=True,
        export_apply=True,       # aplica os modificadores
        export_animations=True,  # animações dos personagens e bichos
    )
    try:  # leva a sombra pintada nos vértices (as árvores usam)
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **opcoes)
    except TypeError:
        bpy.ops.export_scene.gltf(**opcoes)
finally:
    for ob in escondidos:
        ob.hide_set(False)

tris = 0
for ob in bpy.context.scene.objects:
    if ob.type == "MESH" and not ob.name.startswith("REF_"):
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
msg = f"Exportado: {destino}  ({tris} triângulos)"
print(msg)
if not bpy.app.background:  # só com o Blender aberto (sem janela, o aviso derruba o Blender)
    bpy.context.window_manager.popup_menu(lambda self, ctx: self.layout.label(text=msg), title="Caminho das Tropas", icon="CHECKMARK")
