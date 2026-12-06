# Receita: bilhete do Corvo pregado num mourão com uma faca (art/modelos/cenario/bilhete_faca.glb). ~1,6 m.
# O papel é um objeto à parte chamado "Papel": some quando o jogador arranca o bilhete.
import pecas as P

casca = F.material("casca_escura", (0.27, 0.19, 0.12))
corte = F.material("corte_claro", (0.70, 0.56, 0.36))
chifre = F.material("cabo_chifre", (0.12, 0.10, 0.08), rugosidade=0.4)
lamina = F.material("lamina", (0.62, 0.62, 0.65), rugosidade=0.25, metal=1.0)
papel = F.material("papel", (0.90, 0.86, 0.74), rugosidade=0.9)
tinta = F.material("tinta", (0.12, 0.08, 0.06))
pena = F.material("pena_corvo", (0.05, 0.05, 0.07), rugosidade=0.4)
partes = []


def mourao():
    m = F.tora("mourao", (0, 0, -0.05), (0, 0, 1.55), 0.09, casca, corte, lados=7)
    F.bagunca(m, 0.01, semente=8)
    partes.append(m)


def faca():
    partes.append(F.caixa("lamina", (0, -0.09, 1.32), (0.012, 0.06, 0.04), lamina))
    partes.append(F.caixa("guarda", (0, -0.125, 1.32), (0.02, 0.012, 0.07), lamina))
    partes.append(F.cilindro("cabo", (0, -0.13, 1.32), 0.017, 0.1, chifre, lados=6, giro=(90, 0, 0)))
    partes.append(P.elip("pena", (0.03, -0.1, 1.42), (0.012, 0.008, 0.08), pena, giro=(0, -25, 0)))


def o_papel():
    lista = [F.caixa("folha", (0, -0.095, 1.22), (0.22, 0.008, 0.3), papel, giro=(0, 2.3, 0))]
    for k in range(5):
        lista.append(F.caixa("letra%d" % k, (-0.015 + (k % 2) * 0.02, -0.1, 1.3 - k * 0.04), (0.14 - k * 0.012, 0.004, 0.008), tinta))
    lista.append(F.caixa("assinatura", (0.04, -0.1, 1.1), (0.06, 0.004, 0.025), tinta, giro=(0, 15, 0)))
    F.juntar("Papel", lista)


PASSOS = [
    ("procurando um desenho do bilhete", lambda: P.desenho(DESENHOS, "bilhete", 1.8)),
    ("mourão escuro", mourao),
    ("faca de cabo de chifre cravada, com uma pena de corvo", faca),
    ("juntando o mourão", lambda: F.juntar("bilhete_faca", partes)),
    ("o bilhete (peça à parte: Papel)", o_papel),
]
