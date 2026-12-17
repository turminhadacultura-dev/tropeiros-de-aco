"""Blender em segundo plano, abrir art/blender/cenario/fita.blend a partir da raiz do jogo."""
from pathlib import Path
import bpy

root = Path.cwd()
flag = bpy.data.objects["Fita"]
mesh = bpy.data.meshes.new("Pano com dobra e bainha")
flag.data = mesh
for name, rgb in [("Urucum", (0.83, .022, .009)), ("Avesso", (.44, .008, .004)),
                  ("Bainha", (1, .32, .055)), ("Vinco", (.63, .013, .004))]:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .87
    mesh.materials.append(mat)

verts, faces, colors = [], [], []
# Duas tiras de comprimentos diferentes, com ponta recortada e dobra central.
for side, rows in enumerate([
    [(0,0,0),(.04,.14,.02),(.02,.29,-.04),(-.04,.46,-.035),(.01,.63,-.13),(.08,.85,-.16)],
    [(0,0,0),(-.08,.09,-.09),(-.13,.16,-.21),(-.11,.26,-.32),(-.17,.27,-.47),(-.23,.34,-.63)]
]):
    for i,(x,y,z) in enumerate(rows):
        start = len(verts)
        for j,t in enumerate([-1,-.86,0,.86,1]):
            width = t * (.035 if not i else .102)
            notch = .093 if i == len(rows)-1 and j == 2 else 0
            fold = .024 if j == 2 else 0
            if side:
                verts.append((x+width*.75,y+width*.7-fold,z+notch))
            else:
                verts.append((x+fold+width*.38,y-notch,z+width))
            if i and j:
                k = start+j
                faces.append((k-6,k-5,k,k-1))
                colors.append(2 if j in (1,4) else [0,3,1][j-2+side])
mesh.from_pydata(verts, [], faces)
mesh.update()
for poly, color in zip(mesh.polygons,colors):
    poly.material_index = color
bpy.ops.object.select_all(action="DESELECT")
for name in ["fita","Fita"]:
    bpy.data.objects[name].select_set(True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/"art/blender/cenario/fita_picada.blend"))
bpy.ops.export_scene.gltf(filepath=str(root/"art/modelos/cenario/fita_picada.glb"),
                          use_selection=True, export_format="GLB", export_yup=True)
