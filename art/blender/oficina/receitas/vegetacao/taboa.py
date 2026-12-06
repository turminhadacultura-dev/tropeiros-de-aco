# Receita: touceira de taboa da beira da lagoa e do rio (art/modelos/vegetacao/taboa.glb), com versão de longe.
# Do desenho "lagoa das garças.png": folhas compridas em fita e as espigas marrons (charutos). ~1,8 m.
import math
import random
import pecas as P

folha = F.material("folha_taboa", (0.42, 0.55, 0.22), rugosidade=0.9)
folha_seca = F.material("folha_taboa_seca", (0.70, 0.62, 0.35), rugosidade=1.0)
espiga = F.material("espiga_taboa", (0.40, 0.24, 0.12), rugosidade=1.0)
haste = F.material("haste_taboa", (0.50, 0.55, 0.28))
LONGE = 0.4
rnd = random.Random(12)
partes = []


def folhas():
    for k in range(22):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.0, 0.35)
        base = (math.cos(a) * r, math.sin(a) * r, 0)
        h = rnd.uniform(1.1, 1.8)
        d = rnd.uniform(0, math.tau)
        cai = rnd.uniform(0.1, 0.45)
        meio = (base[0] + math.cos(d) * cai * 0.3, base[1] + math.sin(d) * cai * 0.3, h * 0.6)
        ponta = (base[0] + math.cos(d) * cai, base[1] + math.sin(d) * cai, h)
        mat = folha_seca if k % 6 == 0 else folha
        f = P.linha("folha%d" % k, P.curva(base, meio, ponta, 4), 0.03, mat, lados=3, raio_fim=0.004)
        f.scale = (1.0, 1.0, 1.0)
        partes.append(f)


def espigas():
    for k in range(6):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.05, 0.3)
        x, y = math.cos(a) * r, math.sin(a) * r
        h = rnd.uniform(1.3, 1.9)
        partes.append(P.linha("haste%d" % k, [(x, y, 0), (x + 0.03, y, h)], 0.01, haste, lados=4))
        partes.append(F.cilindro("espiga%d" % k, (x + 0.03, y, h - 0.32), 0.035, 0.24, espiga, lados=6, suave=True))
        partes.append(P.linha("ponta%d" % k, [(x + 0.03, y, h - 0.08), (x + 0.03, y, h + 0.1)], 0.005, haste, lados=3))


PASSOS = [
    ("procurando o desenho da lagoa", lambda: P.desenho(DESENHOS, "lagoa", 2.0)),
    ("folhas compridas em fita", folhas),
    ("espigas marrons", espigas),
    ("juntando", lambda: F.juntar("taboa", partes)),
]
