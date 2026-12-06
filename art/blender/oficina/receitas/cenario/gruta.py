# Receita: gruta no barranco, com raízes descendo pela boca (art/modelos/cenario/gruta.glb).
# Referências "Designer (1).png" e "Designer (2).png". ~5 m de largura, 3 m de altura; a boca escura olha para -Y.
import math
import random
import pecas as P

pedra = F.material("pedra", (0.52, 0.48, 0.42))
pedra_esc = F.material("pedra_escura", (0.38, 0.35, 0.31))
escuro = F.material("dentro_gruta", (0.03, 0.03, 0.03), rugosidade=1.0)
raiz = F.material("raiz", (0.40, 0.28, 0.18))
musgo = F.material("musgo", (0.30, 0.42, 0.16), rugosidade=1.0)
vermelho = F.material("sinal_vermelho", (0.80, 0.80, 0.74))
rnd = random.Random(8)
partes = []


def barranco():
    b = P.elip("barranco", (0, 0.8, 0.6), (2.6, 1.8, 2.2), pedra, detalhe=3, suave=False)
    for v in b.data.vertices:
        if v.co.z < -0.27:
            v.co.z = -0.27
    b.data.update()
    F.bagunca(b, 0.14, semente=2)
    partes.append(b)
    for k in range(6):
        a = rnd.uniform(-1.2, 1.2)
        p = P.elip("bloco%d" % k, (math.sin(a) * 2.3, -0.3 + math.cos(a) * 0.4, rnd.uniform(0.2, 1.8)), (0.6, 0.5, 0.45), pedra_esc, detalhe=1, suave=False)
        F.bagunca(p, 0.06, semente=k)
        partes.append(p)


def boca():
    partes.append(P.elip("boca", (0, -0.85, 0.75), (0.9, 0.35, 0.95), escuro, detalhe=2))
    partes.append(F.caixa("chao_boca", (0, -1.0, 0.02), (1.6, 0.6, 0.06), pedra_esc))
    # sinal pintado de branco ao lado da boca (sol), como no desenho
    partes.append(P.anel("sol", (1.25, -1.32, 1.3), 0.12, 0.015, vermelho, eixo="y", lados=12))
    for k in range(6):
        a = k * math.tau / 6
        partes.append(F.caixa("raio%d" % k, (1.25, -1.33, 1.3 + 0), (0.012, 0.01, 0.08), vermelho, giro=(0, math.degrees(a), 0)))


def raizes():
    for k in range(9):
        x0 = rnd.uniform(-1.6, 1.6)
        topo = (x0, -0.6, 2.4 + rnd.uniform(-0.2, 0.3))
        meio = (x0 * 0.85 + rnd.uniform(-0.2, 0.2), -1.25, 1.6)
        fim = (x0 * 0.75 + rnd.uniform(-0.3, 0.3), -1.2, rnd.uniform(0.1, 0.9))
        partes.append(P.linha("raiz%d" % k, P.curva(topo, meio, fim, 5), rnd.uniform(0.05, 0.09), raiz, lados=5, raio_fim=0.015))


def mato():
    partes.append(P.elip("musgo_topo", (0, 0.6, 2.7), (1.8, 1.3, 0.25), musgo, detalhe=2))
    for k in range(5):
        partes.append(F.tufo("capim%d" % k, (rnd.uniform(-2.4, 2.4), rnd.uniform(-1.6, -0.9), 0), 0.25, 0.4, musgo, pontas=7, semente=k))


PASSOS = [
    ("procurando a referência da gruta", lambda: P.desenho(DESENHOS, "Designer (1)", 4.0)),
    ("barranco de pedra", barranco),
    ("a boca escura e um sinal pintado", boca),
    ("raízes descendo pela boca", raizes),
    ("musgo e capim", mato),
    ("juntando", lambda: F.juntar("gruta", partes)),
]
