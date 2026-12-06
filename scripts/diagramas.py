"""Dibuja los diagramas del paper: arquitecturas A1–A4 y pipeline de evaluación.

Uso: python scripts/diagramas.py → results/figures/fig_arquitecturas.png, fig_pipeline.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results" / "figures"
COL = {"impl": "#cfe2f3", "rev": "#fce5cd", "corr": "#d9ead3", "io": "#eeeeee", "eval": "#e6e0f3"}


def box(ax, x, y, text, kind, w=1.5, h=0.62, fs=8.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                                fc=COL[kind], ec="#444", lw=1))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs)


def arrow(ax, x1, y1, x2, y2, label="", rad=0.0, dy=0.13):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=10, lw=1,
                                 color="#333", connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", va="center", fontsize=7, style="italic")


def arquitecturas():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    rows = [3.3, 2.2, 1.1, 0.0]
    xs = [0.8, 2.75, 4.7, 6.65]
    names = ["A1", "A2", "A3", "A4"]
    for y, n in zip(rows, names):
        ax.text(-0.25, y, n, fontsize=11, weight="bold", va="center")
        box(ax, xs[0], y, "Tarea +\nrepositorio", "io", w=1.25)
    # A1
    box(ax, xs[1], rows[0], "Implementador", "impl"); arrow(ax, 1.43, rows[0], 2.0, rows[0])
    box(ax, xs[3], rows[0], "Parche", "io", w=1.1); arrow(ax, 3.5, rows[0], 6.1, rows[0], "finish")
    # A2
    box(ax, xs[1], rows[1], "Implementador", "impl"); arrow(ax, 1.43, rows[1], 2.0, rows[1])
    box(ax, xs[2], rows[1], "Autorrevisión\n(misma conversación)", "rev", w=1.75)
    arrow(ax, 3.5, rows[1], 3.83, rows[1])
    box(ax, xs[3], rows[1], "Parche", "io", w=1.1); arrow(ax, 5.58, rows[1], 6.1, rows[1])
    # A3
    box(ax, xs[1], rows[2], "Implementador", "impl"); arrow(ax, 1.43, rows[2], 2.0, rows[2])
    box(ax, xs[2], rows[2], "Revisor\n(contexto nuevo,\nsolo lectura)", "rev", w=1.6, h=0.75)
    arrow(ax, 3.5, rows[2] + 0.1, 3.9, rows[2] + 0.1, "diff", dy=0.12)
    arrow(ax, 3.9, rows[2] - 0.2, 3.5, rows[2] - 0.2, "rechazo", dy=-0.13)
    box(ax, xs[3], rows[2], "Parche", "io", w=1.1); arrow(ax, 5.5, rows[2], 6.1, rows[2], "aprueba")
    # A4
    box(ax, xs[1], rows[3], "Implementador", "impl"); arrow(ax, 1.43, rows[3], 2.0, rows[3])
    box(ax, xs[2], rows[3], "Revisor\n(contexto nuevo)", "rev", w=1.6)
    arrow(ax, 3.5, rows[3], 3.9, rows[3], "diff")
    box(ax, xs[2], rows[3] - 0.95, "Corrector\n(contexto nuevo)", "corr", w=1.6)
    arrow(ax, xs[2], rows[3] - 0.31, xs[2], rows[3] - 0.64)
    ax.text(xs[2] - 0.1, rows[3] - 0.47, "rechazo +\nobservaciones", ha="right", va="center", fontsize=7, style="italic")
    box(ax, xs[3], rows[3], "Parche", "io", w=1.1); arrow(ax, 5.5, rows[3], 6.1, rows[3], "aprueba")
    arrow(ax, 5.5, rows[3] - 0.95, 6.3, rows[3] - 0.31)
    ax.text(3.6, -1.6, "Presupuesto común: 30 llamadas al modelo por trayectoria, compartido entre roles",
            ha="center", fontsize=8)
    ax.set_xlim(-0.4, 7.4); ax.set_ylim(-1.8, 3.75); ax.axis("off")
    fig.tight_layout(); fig.savefig(OUT / "fig_arquitecturas.png", dpi=300); plt.close(fig)


def pipeline():
    fig, ax = plt.subplots(figsize=(7.2, 1.7))
    steps = [("Proyecto\nbase (git)", "io"), ("Trayectoria\nA1–A4", "impl"),
             ("patch.diff +\ncódigo final", "io"), ("M1: pytest\n(pruebas\nocultas)", "eval"),
             ("M2: Radon\n(CC)", "eval"), ("M3/M4:\nSonarQube\n(Δ vs. base)", "eval"),
             ("results.csv →\nFriedman, W", "io")]
    for i, (t, k) in enumerate(steps):
        x = 0.6 + i * 1.05
        box(ax, x, 0.5, t, k, w=0.82, h=0.62, fs=7)
        if i:
            arrow(ax, x - 0.64, 0.5, x - 0.41, 0.5)
    ax.text(3.75, -0.12, "Las pruebas ocultas y la solución de referencia nunca se copian al entorno del agente",
            ha="center", fontsize=7.5, style="italic")
    ax.set_xlim(0, 7.5); ax.set_ylim(-0.3, 1.0); ax.axis("off")
    fig.tight_layout(); fig.savefig(OUT / "fig_pipeline.png", dpi=300); plt.close(fig)


if __name__ == "__main__":
    arquitecturas()
    pipeline()
    print("ok")
