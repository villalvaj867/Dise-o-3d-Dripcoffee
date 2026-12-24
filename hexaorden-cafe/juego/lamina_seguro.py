"""Cómo funciona el seguro integrado: tres cortes horizontales reales (y = −19) de J1 y el panel, vistos desde arriba."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seguro as s
F, TINTA, PIEDRA, LATON = "#F2F2F0", "#111111", "#5C5C58", "#B39256"
b, l, _ = s.construye("J1_jota_seguro"); pan = s.j.panel_de((0,))
fig, axs = plt.subplots(3, 1, figsize=(11, 11.5), dpi=120, facecolor=F)
P = [("1 · Cuelga la pieza y empuja contra el panel", "La lengüeta cede sola: el diente todavía no encuentra su celda.", 5.0, s.DIENTE),
     ("2 · Baja 5 mm: clic", "El diente entra 1,6 mm en la celda, bajo su borde. La pieza ya no puede subir.", 0.0, 0.0),
     ("3 · Para soltarla", "Tira de la pestaña con la uña y, sin soltarla, sube la pieza 5 mm y sácala.", 0.0, s.DIENTE + .1)]
for a, (t, d, dy, ced) in zip(axs, P):
    a.set_facecolor(F)
    y = -14.0 if dy else -19.0                                      # altura del corte en el panel; en la pieza, siempre −19
    for m, c, yy in ((pan, "#BDBDB8", y), (b, TINTA, -19.0), (s.cede(l, s.COL, ced) if ced else l, LATON, -19.0)):
        for q in m.rotate([90, 0, 0]).slice(yy).decompose():
            for k, w in enumerate(q.to_polygons()): a.fill(w[:, 0], w[:, 1], fc=c, ec="none")
    a.set_xlim(-40, 40); a.set_ylim(12.5, -12.5) ; a.invert_yaxis(); a.set_ylim(9, -13); a.set_aspect("equal"); a.axis("off")
    a.set_title(t, loc="left", fontsize=15, color=TINTA, weight="bold", pad=22); a.text(0, 1.03, d, transform=a.transAxes, fontsize=11.5, color=PIEDRA)
    if ced > s.DIENTE: a.annotate("", (28, -13), (28, -10.8), arrowprops=dict(arrowstyle="-|>", color="#B5654A", lw=2.2))
axs[2].text(0, -.1, "Corte visto desde arriba: gris, panel; negro, pieza; dorado, lengüeta (es parte de la misma pieza).", transform=axs[2].transAxes, fontsize=11, color=PIEDRA)
fig.tight_layout(h_pad=1.5); fig.savefig(s.D / "lamina_seguro.png", facecolor=F)
