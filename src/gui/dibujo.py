"""
Dibujo del grafo con matplotlib embebido en Tk (FigureCanvasTkAgg).

Se usan las coordenadas _pos del dataset (no se calcula ningún layout).
"""
from __future__ import annotations

from typing import Iterable

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from src.gui import tema  # noqa: E402
from src.grafo import Grafo  # noqa: E402


def crear_lienzo(master) -> tuple[Figure, object, FigureCanvasTkAgg]:
    """Crea figura + ejes sin marco y los embebe en `master`. Devuelve (fig, ax, canvas)."""
    fig = Figure(figsize=(6, 4), dpi=100, facecolor=tema.TARJETA)
    ax = fig.add_axes((0.02, 0.02, 0.96, 0.96))
    _limpiar_ejes(ax)
    canvas = FigureCanvasTkAgg(fig, master=master)
    widget = canvas.get_tk_widget()
    widget.configure(bg=tema.TARJETA, highlightthickness=0, bd=0)
    return fig, ax, canvas


def _limpiar_ejes(ax) -> None:
    ax.clear()
    ax.set_facecolor(tema.TARJETA)
    ax.set_xticks([])
    ax.set_yticks([])
    for borde in ax.spines.values():
        borde.set_visible(False)


def mensaje_en_lienzo(ax, texto: str, color: str = tema.TAUPE) -> None:
    """Limpia los ejes y escribe un mensaje centrado."""
    _limpiar_ejes(ax)
    ax.text(0.5, 0.5, texto.upper(), ha="center", va="center", color=color,
            fontsize=10, family=tema.familia_mono_matplotlib(),
            transform=ax.transAxes)


def dibujar_grafo(ax, grafo: Grafo, resaltar_nodos: Iterable[int] = (),
                  resaltar_aristas: Iterable[tuple[int, int]] = (),
                  etiquetas: bool | Iterable[int] = False) -> None:
    """
    Dibuja `grafo` en `ax` usando grafo.pos.

    - Nodos normales en taupe, aristas en taupe claro.
    - `resaltar_nodos` y `resaltar_aristas` en violeta (foco).
    - `etiquetas`: True para mostrar el ID de todos los nodos, o un iterable
      con los IDs a etiquetar.
    """
    _limpiar_ejes(ax)
    nodos_foco = set(resaltar_nodos)
    aristas_foco = {frozenset(a) for a in resaltar_aristas}
    pos = grafo.pos

    normales, foco = [], []
    for u, v in grafo.aristas():
        if u not in pos or v not in pos:
            continue
        segmento = (pos[u], pos[v])
        (foco if frozenset((u, v)) in aristas_foco else normales).append(segmento)
    if normales:
        ax.add_collection(LineCollection(normales, colors=tema.TAUPE_CLARO,
                                         linewidths=0.8, zorder=1))
    if foco:
        ax.add_collection(LineCollection(foco, colors=tema.VIOLETA,
                                         linewidths=2.4, zorder=2))

    n = grafo.num_nodos()
    tam_normal = 40 if n <= 60 else (22 if n <= 300 else 8)
    comunes = [u for u in grafo.nodos if u in pos and u not in nodos_foco]
    destacados = [u for u in grafo.nodos if u in pos and u in nodos_foco]
    if comunes:
        ax.scatter([pos[u][0] for u in comunes], [pos[u][1] for u in comunes],
                   s=tam_normal, c=tema.TAUPE, linewidths=0, zorder=3)
    if destacados:
        ax.scatter([pos[u][0] for u in destacados], [pos[u][1] for u in destacados],
                   s=max(tam_normal * 2.5, 70), c=tema.VIOLETA,
                   edgecolors=tema.BLANCO, linewidths=1.2, zorder=4)

    if etiquetas is True:
        a_etiquetar = [u for u in grafo.nodos if u in pos]
    elif etiquetas:
        a_etiquetar = [u for u in etiquetas if u in pos]
    else:
        a_etiquetar = []
    familia = tema.familia_mono_matplotlib()
    for u in a_etiquetar:
        es_foco = u in nodos_foco
        ax.annotate(str(u), pos[u], xytext=(6, 6), textcoords="offset points",
                    ha="left", va="bottom", fontsize=8 if es_foco else 6.5,
                    family=familia, zorder=5,
                    color=tema.VIOLETA if es_foco else tema.TEXTO,
                    fontweight="bold" if es_foco else "normal")

    # Proporción 1:1 y un margen para que las etiquetas no se corten.
    ax.margins(0.15)
    ax.set_aspect("equal", adjustable="datalim")
    ax.autoscale_view()
