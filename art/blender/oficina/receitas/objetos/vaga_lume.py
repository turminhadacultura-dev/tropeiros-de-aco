# Receita: vaga-lume (art/modelos/objetos/vaga_lume.glb). Pequeno (~4 cm); a barriga acende ("Luz", peça à parte).
import pecas as P

preto = F.material("vagalume_corpo", (0.12, 0.10, 0.08), rugosidade=0.5)
laranja = F.material("vagalume_cabeca", (0.85, 0.45, 0.15), rugosidade=0.5)
asa = F.material("vagalume_asa", (0.30, 0.26, 0.18), rugosidade=0.4)
luz = F.material("vagalume_luz", (0.85, 1.0, 0.40), brilho=6.0)
partes = []


def corpo():
    partes.append(P.elip("corpo", (0, 0, 0.004), (0.008, 0.018, 0.007), preto))
    partes.append(P.elip("cabeca", (0, -0.02, 0.006), (0.007, 0.006, 0.006), laranja))
    for sx in (-1, 1):
        partes.append(P.elip("asa", (sx * 0.006, 0.002, 0.011), (0.006, 0.016, 0.002), asa, giro=(0, sx * 10, sx * 8)))
        partes.append(P.linha("antena", [(sx * 0.003, -0.024, 0.008), (sx * 0.008, -0.034, 0.014)], 0.0008, preto, lados=3))


def a_luz():
    return P.elip("Luz", (0, 0.016, 0.0), (0.008, 0.01, 0.006), luz)


PASSOS = [
    ("corpo, cabeça e asinhas", corpo),
    ("juntando", lambda: F.juntar("vaga_lume", partes)),
    ("a barriga que acende (peça à parte: Luz)", a_luz),
]
