# Receita: tufo de capim do campo (art/modelos/vegetacao/capim.glb). ~0,6 m. São MILHARES no chão:
# só lâminas finas (~40 triângulos). Material "capim" (o jogo põe a cor e o vento).
import math
import random

capim = F.material("capim", (0.55, 0.60, 0.25), rugosidade=1.0)
rnd = random.Random(4242)
laminas = []


def tufo():
    for b in range(7):
        a = rnd.uniform(0, math.tau)
        off = (math.cos(a) * rnd.uniform(0.02, 0.1), math.sin(a) * rnd.uniform(0.02, 0.1))
        face = rnd.uniform(0, math.tau)
        lado = (math.cos(face), math.sin(face))
        inc = rnd.uniform(0.05, 0.25)
        h = rnd.uniform(0.3, 0.62)
        w = 0.045
        vs, fs = [], []
        for k in range(3):
            t = k / 3
            px = off[0] + math.cos(a) * inc * t * t
            py = off[1] + math.sin(a) * inc * t * t
            ww = w * (1 - t)
            vs += [(px - lado[0] * ww, py - lado[1] * ww, h * t), (px + lado[0] * ww, py + lado[1] * ww, h * t)]
        vs.append((off[0] + math.cos(a) * inc, off[1] + math.sin(a) * inc, h))
        fs = [(0, 1, 3, 2), (2, 3, 4)]
        laminas.append(F.malha("lamina%d" % b, vs, fs, capim))


PASSOS = [
    ("sete lâminas de capim", tufo),
    ("juntando", lambda: F.juntar("capim", laminas)),
]
