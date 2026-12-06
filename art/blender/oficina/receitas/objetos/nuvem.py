# Receita: nuvem fofa do desafio "a nuvem com forma" (art/modelos/objetos/nuvem.glb). ~55 m.
import random
import pecas as P

branco = F.material("nuvem", (1.0, 1.0, 1.0), rugosidade=1.0)
sombra = F.material("nuvem_baixo", (0.85, 0.86, 0.90), rugosidade=1.0)
partes = []


def bolas():
    rnd = random.Random(9)
    for k in range(14):
        x, z, y = rnd.uniform(-26, 26), rnd.uniform(0, 6), rnd.uniform(-12, 12)
        r = rnd.uniform(9, 15) * (1 - abs(x) / 45)
        partes.append(P.elip("bola%d" % k, (x, y, z), (r, r, r * 0.7), branco, detalhe=2))


def base():
    partes.append(P.elip("base", (0, 0, -3), (30, 14, 5), sombra, detalhe=2))


PASSOS = [
    ("bolas de algodão", bolas),
    ("base achatada, mais cinza", base),
    ("juntando", lambda: F.juntar("nuvem", partes)),
]
