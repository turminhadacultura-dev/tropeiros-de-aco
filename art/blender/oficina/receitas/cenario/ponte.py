# Receita: pinguela/ponte de tábuas sobre o rio (art/modelos/cenario/ponte.glb). Referência "Designer (1).png" (Rio Acima).
# 8 m de comprido (eixo Y, de margem a margem), 1,6 m de largura, tabuleiro a 0,9 m; corrimão de corda em moirões.
import random
import pecas as P

madeira = F.material("madeira_ponte", (0.48, 0.34, 0.22))
madeira_clara = F.material("madeira_ponte_clara", (0.64, 0.48, 0.32))
madeira_velha = F.material("madeira_ponte_velha", (0.40, 0.30, 0.21))
corda = F.material("corda", (0.70, 0.58, 0.40))
pedra = F.material("pedra", (0.52, 0.50, 0.46))
rnd = random.Random(3)
partes = []
L, W, Z = 8.0, 1.6, 0.9


def pilares():
    for y in (-L / 2 + 0.3, 0.0, L / 2 - 0.3):
        for x in (-W / 2, W / 2):
            partes.append(F.tora("pilar", (x, y, -1.2), (x, y, Z - 0.12), 0.12, madeira, madeira_clara, lados=7))
        partes.append(F.tora("travessa", (-W / 2 - 0.2, y, Z - 0.15), (W / 2 + 0.2, y, Z - 0.15), 0.09, madeira, madeira_clara, lados=6))
    for k, y in enumerate((-L / 2 + 0.3, L / 2 - 0.3)):   # pedras amontoadas nas cabeceiras
        for j in range(4):
            p = P.elip("pedra%d%d" % (k, j), (rnd.uniform(-1, 1), y + rnd.uniform(-0.4, 0.4), 0.0), (0.45, 0.4, 0.35), pedra, detalhe=1, suave=False)
            F.bagunca(p, 0.06, semente=k * 4 + j)
            partes.append(p)


def longarinas():
    for x in (-W / 2 + 0.2, W / 2 - 0.2):
        partes.append(F.tora("longarina", (x, -L / 2, Z - 0.05), (x, L / 2, Z - 0.05), 0.11, madeira, madeira_clara, lados=6))


def tabuas():
    n = int(L / 0.24)
    for k in range(n):
        y = -L / 2 + 0.12 + k * 0.24
        t = F.caixa("tabua%d" % k, (rnd.uniform(-0.04, 0.04), y, Z + 0.07), (W + rnd.uniform(-0.1, 0.1), 0.21, 0.05),
                    madeira_clara if k % 3 else madeira_velha, giro=(0, rnd.uniform(-2, 2), rnd.uniform(-2, 2)))
        partes.append(t)


def corrimao():
    for x in (-W / 2 - 0.05, W / 2 + 0.05):
        ys = [-L / 2 + 0.3 + k * (L - 0.6) / 4 for k in range(5)]
        for y in ys:
            partes.append(F.tora("moirao", (x, y, Z), (x, y, Z + 1.0), 0.07, madeira, madeira_clara, lados=6))
            partes.append(P.anel("amarra", (x, y, Z + 0.95), 0.08, 0.02, corda, lados=8))
        for a, b in zip(ys, ys[1:]):
            partes.append(P.linha("corda", P.curva((x, a, Z + 0.95), (x, (a + b) / 2, Z + 0.78), (x, b, Z + 0.95), 4), 0.02, corda, lados=4))


PASSOS = [
    ("procurando a referência do rio", lambda: P.desenho(DESENHOS, "Designer (1)", 4.0)),
    ("pilares fincados no rio e pedras nas cabeceiras", pilares),
    ("longarinas de tora", longarinas),
    ("tábuas pregadas", tabuas),
    ("corrimão de corda", corrimao),
    ("juntando", lambda: F.juntar("ponte", partes)),
]
