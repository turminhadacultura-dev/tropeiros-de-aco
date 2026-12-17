"""Abrir art/blender/cenario/marca_facao.blend a partir da raiz do jogo.
Preservar o contraste do corte nas duas faces, inclusive nos rastros falsos.
"""
from pathlib import Path
import bpy

bpy.ops.object.select_all(action="DESELECT")
obj = bpy.data.objects["marca_facao"]
obj.select_set(True)
assert len({p.material_index for p in obj.data.polygons}) == 4
bpy.ops.export_scene.gltf(
    filepath=str(Path.cwd() / "art/modelos/cenario/marca_facao.glb"),
    use_selection=True, export_format="GLB", export_yup=True)
