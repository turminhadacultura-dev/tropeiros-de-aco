# Receita: pedrão de granito do campo e da beira do rio (art/modelos/vegetacao/rochedo.glb), com versão de longe.
# Referências "Designer (1).png" e "Designer (6).png": blocos grandes, facetados, com líquen e musgo. ~3 m.
import math
import random
import pecas as P

pedra = F.material("pedra", (0.56, 0.53, 0.48), rugosidade=0.95)
liquen = F.material("liquen", (0.78, 0.75, 0.56), rugosidade=1.0)
musgo = F.material("musgo", (0.30, 0.42, 0.16), rugosidade=1.0)
LONGE = 0.3
rnd = random.Random(44)
partes = []


BLOCOS = ((0, 0, 0.55, 1.5, 1.2, 1.0), (1.4, 0.5, 0.3, 0.85, 0.75, 0.6), (-1.2, 0.6, 0.25, 0.8, 0.7, 0.5))


def blocos():
    for k, (x, y, z, rx, ry, rz) in enumerate(BLOCOS):
        b = P.elip("bloco%d" % k, (x, y, z), (rx, ry, rz), pedra, giro=(0, 0, 0 if k == 0 else rnd.uniform(0, 90)), detalhe=1, suave=False)
        F.bagunca(b, rx * 0.07, semente=k)
        partes.append(b)


def manchas():
    x, y, z, rx, ry, rz = BLOCOS[0]
    for k in range(7):
        a = rnd.uniform(0, math.tau)
        e = rnd.uniform(0.0, 0.6)
        d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        p = (x + d[0] * rx * 0.86, y + d[1] * ry * 0.86, z + d[2] * rz * 0.86)
        l = P.elip("liquen%d" % k, p, (0.24, 0.24, 0.07), liquen, detalhe=1)
        from mathutils import Vector
        l.rotation_euler = Vector((d[0] / rx, d[1] / ry, d[2] / rz)).normalized().to_track_quat("Z", "Y").to_euler()
        partes.append(l)
    partes.append(P.elip("musgo", (x + 0.1, y, z + rz * 0.78), (0.75, 0.6, 0.2), musgo, detalhe=2))


PASSOS = [
    ("procurando a referência das pedras", lambda: P.desenho(DESENHOS, "Designer (6)", 3.0)),
    ("três blocos de granito", blocos),
    ("líquen e musgo", manchas),
    ("juntando", lambda: F.juntar("rochedo", partes)),
]
