# Receita: marco de pedra antigo, com cruz entalhada e musgo (art/modelos/objetos/marco_antigo.glb). ~1,6 m.
import random
import pecas as P

pedra = F.material("pedra_marco", (0.36, 0.35, 0.31))
pedra_esc = F.material("pedra_marco_escura", (0.30, 0.29, 0.26))
entalhe = F.material("entalhe", (0.18, 0.17, 0.15))
musgo = F.material("musgo", (0.25, 0.38, 0.12), rugosidade=1.0)
liquen = F.material("liquen", (0.70, 0.68, 0.45), rugosidade=1.0)
partes = []


def pedra_alta():
    p = F.caixa("marco", (0, 0, 0.75), (0.44, 0.32, 1.5), pedra, giro=(0, 2.3, 0), chanfro=0.03)
    F.bagunca(p, 0.012, semente=7)
    partes.append(p)
    partes.append(F.caixa("capitel", (0.03, 0, 1.55), (0.5, 0.38, 0.12), pedra_esc, giro=(0, 2.3, 0), chanfro=0.02))
    partes.append(F.caixa("base", (0, 0, 0.05), (0.62, 0.48, 0.14), pedra_esc, chanfro=0.03))


def cruz():
    partes.append(F.caixa("cruz_v", (0.02, -0.165, 1.05), (0.05, 0.02, 0.44), entalhe))
    partes.append(F.caixa("cruz_h", (0.02, -0.165, 1.12), (0.24, 0.02, 0.05), entalhe))
    partes.append(F.caixa("ano", (0.02, -0.165, 0.62), (0.2, 0.02, 0.04), entalhe))


def musgo_e_liquen():
    rnd = random.Random(3)
    partes.append(P.elip("musgo_pe", (0.1, 0.05, 0.12), (0.2, 0.18, 0.1), musgo, detalhe=1))
    partes.append(P.elip("musgo_topo", (-0.12, 0.05, 1.6), (0.1, 0.1, 0.04), musgo, detalhe=1))
    for k in range(5):
        partes.append(P.elip("liquen%d" % k, (rnd.uniform(-0.18, 0.18), 0.165, rnd.uniform(0.3, 1.3)), (0.04, 0.008, 0.03), liquen, detalhe=1))
    for k in range(4):
        partes.append(F.tufo("capim%d" % k, (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.3, 0.3), 0), 0.12, 0.2, musgo, pontas=6, semente=k))


def sinais():
    v = F.material("sinal_vermelho", (0.70, 0.20, 0.12))
    partes.append(P.anel("espiral1", (0.02, -0.168, 1.32), 0.08, 0.012, v, eixo="y", lados=12, de=0, ate=5.5))
    partes.append(P.anel("espiral2", (0.02, -0.168, 1.32), 0.04, 0.012, v, eixo="y", lados=8, de=0, ate=5.0))
    partes.append(F.caixa("traco", (0.02, -0.168, 1.18), (0.18, 0.01, 0.025), v))
    for d in (-1, 1):
        partes.append(F.caixa("triangulo%d" % (d + 1), (0.02 + d * 0.04, -0.168, 0.4), (0.1, 0.01, 0.022), v, giro=(0, d * 55, 0)))


PASSOS = [
    ("procurando um desenho do marco", lambda: P.desenho(DESENHOS, "marco", 1.8)),
    ("pedra alta, um pouco torta", pedra_alta),
    ("cruz entalhada", cruz),
    ("sinais antigos pintados de vermelho", sinais),
    ("musgo, liquens e capim no pé", musgo_e_liquen),
    ("juntando", lambda: F.juntar("marco_antigo", partes)),
]
