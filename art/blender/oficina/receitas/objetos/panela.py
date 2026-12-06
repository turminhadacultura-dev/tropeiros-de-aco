# Receita: panela de ferro com feijão na trempe de pedras (art/modelos/objetos/panela.glb). ~0,5 m.
import math
import pecas as P

ferro = F.material("ferro_panela", (0.13, 0.12, 0.12), rugosidade=0.6, metal=0.5)
pedra = F.material("pedra", (0.45, 0.43, 0.40))
feijao = F.material("feijao_cozido", (0.32, 0.20, 0.10), rugosidade=0.4)
cinza = F.material("cinza", (0.35, 0.33, 0.31), rugosidade=1.0)
carvao = F.material("carvao", (0.08, 0.07, 0.06), rugosidade=1.0)
brasa = F.material("brasa", (0.95, 0.35, 0.08), brilho=2.0)
partes = []


def trempe():
    partes.append(F.cilindro("cinzas", (0, 0, 0), 0.3, 0.02, cinza, lados=10))
    for k in range(3):
        a = math.tau * k / 3
        p = P.elip("pedra%d" % k, (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.06), (0.1, 0.09, 0.08), pedra, detalhe=1, suave=False)
        F.bagunca(p, 0.01, semente=k)
        partes.append(p)
    for k in range(3):
        a = math.tau * k / 3 + 1.0
        partes.append(F.tora("tição%d" % k, (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.03), (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.05), 0.025, carvao, lados=5))
    partes.append(P.elip("brasa", (0, 0, 0.03), (0.08, 0.08, 0.025), brasa, detalhe=1))


def panela():
    partes.append(P.elip("panela", (0, 0, 0.25), (0.2, 0.2, 0.13), ferro, detalhe=3))
    partes.append(P.anel("borda", (0, 0, 0.34), 0.19, 0.018, ferro, lados=16))
    partes.append(F.cilindro("feijao", (0, 0, 0.33), 0.175, 0.012, feijao, lados=14))
    partes.append(P.anel("alca", (0, 0, 0.34), 0.19, 0.008, ferro, eixo="y", de=0, ate=math.pi, lados=10))
    partes.append(P.linha("colher", [(0.05, 0.05, 0.3), (0.1, 0.12, 0.45), (0.13, 0.17, 0.55)], 0.01, F.material("pau_colher", (0.55, 0.40, 0.25))))


PASSOS = [
    ("procurando um desenho da panela", lambda: P.desenho(DESENHOS, "panela", 0.7)),
    ("trempe de pedras com brasa", trempe),
    ("panela de ferro com feijão", panela),
    ("juntando", lambda: F.juntar("panela", partes)),
]
