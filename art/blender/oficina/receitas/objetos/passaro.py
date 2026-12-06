# Receita: gralha-azul pousada num moirão (art/modelos/objetos/passaro.glb). Moirão de 1,25 m.
# A gralha-azul: cabeça, pescoço e peito pretos, o resto azul forte; planta as araucárias.
import pecas as P

madeira = F.material("moirao", (0.40, 0.30, 0.20))
madeira_clara = F.material("moirao_topo", (0.62, 0.48, 0.30))
azul = F.material("gralha_azul", (0.10, 0.30, 0.80), rugosidade=0.5)
azul_esc = F.material("gralha_azul_escuro", (0.07, 0.20, 0.58), rugosidade=0.5)
preto = F.material("gralha_preto", (0.04, 0.04, 0.06), rugosidade=0.5)
celeste = F.material("gralha_celeste", (0.55, 0.75, 0.95), rugosidade=0.4)
bico = F.material("bico", (0.08, 0.08, 0.08), rugosidade=0.3)
pe = F.material("pe_ave", (0.15, 0.13, 0.12))
pinhao = F.material("pinhao", (0.50, 0.22, 0.10), rugosidade=0.5)
partes = []


def moirao():
    m = F.tora("moirao", (0, 0, -0.1), (0, 0, 1.25), 0.065, madeira, madeira_clara, lados=7)
    F.bagunca(m, 0.008, semente=1)
    partes.append(m)


def gralha():
    partes.append(P.elip("corpo", (0, 0.0, 1.38), (0.08, 0.13, 0.09), azul, giro=(-23, 0, 0)))
    partes.append(P.elip("peito", (0, -0.07, 1.4), (0.07, 0.06, 0.08), preto))
    partes.append(P.elip("cabeca", (0, -0.1, 1.47), (0.06, 0.065, 0.06), preto))
    partes.append(F.cilindro("bico", (0, -0.155, 1.465), 0.016, 0.06, bico, lados=5, raio_topo=0.002, giro=(90, 0, 0)))
    partes.append(P.elip("cauda", (0, 0.27, 1.31), (0.045, 0.2, 0.015), azul_esc, giro=(-12, 0, 0)))
    for k, (dy, dz) in enumerate(((0.0, 0.0), (0.03, -0.01), (0.06, -0.025))):   # topete arrepiado
        partes.append(P.elip("topete%d" % k, (0, -0.08 + dy, 1.53 + dz), (0.012, 0.05, 0.012), preto, giro=(-40 - k * 10, 0, 0)))
    for sx in (-1, 1):
        partes.append(P.elip("asa%d" % (sx + 1), (sx * 0.072, 0.03, 1.39), (0.02, 0.11, 0.06), azul_esc, giro=(-20, 0, 0)))
        partes.append(P.elip("sobrancelha%d" % (sx + 1), (sx * 0.035, -0.13, 1.5), (0.012, 0.016, 0.008), celeste))
        partes.append(P.elip("olho%d" % (sx + 1), (sx * 0.045, -0.135, 1.48), (0.008,) * 3, preto))
        partes.append(P.linha("perna%d" % (sx + 1), [(sx * 0.03, -0.01, 1.32), (sx * 0.03, -0.02, 1.26)], 0.006, pe))


def pinhao_no_bico():
    partes.append(P.elip("pinhao", (0, -0.19, 1.46), (0.012, 0.03, 0.012), pinhao, giro=(0, 0, 70)))


PASSOS = [
    ("procurando um desenho da gralha", lambda: P.desenho(DESENHOS, "passaro", 1.6)),
    ("moirão de cerca", moirao),
    ("gralha-azul: corpo azul, cabeça e peito pretos", gralha),
    ("um pinhão no bico", pinhao_no_bico),
    ("juntando", lambda: F.juntar("passaro", partes)),
]
