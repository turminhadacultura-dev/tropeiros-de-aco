# Receita: cordão de bandeirolas vermelhas entre moirões (art/modelos/cenario/bandeirolas.glb).
# Referência "Designer (6).png": marca o caminho do bando. 4 m (eixo X).
import pecas as P

madeira = F.material("madeira", (0.42, 0.30, 0.19))
corda = F.material("corda", (0.66, 0.56, 0.40))
vermelho = F.material("bandeirola", (0.72, 0.18, 0.10), rugosidade=1.0)
claro = F.material("bandeirola_desenho", (0.95, 0.85, 0.70), rugosidade=1.0)
partes = []
X, Z = 2.0, 1.15


def moiroes():
    for s in (-1, 1):
        partes.append(F.tora("moirao%d" % (s + 1), (s * X, 0, -0.2), (s * X, 0, 1.3), 0.07, madeira, lados=6))
    partes.append(P.linha("corda", P.curva((-X, 0, Z), (0, 0, Z - 0.35), (X, 0, Z), 8), 0.012, corda, lados=4))


def bandeirolas():
    for k in range(9):
        t = (k + 0.5) / 9
        x = -X + t * 2 * X
        z = Z - 0.35 * 4 * t * (1 - t) * 0.5 - 0.01
        vs = [(x - 0.13, 0, z), (x + 0.13, 0, z), (x, 0, z - 0.3)]
        partes.append(F.malha("bandeirola%d" % k, vs, [(0, 1, 2)], vermelho))
        partes.append(P.elip("marca%d" % k, (x, -0.004, z - 0.1), (0.04, 0.003, 0.03), claro, detalhe=1))


PASSOS = [
    ("dois moirões e a corda", moiroes),
    ("bandeirolas vermelhas", bandeirolas),
    ("juntando", lambda: F.juntar("bandeirolas", partes)),
]
