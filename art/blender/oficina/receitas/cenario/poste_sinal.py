# Receita: poste com placa na toca (art/modelos/cenario/poste_sinal.glb). ~1,8 m.
# O jogo escreve o texto na FRENTE (-Y) da tábua, a 1,55 m de altura: tábua lisa de 1,3 × 0,5 m, 6 cm de grossura.
import pecas as P

madeira = F.material("madeira_poste", (0.36, 0.25, 0.16))
tabua = F.material("madeira_tabua", (0.60, 0.46, 0.30))
prego = F.material("ferro_prego", (0.12, 0.11, 0.10), rugosidade=0.5, metal=0.8)
partes = []


def poste():
    p = F.tora("poste", (0, 0.06, -0.2), (0, 0.06, 1.85), 0.06, madeira, lados=7)
    F.bagunca(p, 0.006, semente=2)
    partes.append(p)


def tabua_():
    t = F.caixa("tabua", (0, -0.0, 1.55), (1.3, 0.06, 0.5), tabua, giro=(0, 1.5, 0), chanfro=0.008)
    F.bagunca(t, 0.004, semente=3)
    partes.append(t)
    for x in (-0.55, 0.55):
        partes.append(F.cilindro("prego", (x, 0.03, 1.55), 0.012, 0.01, prego, lados=6, giro=(-90, 0, 0)))
    partes.append(F.caixa("ponta", (0.72, 0, 1.55), (0.15, 0.058, 0.35), tabua, giro=(0, 45, 0)))


PASSOS = [
    ("procurando um desenho do poste", lambda: P.desenho(DESENHOS, "poste_sinal", 2.0)),
    ("poste fincado", poste),
    ("tábua em forma de seta, pregada atrás", tabua_),
    ("juntando", lambda: F.juntar("poste_sinal", partes)),
]
