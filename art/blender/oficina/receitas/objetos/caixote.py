# Receita: caixote de tábuas (art/modelos/objetos/caixote.glb). 0,6 × 0,44 × 0,4 m.
import pecas as P

tabua = F.material("tabua", (0.52, 0.38, 0.24))
tabua_esc = F.material("tabua_escura", (0.40, 0.28, 0.17))
prego = F.material("prego", (0.15, 0.14, 0.13), metal=0.8, rugosidade=0.5)
partes = []
W, D, H = 0.6, 0.44, 0.4


def caixa():
    partes.append(F.caixa("miolo", (0, 0, H / 2), (W - 0.02, D - 0.02, H - 0.02), tabua_esc))
    for k in range(3):   # tábuas dos lados, com frestas
        z = 0.07 + k * 0.13
        for s in (-1, 1):
            t = F.caixa("lado%d%d" % (k, s), (0, s * D / 2, z), (W, 0.02, 0.11), tabua, chanfro=0.004)
            F.bagunca(t, 0.003, semente=k * 2 + s)
            partes.append(t)
            partes.append(F.caixa("ponta%d%d" % (k, s), (s * W / 2, 0, z), (0.02, D, 0.11), tabua, chanfro=0.004))
    for k in range(3):
        partes.append(F.caixa("tampa%d" % k, (0, (k - 1) * 0.145, H), (W + 0.02, 0.135, 0.02), tabua, chanfro=0.004))


def ripas():
    for sx in (-1, 1):
        for sy in (-1, 1):
            partes.append(F.caixa("canto%d%d" % (sx, sy), (sx * (W / 2 - 0.03), sy * (D / 2 + 0.012), H / 2), (0.05, 0.02, H), tabua_esc))
            partes.append(F.cilindro("prego%d%d" % (sx, sy), (sx * (W / 2 - 0.03), sy * (D / 2 + 0.022), 0.33), 0.008, 0.005, prego, lados=5, giro=(90, 0, 0)))


PASSOS = [
    ("procurando um desenho do caixote", lambda: P.desenho(DESENHOS, "caixote", 0.6)),
    ("tábuas com frestas", caixa),
    ("ripas dos cantos e pregos", ripas),
    ("juntando", lambda: F.juntar("caixote", partes)),
]
