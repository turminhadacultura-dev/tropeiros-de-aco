# Receita: estaca com fita vermelha, a entrada da picada (art/modelos/cenario/fita.glb). ~1,9 m.
# As pontas da fita são um objeto à parte chamado "Fita", com a origem no nó: o jogo as faz balançar.
import pecas as P

madeira = F.material("estaca", (0.38, 0.27, 0.16))
lasca = F.material("estaca_lasca", (0.70, 0.56, 0.36))
vermelho = F.material("fita_vermelha", (0.80, 0.07, 0.05), rugosidade=0.6)
vermelho_esc = F.material("fita_vermelha_escura", (0.62, 0.05, 0.04), rugosidade=0.6)
NO = (0, 0.06, 1.77)
partes = []


def estaca():
    partes.append(P.linha("estaca", [(0, 0, -0.2), (0.02, 0, 1.0), (0, 0.02, 1.86)], 0.055, madeira, lados=7, raio_fim=0.045))
    partes.append(F.cilindro("ponta", (0, 0.02, 1.86), 0.045, 0.06, lasca, lados=7, raio_topo=0.01))


def amarra():
    partes.append(P.anel("volta", (0, 0, 1.75), 0.058, 0.02, vermelho, lados=10))
    partes.append(P.anel("volta2", (0, 0, 1.71), 0.058, 0.015, vermelho_esc, lados=10))
    partes.append(P.elip("no", NO, (0.03, 0.025, 0.03), vermelho))


def pontas():
    a = P.linha("ponta1", [NO, (0.01, 0.2, 1.68), (0.0, 0.3, 1.5), (0.02, 0.36, 1.38)], 0.022, vermelho, lados=4, raio_fim=0.016)
    b = P.linha("ponta2", [NO, (-0.02, 0.14, 1.66), (-0.04, 0.2, 1.5), (-0.04, 0.22, 1.42)], 0.02, vermelho_esc, lados=4, raio_fim=0.014)
    f = F.juntar("Fita", [a, b])
    P.pivo(f, NO)


PASSOS = [
    ("procurando um desenho da fita", lambda: P.desenho(DESENHOS, "fita", 2.0)),
    ("estaca fincada", estaca),
    ("fita vermelha amarrada", amarra),
    ("juntando a estaca", lambda: F.juntar("fita", partes)),
    ("pontas soltas da fita (peça à parte: Fita)", pontas),
]
