# Receita: lambari prateado (art/modelos/objetos/peixe.glb). ~0,5 m (o jogo o mostra grande, pulando no rio).
# O jogo anima o peixe pela peça; quando for ligar, ela se chama "peixe" e olha para a frente (-Y).
import pecas as P

prata = F.material("peixe_prata", (0.75, 0.60, 0.35), rugosidade=0.3, metal=0.4)
costas = F.material("peixe_costas", (0.35, 0.32, 0.22), rugosidade=0.4)
vermelho = F.material("peixe_nadadeira", (0.80, 0.30, 0.15), rugosidade=0.6)
preto = F.material("peixe_olho", (0.05, 0.05, 0.05), rugosidade=0.2)
partes = []
E = 1.5


def corpo():
    partes.append(P.elip("corpo", (0, 0, 0), (0.05 * E, 0.2 * E, 0.08 * E), prata, detalhe=3))
    partes.append(P.elip("costas", (0, 0, 0.05 * E), (0.03 * E, 0.12 * E, 0.04 * E), costas))
    partes.append(P.elip("mancha", (0, 0.1 * E, 0.0), (0.052 * E, 0.03 * E, 0.02 * E), costas))
    for sx in (-1, 1):
        partes.append(P.elip("olho", (sx * 0.035 * E, -0.13 * E, 0.02 * E), (0.014 * E,) * 3, preto))


def nadadeiras():
    partes.append(P.elip("rabo", (0, 0.25 * E, 0), (0.01 * E, 0.06 * E, 0.09 * E), vermelho))
    partes.append(P.elip("dorsal", (0, 0.02 * E, 0.09 * E), (0.006 * E, 0.05 * E, 0.03 * E), vermelho, giro=(-20, 0, 0)))
    for sx in (-1, 1):
        partes.append(P.elip("peitoral", (sx * 0.05 * E, -0.07 * E, -0.03 * E), (0.03 * E, 0.02 * E, 0.006 * E), vermelho, giro=(0, sx * 30, 0)))


PASSOS = [
    ("procurando um desenho do peixe", lambda: P.desenho(DESENHOS, "peixe", 0.5)),
    ("corpo prateado", corpo),
    ("nadadeiras vermelhas", nadadeiras),
    ("juntando", lambda: F.juntar("peixe", partes)),
]
