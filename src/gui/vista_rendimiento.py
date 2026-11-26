"""
05 · Rendimiento — "Tiempo lineal."                    (responsable: Eduardo)
"""
from __future__ import annotations

from src import experimentos
from src.gui.widgets import VistaBase, boton_principal, responsable_de


class VistaRendimiento(VistaBase):
    TITULO = [("Tiempo ", False), ("lineal.", True)]
    SUBTITULO = "Mediana de 30 repeticiones · subgrafos inducidos · semilla 42"
    RESPONSABLE = "Eduardo"

    def construir(self) -> None:
        # TODO (Eduardo): LIENZO (self.lienzo) — gráfico de líneas con
        #   matplotlib: eje X = V + E del subgrafo, eje Y = tiempo (ms),
        #   una serie por algoritmo (DFS, BFS, Hopcroft-Tarjan, UFDS).
        #   Series en taupe y la serie destacada en violeta; sin rejilla pesada.
        #   Guardar la figura en resultados/ (fig.savefig).
        self.rotulo_zona(self.lienzo, "Tiempo vs. tamaño · lienzo")

        # TODO (Eduardo): PANEL DERECHO (self.panel) — parámetros
        #   (repeticiones, semilla, tamaños) y el botón para ejecutar.
        #   Ejecutar en un hilo (threading) o con self.after para no congelar
        #   la ventana; mostrar el progreso.
        self.rotulo_zona(self.panel, "Parámetros del experimento · panel")
        boton_principal(self.panel, "Ejecutar experimento", self.ejecutar).pack(
            fill="x", padx=20, pady=(12, 0))

        # TODO (Eduardo): TABLA INFERIOR (self.inferior) — Tabla
        #   N · M · DFS (MS) · BFS (MS) · TARJAN (MS) · UFDS (MS), números a la
        #   derecha, y botón "Exportar tiempos (.csv)" -> resultados/tiempos.csv
        #   con experimentos.exportar_csv().
        self.rotulo_zona(self.inferior, "Tiempos medidos · tabla")

    def ejecutar(self) -> None:
        if self.estado is None:
            return
        try:
            filas = experimentos.correr_experimento(self.estado.grafo)
        except NotImplementedError as error:
            self.mostrar_aviso(self.lienzo, responsable_de(error),
                               "correr_experimento() en src/experimentos.py.")
            return
        # TODO (Eduardo): dibujar `filas` en el lienzo y llenar la tabla.
        _ = filas
