"""
04 · Proteínas críticas — "Qué sostiene la red."       (responsable: Eduardo)
"""
from __future__ import annotations

from src.gui.widgets import VistaBase


class VistaCriticas(VistaBase):
    TITULO = [("Qué sostiene ", False), ("la red.", True)]
    SUBTITULO = "Puntos de articulación y puentes · Hopcroft-Tarjan · O(V + E)"
    RESPONSABLE = "Eduardo"

    def construir(self) -> None:
        # TODO (Eduardo): LIENZO (self.lienzo) — vecindario (p. ej. a 2 saltos)
        #   de la proteína crítica seleccionada: articulaciones en violeta
        #   (resaltar_nodos) y puentes en violeta (resaltar_aristas); el resto
        #   en taupe. Usar dibujar_grafo(ax, estado.grafo.subgrafo(nodos), ...).
        self.rotulo_zona(self.lienzo, "Vecindario de la proteína crítica · lienzo")

        # TODO (Eduardo): PANEL DERECHO (self.panel) — cifras: articulaciones
        #   (460, cifra principal en violeta), puentes (1098), componentes
        #   biconexas y cuántas articulaciones caen en la componente mayor.
        #   Opcional: simular "retirar proteína X" y mostrar en cuántas piezas
        #   se divide su componente.
        self.rotulo_zona(self.panel, "Cifras de criticidad · panel")

        # TODO (Eduardo): TABLA INFERIOR (self.inferior) — Tabla
        #   PROTEÍNA · GRADO · COMPONENTE · PUENTES INCIDENTES con las
        #   articulaciones ordenadas por grado (mayor primero).
        self.rotulo_zona(self.inferior, "Ranking de articulaciones · tabla")

    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        # estado.criticas = (articulaciones, puentes, bloques), calculado una
        # sola vez al cargar el dataset; es None mientras no esté implementado.
        if estado.criticas is None:
            self.mostrar_aviso(self.lienzo, self.RESPONSABLE,
                               "articulaciones_puentes() en src/algoritmos.py "
                               "(Hopcroft-Tarjan iterativo).")
            return
        # TODO (Eduardo): rellenar lienzo, panel y tabla con estado.criticas.
