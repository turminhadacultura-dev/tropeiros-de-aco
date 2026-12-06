# Receita: pinhões caídos e um pedaço de pinha (art/modelos/objetos/pinhao.glb). Grandes, para achar (~0,45 m).
import math
import pecas as P

casca = F.material("pinhao", (0.50, 0.22, 0.10), rugosidade=0.5)
casca2 = F.material("pinhao_escuro", (0.40, 0.17, 0.08), rugosidade=0.5)
ponta = F.material("pinhao_ponta", (0.85, 0.75, 0.55))
pinha = F.material("pinha", (0.42, 0.26, 0.13), rugosidade=1.0)
escama = F.material("pinha_escama", (0.58, 0.38, 0.20), rugosidade=1.0)
partes = []


def pinhoes():
    for k, (x, y, giro, m) in enumerate(((0, 0, 20, casca), (0.17, 0.08, 70, casca2), (-0.12, 0.11, -40, casca), (-0.02, -0.16, 120, casca2))):
        partes.append(P.elip("pinhao%d" % k, (x, y, 0.07), (0.075, 0.2, 0.075), m, giro=(4, 0, giro)))
        a = math.radians(giro)
        partes.append(P.elip("ponta%d" % k, (x + math.sin(a) * 0.19, y - math.cos(a) * 0.19, 0.09), (0.03, 0.03, 0.03), ponta, detalhe=1))


def pinhas():
    # Pinhas inteiras: bola coberta de escamas pontudas (como no desenho), uma grande e uma menor.
    for n, (cx, cy, r) in enumerate(((0.3, -0.12, 0.17), (-0.32, 0.12, 0.12))):
        partes.append(P.elip("pinha%d" % n, (cx, cy, r * 0.95), (r * 0.9, r * 0.9, r), pinha, detalhe=2))
        for k in range(40):
            z = -0.8 + 1.6 * (k + 0.5) / 40
            a = k * 2.39996
            rr = math.sqrt(1 - z * z)
            px, py, pz = cx + math.cos(a) * rr * r * 0.92, cy + math.sin(a) * rr * r * 0.92, r * 0.95 + z * r
            e = P.elip("escama%d_%d" % (n, k), (px, py, pz), (r * 0.2, r * 0.2, r * 0.09), escama if k % 3 else pinha, detalhe=1, suave=False)
            from mathutils import Vector
            e.rotation_euler = Vector((math.cos(a) * rr, math.sin(a) * rr, z)).to_track_quat("Z", "Y").to_euler()
            partes.append(e)


PASSOS = [
    ("procurando um desenho do pinhão", lambda: P.desenho(DESENHOS, "pinhao", 0.6)),
    ("pinhões caídos", pinhoes),
    ("duas pinhas inteiras", pinhas),
    ("juntando", lambda: F.juntar("pinhao", partes)),
]
