# Receita: sela de tropeiro num cavalete (art/modelos/objetos/sela.glb). ~1,1 m de comprido (eixo Y), 0,8 m de alto.
import pecas as P

madeira = F.material("madeira", (0.42, 0.30, 0.19))
baixeiro = F.material("baixeiro", (0.62, 0.12, 0.08))
listra = F.material("listra", (0.85, 0.70, 0.30))
couro = F.material("couro", (0.45, 0.22, 0.09), rugosidade=0.6)
couro_esc = F.material("couro_escuro", (0.30, 0.15, 0.06), rugosidade=0.6)
pelego = F.material("pelego", (0.88, 0.82, 0.68), rugosidade=1.0)
ferro = F.material("ferro", (0.55, 0.55, 0.58), rugosidade=0.4, metal=0.8)
partes = []


def cavalete():
    partes.append(F.caixa("trave", (0, 0, 0.55), (0.14, 1.1, 0.12), madeira, chanfro=0.01))
    for sx in (-1, 1):
        for sy in (-1, 1):
            partes.append(F.tora("pe%d%d" % (sx + 1, sy + 1), (sx * 0.24, sy * 0.42, 0), (sx * 0.03, sy * 0.42, 0.53), 0.035, madeira, lados=5))
    for sy in (-1, 1):
        partes.append(F.caixa("travessa%d" % (sy + 1), (0, sy * 0.42, 0.2), (0.4, 0.04, 0.05), madeira))


def manta():
    partes.append(F.caixa("baixeiro", (0, 0, 0.625), (0.62, 0.84, 0.03), baixeiro))
    for sx in (-1, 1):
        partes.append(F.caixa("aba%d" % (sx + 1), (sx * 0.31, 0, 0.5), (0.03, 0.8, 0.26), baixeiro))
        partes.append(F.caixa("listra%d" % (sx + 1), (sx * 0.325, 0, 0.42), (0.01, 0.8, 0.04), listra))


def arreio():
    partes.append(P.elip("assento", (0, 0, 0.68), (0.24, 0.34, 0.07), couro))
    partes.append(P.elip("cabeca", (0, -0.27, 0.76), (0.09, 0.06, 0.08), couro_esc))
    partes.append(P.elip("patilha", (0, 0.29, 0.75), (0.18, 0.05, 0.08), couro_esc))
    for sx in (-1, 1):
        partes.append(P.elip("aba_couro%d" % (sx + 1), (sx * 0.23, 0, 0.6), (0.04, 0.26, 0.12), couro, giro=(0, sx * 20, 0)))


def pelego_por_cima():
    p = P.elip("pelego", (0, 0.02, 0.73), (0.2, 0.24, 0.04), pelego, detalhe=3)
    F.bagunca(p, 0.012, semente=3)
    partes.append(p)


def estribos():
    for sx in (-1, 1):
        partes.append(P.linha("loro%d" % (sx + 1), [(sx * 0.27, 0, 0.66), (sx * 0.33, 0, 0.45), (sx * 0.35, 0, 0.3)], 0.012, couro_esc))
        partes.append(P.anel("estribo%d" % (sx + 1), (sx * 0.35, 0, 0.24), 0.06, 0.012, ferro, eixo="x"))
    partes.append(P.linha("cincha", [(-0.3, 0.05, 0.5), (-0.2, 0.05, 0.42), (0.2, 0.05, 0.42), (0.3, 0.05, 0.5)], 0.02, couro_esc))


PASSOS = [
    ("procurando um desenho da sela", lambda: P.desenho(DESENHOS, "sela", 1.0)),
    ("cavalete de madeira", cavalete),
    ("baixeiro vermelho listrado", manta),
    ("arreio de couro", arreio),
    ("pelego de lã por cima", pelego_por_cima),
    ("loros, estribos e cincha", estribos),
    ("juntando", lambda: F.juntar("sela", partes)),
]
