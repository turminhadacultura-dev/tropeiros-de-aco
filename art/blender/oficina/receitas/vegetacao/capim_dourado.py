# Receita: touceira de capim dourado alto (art/modelos/vegetacao/capim_dourado.glb). ~1 m.
# Referência "Designer (2).png": capim-barba-de-bode dourado à beira da trilha. Material "capim_dourado".
import math
import random

capim = F.material("capim_dourado", (0.82, 0.62, 0.28), rugosidade=1.0)
base = F.material("capim_dourado_base", (0.55, 0.45, 0.22), rugosidade=1.0)
rnd = random.Random(99)
laminas = []


def touceira():
    for b in range(16):
        a = rnd.uniform(0, math.tau)
        off = (math.cos(a) * rnd.uniform(0.0, 0.15), math.sin(a) * rnd.uniform(0.0, 0.15))
        face = a + math.pi / 2
        lado = (math.cos(face), math.sin(face))
        inc = rnd.uniform(0.15, 0.5)
        h = rnd.uniform(0.6, 1.05)
        w = 0.04
        vs = []
        for k in range(3):
            t = k / 3
            px = off[0] + math.cos(a) * inc * t * t
            py = off[1] + math.sin(a) * inc * t * t
            ww = w * (1 - t * 0.8)
            vs += [(px - lado[0] * ww, py - lado[1] * ww, h * t), (px + lado[0] * ww, py + lado[1] * ww, h * t)]
        vs.append((off[0] + math.cos(a) * inc * 1.1, off[1] + math.sin(a) * inc * 1.1, h * 0.95))
        laminas.append(F.malha("lamina%d" % b, vs, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)], base if b % 4 == 0 else capim))


PASSOS = [
    ("lâminas compridas e douradas", touceira),
    ("juntando", lambda: F.juntar("capim_dourado", laminas)),
]
