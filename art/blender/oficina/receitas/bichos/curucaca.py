# Receita: curucaca (art/modelos/bichos/curucaca.glb). ~0,7 m. Pescoço e cabeça cor de palha, corpo cinza,
# barriga preta, pernas vermelhas, bico preto curvo e ponta das asas preta (anda em bando e grita alto).
# Peças "corpo" e "asa" (direita, presa no ombro: x 0,08, altura 0,47 nas medidas do jogo).
import pecas as P
from pecas import G, GR

cinza = F.material("curucaca_cinza", (0.48, 0.47, 0.42), rugosidade=0.7)
cinza_claro = F.material("curucaca_cinza_claro", (0.62, 0.61, 0.56), rugosidade=0.7)
palha = F.material("curucaca_palha", (0.86, 0.70, 0.44), rugosidade=0.7)
preto = F.material("curucaca_preto", (0.10, 0.10, 0.10), rugosidade=0.6)
vermelho = F.material("curucaca_perna", (0.78, 0.33, 0.28))
olho = F.material("curucaca_olho", (0.80, 0.20, 0.10), rugosidade=0.2)
corpo, asa = [], []


def pernas():
    for sx in (-0.045, 0.045):
        corpo.append(P.linha("perna", [G(sx, 0, 0.02), G(sx, 0.33, 0.03)], 0.013, vermelho))
        for a in (-0.05, 0.0, 0.05):
            corpo.append(P.linha("dedo", [G(sx, 0.005, 0.02), G(sx + a, 0.005, -0.07)], 0.006, vermelho, lados=4))


def o_corpo():
    corpo.append(P.elip("corpo", G(0, 0.42, 0.05), GR(0.11, 0.12, 0.22), cinza, giro=(-14, 0, 0)))
    corpo.append(P.elip("barriga", G(0, 0.36, 0.0), GR(0.09, 0.07, 0.14), preto))
    corpo.append(P.elip("cauda", G(0, 0.38, 0.3), GR(0.05, 0.03, 0.1), preto, giro=(-23, 0, 0)))


def pescoco_e_cabeca():
    corpo.append(P.linha("pescoco", [G(0, 0.47, -0.1), G(0, 0.58, -0.14), G(0, 0.65, -0.13)], 0.055, palha, lados=8, raio_fim=0.045))
    corpo.append(P.elip("cabeca", G(0, 0.68, -0.15), GR(0.05, 0.05, 0.06), palha))
    corpo.append(P.elip("cara", G(0, 0.675, -0.19), GR(0.036, 0.03, 0.03), preto))
    corpo.append(P.linha("bico", [G(0, 0.68, -0.2), G(0, 0.665, -0.3), G(0, 0.61, -0.38)], 0.014, preto, lados=6, raio_fim=0.003))
    for sx in (-1, 1):
        corpo.append(P.elip("olho", G(sx * 0.04, 0.69, -0.17), (0.009,) * 3, olho))


def a_asa():
    asa.append(P.elip("asa", G(0.38, 0.47, 0.04), GR(0.31, 0.02, 0.15), cinza_claro))
    asa.append(P.elip("ponta", G(0.64, 0.47, 0.06), GR(0.12, 0.024, 0.12), preto))
    asa.append(P.elip("faixa", G(0.3, 0.472, 0.1), GR(0.22, 0.02, 0.05), cinza))


PASSOS = [
    ("procurando um desenho da curucaca", lambda: P.desenho(DESENHOS, "curucaca", 0.9)),
    ("pernas vermelhas", pernas),
    ("corpo cinza e barriga preta", o_corpo),
    ("pescoço cor de palha e bico curvo", pescoco_e_cabeca),
    ("juntando o corpo", lambda: F.juntar("corpo", corpo)),
    ("a asa com a ponta preta", a_asa),
    ("juntando a asa", lambda: F.juntar("asa", asa)),
]
