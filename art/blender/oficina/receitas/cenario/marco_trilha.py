# Receita: marco de pedra da beira da trilha, um a cada 100 m (art/modelos/cenario/marco_trilha.glb). ~1,6 m.
# O jogo grava o número dos DOIS lados (frente -Y e trás +Y) a 1,15 m de altura, a 15,5 cm do centro:
# as duas faces largas ficam lisas e a pedra tem 30 cm de grossura.
import random
import pecas as P

pedra = F.material("pedra_marco", (0.66, 0.65, 0.62))
pedra_esc = F.material("pedra_marco_escura", (0.52, 0.51, 0.48))
liquen = F.material("liquen", (0.74, 0.72, 0.52), rugosidade=1.0)
musgo = F.material("musgo", (0.25, 0.38, 0.12), rugosidade=1.0)
terra = F.material("terra", (0.40, 0.30, 0.20), rugosidade=1.0)
partes = []


def pedra_alta():
    partes.append(F.caixa("marco", (0, 0, 0.62), (0.48, 0.3, 1.44), pedra, chanfro=0.025))
    # topo arredondado (meia roda deitada no eixo Y)
    partes.append(F.cilindro("topo", (0, 0.15, 1.34), 0.24, 0.3, pedra, lados=14, giro=(90, 0, 0)))
    for k, (x, z) in enumerate(((-0.15, 0.4), (0.17, 0.9), (-0.05, 1.45))):
        for y in (-0.152, 0.152):
            partes.append(P.elip("liquen%d%d" % (k, y > 0), (x, y, z), (0.05, 0.006, 0.035), liquen, detalhe=1))
    b = F.caixa("base", (0, 0, -0.03), (0.68, 0.48, 0.2), pedra_esc, chanfro=0.04)
    F.bagunca(b, 0.015, semente=2)
    partes.append(b)


def pe():
    rnd = random.Random(4)
    partes.append(P.elip("terra", (0, 0, -0.02), (0.55, 0.42, 0.06), terra, detalhe=1))
    for k in range(3):
        partes.append(F.tufo("capim%d" % k, (rnd.choice((-0.3, 0.3)), rnd.uniform(-0.25, 0.25), 0), 0.12, 0.22, musgo, pontas=6, semente=k))
    partes.append(P.elip("musgo", (0.2, 0.12, 0.12), (0.06, 0.04, 0.1), musgo, detalhe=1))


PASSOS = [
    ("procurando um desenho do marco", lambda: P.desenho(DESENHOS, "marco_trilha", 1.8)),
    ("pedra clara com as faces lisas (o número vai nelas)", pedra_alta),
    ("terra e capim no pé", pe),
    ("juntando", lambda: F.juntar("marco_trilha", partes)),
]
