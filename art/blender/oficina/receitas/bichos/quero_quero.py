# Receita: quero-quero (art/modelos/bichos/quero_quero.glb). ~0,4 m (o jogo aumenta 20%).
# Costas pardas, peito preto, barriga branca, cabeça cinza com o topete preto, olho vermelho e o
# esporão vermelho na asa (usa para defender o ninho). Peças "corpo" e "asa" (direita; ombro x 0,055, altura 0,25).
import pecas as P
from pecas import G, GR

pardo = F.material("qq_pardo", (0.56, 0.53, 0.46), rugosidade=0.7)
pardo_claro = F.material("qq_pardo_claro", (0.66, 0.63, 0.55), rugosidade=0.7)
preto = F.material("qq_preto", (0.05, 0.05, 0.05), rugosidade=0.6)
branco = F.material("qq_branco", (0.96, 0.96, 0.94), rugosidade=0.7)
cinza = F.material("qq_cinza", (0.60, 0.60, 0.58), rugosidade=0.7)
rosa = F.material("qq_perna", (0.85, 0.45, 0.45))
vermelho = F.material("qq_vermelho", (0.85, 0.10, 0.08), rugosidade=0.3)
verde = F.material("qq_brilho_verde", (0.25, 0.42, 0.30), rugosidade=0.4, metal=0.3)
corpo, asa = [], []


def pernas():
    for sx in (-0.03, 0.03):
        corpo.append(P.linha("perna", [G(sx, 0, 0.01), G(sx, 0.17, 0.02)], 0.008, rosa))
        for a in (-0.03, 0.0, 0.03):
            corpo.append(P.linha("dedo", [G(sx, 0.004, 0.01), G(sx + a, 0.004, -0.045)], 0.004, rosa, lados=4))


def o_corpo():
    corpo.append(P.elip("corpo", G(0, 0.22, 0.03), GR(0.07, 0.075, 0.14), pardo, giro=(-9, 0, 0)))
    corpo.append(P.elip("ombro_verde", G(0, 0.25, 0.02), GR(0.065, 0.05, 0.08), verde))
    corpo.append(P.elip("peito", G(0, 0.235, -0.07), GR(0.066, 0.06, 0.05), preto))
    corpo.append(P.elip("barriga", G(0, 0.18, 0.02), GR(0.06, 0.05, 0.1), branco))
    corpo.append(P.elip("cauda", G(0, 0.2, 0.17), GR(0.045, 0.015, 0.05), preto))


def cabeca():
    corpo.append(P.elip("cabeca", G(0, 0.32, -0.09), GR(0.04, 0.042, 0.045), cinza))
    corpo.append(P.elip("testa", G(0, 0.3, -0.125), GR(0.028, 0.038, 0.02), preto))
    corpo.append(P.linha("topete", [G(0, 0.35, -0.08), G(0, 0.385, -0.02), G(0, 0.39, 0.04)], 0.007, preto, lados=4, raio_fim=0.002))
    corpo.append(P.linha("bico", [G(0, 0.318, -0.13), G(0, 0.315, -0.175)], 0.01, rosa, lados=5, raio_fim=0.003))
    corpo.append(P.elip("ponta_bico", G(0, 0.314, -0.178), (0.004,) * 3, preto, detalhe=1))
    for sx in (-1, 1):
        corpo.append(P.elip("olho", G(sx * 0.035, 0.33, -0.11), (0.009,) * 3, vermelho))


def a_asa():
    asa.append(P.elip("asa", G(0.225, 0.25, 0.03), GR(0.18, 0.014, 0.075), pardo_claro))
    asa.append(P.elip("faixa", G(0.195, 0.255, 0.07), GR(0.12, 0.012, 0.03), branco))
    asa.append(P.elip("ponta", G(0.375, 0.25, 0.04), GR(0.06, 0.016, 0.06), preto))
    asa.append(F.cilindro("esporao", G(0.11, 0.25, -0.04), 0.008, 0.03, vermelho, lados=5, raio_topo=0.001, giro=(90, 0, 0)))


PASSOS = [
    ("procurando um desenho do quero-quero", lambda: P.desenho(DESENHOS, "quero_quero", 0.5)),
    ("pernas rosadas", pernas),
    ("costas pardas, peito preto, barriga branca", o_corpo),
    ("cabeça cinza, topete e olho vermelho", cabeca),
    ("juntando o corpo", lambda: F.juntar("corpo", corpo)),
    ("a asa com o esporão vermelho", a_asa),
    ("juntando a asa", lambda: F.juntar("asa", asa)),
]
