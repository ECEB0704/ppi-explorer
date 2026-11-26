"""
01 · Resumen de la red — "La red, completa."          (responsable: Leonardo)
"""
from __future__ import annotations

from src.gui.widgets import VistaBase


class VistaResumen(VistaBase):
    TITULO = [("La red, ", False), ("completa.", True)]
    SUBTITULO = "Visión global del interactoma · listas de adyacencia · O(V + E)"
    RESPONSABLE = "Leonardo"

    def construir(self) -> None:
        # TODO (Leonardo): LIENZO (self.lienzo) — dibujar la red completa con
        #   src.gui.dibujo.crear_lienzo() + dibujar_grafo(ax, estado.grafo).
        #   Opcional: resaltar en violeta los 5 nodos de mayor grado (hubs).
        #   Ver vista_conectividad.py como ejemplo de lienzo embebido.
        self.rotulo_zona(self.lienzo, "Red completa · lienzo")

        # TODO (Leonardo): PANEL DERECHO (self.panel) — tarjetas con
        #   estado.grafo.resumen(): nodos, aristas, grado medio, densidad y
        #   grado máximo. La cifra principal (p. ej. NODOS) en violeta y
        #   tema.fuente_titulo(); el resto en tema.TEXTO.
        #   Añadir datos de limpieza: estado.n_registros, estado.n_lazos,
        #   estado.n_duplicados y la suma de grados (= 2·E = 4406).
        self.rotulo_zona(self.panel, "Métricas · panel")

        # TODO (Leonardo): TABLA INFERIOR (self.inferior) — distribución de
        #   grados con src.gui.widgets.Tabla, columnas GRADO · N.º NODOS · %
        #   (números alineados a la derecha, "e"). O un histograma log-log
        #   de P(k) con matplotlib en taupe.
        self.rotulo_zona(self.inferior, "Distribución de grados · tabla")

    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        # TODO (Leonardo): rellenar lienzo, tarjetas y tabla con `estado`.
