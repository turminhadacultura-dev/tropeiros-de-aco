# Tira fotos de um .blend (frente e três quartos) para conferir o modelo sem abrir a janela.
#   blender -b art/blender/cenario/placa_trilha.blend --python art/blender/oficina/previa.py -- C:/pasta/saida
import math
import os
import sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
saida = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos")
os.makedirs(saida, exist_ok=True)
nome = os.path.splitext(os.path.basename(bpy.data.filepath))[0]

cena = bpy.context.scene
objs = [o for o in cena.objects if o.type == "MESH" and not o.name.startswith("REF_")]
for o in cena.objects:
    if o.name.startswith("REF_") and o.type != "EMPTY":
        o.hide_render = True
lo = Vector((1e9, 1e9, 1e9))
hi = -lo
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w))
        hi = Vector(map(max, hi, w))
centro = (lo + hi) / 2
raio = max((hi - lo).length / 2, 0.3)

cena.render.engine = "BLENDER_WORKBENCH"
cena.display.shading.light = "STUDIO"
cena.display.shading.color_type = "MATERIAL"
cena.display.shading.show_shadows = True
cena.display.shading.show_cavity = True
cena.render.resolution_x = 900
cena.render.resolution_y = 900
cena.render.film_transparent = False
cena.world = cena.world or bpy.data.worlds.new("mundo")

cam_data = bpy.data.cameras.new("REF_cam")
cam_data.lens = 50
cam = bpy.data.objects.new("REF_cam", cam_data)
cena.collection.objects.link(cam)
cena.camera = cam

vistas = {"frente": (0, -1, 0.15), "tres_quartos": (0.8, -1, 0.55), "lado": (1, 0, 0.1), "costas": (-0.5, 1, 0.3)}
for v, d in vistas.items():
    d = Vector(d).normalized()
    cam.location = centro + d * raio * 3.6
    cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    cena.render.filepath = os.path.join(saida, "%s_%s.png" % (nome, v))
    bpy.ops.render.render(write_still=True)
print("PREVIA_OK", saida)
