# Receita: bandeira do bando do Corvo, um pano vermelho rasgado pendurado numa corda
# (art/modelos/cenario/bandeira_corvo.glb). Do desenho acampamentos.png. Corda de 3 m entre dois paus (eixo X).
# O pano é um objeto à parte chamado "Pano" (o jogo pode balançá-lo); origem no alto, na corda.
import math
import pecas as P

madeira = F.material("madeira", (0.38, 0.26, 0.16))
corda = F.material("corda", (0.66, 0.56, 0.40))
vermelho = F.material("pano_vermelho", (0.72, 0.16, 0.09), rugosidade=1.0)
vermelho_esc = F.material("pano_vermelho_escuro", (0.50, 0.10, 0.06), rugosidade=1.0)
preto = F.material("corvo_pintado", (0.06, 0.05, 0.05), rugosidade=1.0)
partes = []
X, Z = 1.5, 2.6


def paus():
    for s in (-1, 1):
        partes.append(F.tora("pau%d" % (s + 1), (s * X, 0, -0.3), (s * (X - 0.06), 0, Z + 0.2), 0.06, madeira, lados=6))
    pts = [(-X, 0, Z), (-0.6, 0, Z - 0.12), (0, 0, Z - 0.15), (0.6, 0, Z - 0.12), (X, 0, Z)]
    partes.append(P.linha("corda", pts, 0.012, corda, lados=4))


def pano():
    n, m = 8, 6
    vs, fs = [], []
    L, A = 1.1, 1.0
    for i in range(n + 1):
        u = i / n
        for j in range(m + 1):
            v = j / m
            x = -L / 2 + u * L
            rasgo = 0.12 * (math.sin(u * 17) * 0.5 + 0.5) * v ** 3
            z = Z - 0.15 - v * (A - rasgo)
            y = 0.06 * math.sin(u * math.pi * 2 + v * 2) * v
            vs.append((x, y, z))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + m + 1, a + m + 2, a + 1))
    lista = [F.malha("pano", vs, fs, vermelho)]
    # corvo pintado no meio (dos dois lados)
    for y in (-0.03, 0.03):
        lista.append(P.elip("corvo_corpo", (0, y, Z - 0.6), (0.14, 0.01, 0.08), preto, giro=(0, 15, 0)))
        lista.append(P.elip("corvo_asa", (0.06, y, Z - 0.5), (0.18, 0.01, 0.04), preto, giro=(0, -30, 0)))
        lista.append(P.elip("corvo_cabeca", (-0.15, y, Z - 0.54), (0.05, 0.01, 0.045), preto))
    lista.append(F.caixa("barra", (0, 0, Z - 0.15), (L + 0.05, 0.03, 0.06), vermelho_esc))
    p = F.juntar("Pano", lista)
    P.pivo(p, (0, 0, Z - 0.15))


PASSOS = [
    ("procurando o desenho do acampamento", lambda: P.desenho(DESENHOS, "acampamentos", 3.0)),
    ("dois paus e a corda", paus),
    ("juntando os paus", lambda: F.juntar("bandeira_corvo", partes)),
    ("o pano vermelho com o corvo (peça à parte: Pano)", pano),
]
