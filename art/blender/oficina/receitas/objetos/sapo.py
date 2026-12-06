# Receita: sapo verde num pedaço de barranco (art/modelos/objetos/sapo.glb). Grande (~0,6 m), para achar.
import pecas as P

verde = F.material("sapo_verde", (0.28, 0.55, 0.14), rugosidade=0.5)
verde_esc = F.material("sapo_verde_escuro", (0.18, 0.38, 0.09), rugosidade=0.5)
barriga = F.material("sapo_barriga", (0.85, 0.82, 0.50), rugosidade=0.6)
olho = F.material("sapo_olho", (0.85, 0.65, 0.15), rugosidade=0.2)
pupila = F.material("pupila", (0.04, 0.03, 0.02), rugosidade=0.2)
partes = []
E = 2.3


def corpo():
    partes.append(P.elip("corpo", (0, 0, 0.09 * E), (0.12 * E, 0.15 * E, 0.08 * E), verde, giro=(-17, 0, 0), detalhe=3))
    partes.append(P.elip("barriga", (0, -0.02 * E, 0.065 * E), (0.1 * E, 0.12 * E, 0.05 * E), barriga))
    partes.append(P.elip("boca", (0, -0.135 * E, 0.1 * E), (0.09 * E, 0.03 * E, 0.006 * E), verde_esc))
    for k, (x, y, z) in enumerate(((0.05, 0.03, 0.145), (-0.045, -0.01, 0.15), (0.0, 0.08, 0.13), (-0.06, 0.08, 0.12))):
        partes.append(P.elip("pinta%d" % k, (x * E, y * E, z * E), (0.022 * E, 0.026 * E, 0.016 * E), verde_esc, giro=(-17, 0, 0)))


def olhos():
    for sx in (-1, 1):
        partes.append(P.elip("olho%d" % (sx + 1), (sx * 0.055 * E, -0.08 * E, 0.17 * E), (0.037 * E,) * 3, verde))
        partes.append(P.elip("iris%d" % (sx + 1), (sx * 0.063 * E, -0.095 * E, 0.182 * E), (0.022 * E,) * 3, olho))
        partes.append(P.elip("pupila%d" % (sx + 1), (sx * 0.066 * E, -0.11 * E, 0.186 * E), (0.012 * E, 0.006 * E, 0.007 * E), pupila))


def pernas():
    for sx in (-1, 1):
        partes.append(P.elip("coxa%d" % (sx + 1), (sx * 0.105 * E, 0.07 * E, 0.05 * E), (0.055 * E, 0.11 * E, 0.045 * E), verde, giro=(0, 0, -sx * 25)))
        partes.append(P.elip("pe_tras%d" % (sx + 1), (sx * 0.15 * E, 0.0, 0.008 * E), (0.04 * E, 0.07 * E, 0.01 * E), verde_esc, giro=(0, 0, sx * 20)))
        partes.append(P.elip("braco%d" % (sx + 1), (sx * 0.085 * E, -0.1 * E, 0.035 * E), (0.025 * E, 0.025 * E, 0.045 * E), verde))
        partes.append(P.elip("mao%d" % (sx + 1), (sx * 0.11 * E, -0.13 * E, 0.006 * E), (0.035 * E, 0.03 * E, 0.006 * E), verde_esc))


PASSOS = [
    ("procurando um desenho do sapo", lambda: P.desenho(DESENHOS, "sapo", 0.8)),
    ("corpo, barriga e pintas", corpo),
    ("olhos dourados", olhos),
    ("pernas dobradas, pronto para pular", pernas),
    ("juntando", lambda: F.juntar("sapo", partes)),
]
