# Receita: garça-branca (art/modelos/bichos/garca.glb). ~1 m de altura.
# Duas peças, como o jogo monta a ave: "corpo" e "asa" (a asa DIREITA aberta, presa no ombro;
# o jogo espelha para fazer a esquerda e bate as duas). Ombro: x 0,07, altura 0,66 (medidas do jogo).
import pecas as P
from pecas import G, GR

branco = F.material("garca_branco", (0.97, 0.97, 0.95), rugosidade=0.7)
sombra = F.material("garca_sombra", (0.86, 0.87, 0.86), rugosidade=0.7)
preto = F.material("garca_perna", (0.08, 0.08, 0.07))
amarelo = F.material("garca_bico", (0.95, 0.78, 0.18), rugosidade=0.4)
olho = F.material("garca_olho", (0.90, 0.80, 0.20), rugosidade=0.2)
corpo, asa = [], []


def pernas():
    for sx in (-0.05, 0.05):
        corpo.append(P.linha("perna", [G(sx, 0, 0.02), G(sx, 0.26, 0.03), G(sx, 0.5, 0.05)], 0.012, preto))
        for a in (-0.06, 0.0, 0.06):
            corpo.append(P.linha("dedo", [G(sx, 0.005, 0.02), G(sx + a, 0.005, -0.08)], 0.006, preto, lados=4))
        corpo.append(P.linha("dedo_tras", [G(sx, 0.005, 0.02), G(sx, 0.005, 0.07)], 0.005, preto, lados=4))


def o_corpo():
    corpo.append(P.elip("corpo", G(0, 0.6, 0.06), GR(0.1, 0.11, 0.23), branco, giro=(-17, 0, 0)))
    corpo.append(P.elip("cauda", G(0, 0.55, 0.3), GR(0.06, 0.04, 0.12), sombra, giro=(-29, 0, 0)))
    for k, sx in enumerate((-0.04, 0.0, 0.04)):   # plumas finas caindo nas costas
        corpo.append(P.linha("pluma%d" % k, P.curva(G(sx, 0.68, 0.0), G(sx * 1.5, 0.7, 0.25), G(sx * 2, 0.56, 0.4), 4), 0.012, branco, lados=4, raio_fim=0.003))


def pescoco_e_cabeca():
    corpo.append(P.linha("pescoco", [G(0, 0.64, -0.12), G(0, 0.8, -0.09), G(0, 0.9, -0.17), G(0, 0.98, -0.16)], 0.035, branco, lados=8, raio_fim=0.024))
    corpo.append(P.elip("cabeca", G(0, 1.0, -0.19), GR(0.035, 0.035, 0.055), branco))
    corpo.append(P.linha("bico", [G(0, 1.0, -0.23), G(0, 0.997, -0.3), G(0, 0.99, -0.39)], 0.014, amarelo, lados=6, raio_fim=0.002))
    for sx in (-1, 1):
        corpo.append(P.elip("olho", G(sx * 0.028, 1.01, -0.21), (0.008,) * 3, olho))


def a_asa():
    asa.append(P.elip("asa", G(0.37, 0.66, 0.06), GR(0.32, 0.02, 0.14), branco))
    for k in range(5):   # pontas das penas
        asa.append(P.elip("pena%d" % k, G(0.55 + k * 0.03, 0.66, 0.12 + k * 0.012), GR(0.1, 0.012, 0.035), sombra, giro=(0, 0, 0)))


PASSOS = [
    ("procurando um desenho da garça", lambda: P.desenho(DESENHOS, "garca", 1.2)),
    ("pernas pretas compridas", pernas),
    ("corpo branco e plumas", o_corpo),
    ("pescoço em S, cabeça e bico amarelo", pescoco_e_cabeca),
    ("juntando o corpo", lambda: F.juntar("corpo", corpo)),
    ("a asa (o jogo faz a outra e bate as duas)", a_asa),
    ("juntando a asa", lambda: F.juntar("asa", asa)),
]
