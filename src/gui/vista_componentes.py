"""
02 · Componentes — "173 componentes."                  (responsable: Leonardo)
"""
from __future__ import annotations

from src.algoritmos import ufds_componentes
from src.gui.widgets import VistaBase


class VistaComponentes(VistaBase):
    TITULO = [("173", True), (" componentes.", False)]
    SUBTITULO = "Componentes conexas · DFS iterativo y Union-Find · O(V + E)"
    RESPONSABLE = "Leonardo"

    def construir(self) -> None:
        # TODO (Leonardo): LIENZO (self.lienzo) — dibujar la componente
        #   seleccionada (por defecto la mayor, C1 con 1458 nodos) con
        #   dibujar_grafo(ax, estado.grafo.subgrafo(componente)).
        self.rotulo_zona(self.lienzo, "Componente seleccionada · lienzo")

        # TODO (Leonardo): PANEL DERECHO (self.panel) — cifras: n.º de
        #   componentes, tamaño de la mayor (y % de la red), nodos aislados (24).
        #   Validación cruzada: comparar dfs_componentes con ufds_componentes
        #   (mismo número de conjuntos) y mostrar "COINCIDEN ✓".
        self.rotulo_zona(self.panel, "Cifras y validación UFDS · panel")

        # TODO (Leonardo): TABLA INFERIOR (self.inferior) — Tabla con
        #   ID · TAMAÑO · % DE LA RED · GRADO MÁXIMO para las 173 componentes
        #   (estado.componentes ya viene ordenado de mayor a menor). Al
        #   seleccionar una fila (evento <<TreeviewSelect>>), redibujar el lienzo.
        self.rotulo_zona(self.inferior, "Lista de componentes · tabla")

    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        # El título se calcula en vivo con el número real de componentes.
        self.poner_titulo([(str(len(estado.componentes)), True), (" componentes.", False)])
        # Si UFDS aún no está implementado, la app muestra el aviso en el lienzo.
        ufds_componentes(estado.grafo.nodos, estado.grafo.aristas())
        # TODO (Leonardo): rellenar lienzo, panel y tabla con `estado`.
