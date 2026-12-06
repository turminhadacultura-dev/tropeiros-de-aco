# Receita: poste com duas tabuinhas em seta, com a seta pintada de vermelho (art/modelos/cenario/placa_seta.glb).
# Referência "Designer (1).png": marcam a trilha da margem. ~1,6 m; as setas apontam para +X e -X.
import pecas as P

madeira = F.material("madeira_poste", (0.42, 0.30, 0.19))
tabua = F.material("madeira_tabua", (0.82, 0.70, 0.52))
vermelho = F.material("seta_vermelha", (0.72, 0.18, 0.10))
partes = []


def poste():
    partes.append(F.tora("poste", (0, 0, -0.2), (0.02, 0, 1.55), 0.055, madeira, lados=6))


def setas():
    for k, (z, s, giro) in enumerate(((1.38, 1, 6), (1.1, -1, -8))):
        partes.append(F.caixa("tabua%d" % k, (s * 0.25, -0.06, z), (0.5, 0.04, 0.16), tabua, giro=(0, giro, 0), chanfro=0.006))
        partes.append(F.caixa("ponta%d" % k, (s * 0.52, -0.06, z), (0.12, 0.039, 0.12), tabua, giro=(0, 45 + giro, 0)))
        partes.append(F.caixa("risco%d" % k, (s * 0.22, -0.082, z), (0.3, 0.006, 0.035), vermelho, giro=(0, giro, 0)))
        for d in (-1, 1):
            partes.append(F.caixa("cabeca%d%d" % (k, d), (s * 0.4, -0.082, z + d * 0.025), (0.1, 0.006, 0.03), vermelho, giro=(0, giro - s * d * 40, 0)))


PASSOS = [
    ("poste fincado", poste),
    ("duas setas pintadas", setas),
    ("juntando", lambda: F.juntar("placa_seta", partes)),
]
