# Receita: lampião de querosene (art/modelos/objetos/lampiao.glb). ~0,5 m com a alça.
# O vidro aceso é um objeto à parte chamado "Luz" (o jogo pode pôr a luz nele).
import math
import pecas as P

metal = F.material("lata", (0.20, 0.17, 0.14), rugosidade=0.5, metal=0.6)
latao = F.material("latao", (0.62, 0.48, 0.22), rugosidade=0.35, metal=0.9)
vidro = F.material("vidro_aceso", (1.0, 0.78, 0.45), rugosidade=0.2, brilho=3.0)
partes = []


def armacao():
    partes.append(F.cilindro("tanque", (0, 0, 0), 0.1, 0.07, metal, lados=12, raio_topo=0.09))
    partes.append(F.cilindro("tampa", (0, 0, 0.32), 0.1, 0.03, metal, lados=12))
    partes.append(F.cilindro("chapeu", (0, 0, 0.35), 0.1, 0.07, metal, lados=12, raio_topo=0.03))
    partes.append(F.cilindro("chamine", (0, 0, 0.42), 0.03, 0.03, latao, lados=8))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        partes.append(F.cilindro("haste%d" % k, (math.cos(a) * 0.09, math.sin(a) * 0.09, 0.07), 0.008, 0.25, metal, lados=5))
    partes.append(F.cilindro("botao", (0.1, 0, 0.035), 0.012, 0.02, latao, lados=6, giro=(0, 90, 0)))


def alca():
    partes.append(P.anel("alca", (0, 0, 0.44), 0.07, 0.008, metal, eixo="y", de=0, ate=math.pi))


def luz():
    v = P.elip("Luz", (0, 0, 0.19), (0.065, 0.065, 0.12), vidro)
    return v


PASSOS = [
    ("procurando um desenho do lampião", lambda: P.desenho(DESENHOS, "lampiao", 0.6)),
    ("tanque, hastes e chapéu de lata", armacao),
    ("alça de arame", alca),
    ("juntando a armação", lambda: F.juntar("lampiao", partes)),
    ("vidro aceso (peça à parte: Luz)", luz),
]
