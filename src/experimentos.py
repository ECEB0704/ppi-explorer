"""
Experimentos de rendimiento: tiempo de los algoritmos vs. tamaño del grafo.
Responsable: Eduardo.

Idea: tomar subgrafos inducidos de tamaño creciente (muestreo reproducible
con semilla), medir cada algoritmo varias veces con time.perf_counter y
quedarse con la mediana en ms. Se espera crecimiento lineal en V + E.
"""
from __future__ import annotations

from typing import Callable

from src.grafo import Grafo

TAMANOS_POR_DEFECTO = [250, 500, 750, 1000, 1250, 1500, 1870]


def medir(funcion: Callable, *args, repeticiones: int = 30) -> float:
    """
    Ejecuta `funcion(*args)` `repeticiones` veces y devuelve la MEDIANA del
    tiempo en milisegundos (time.perf_counter).
    """
    raise NotImplementedError("TODO: Eduardo")


def subgrafo_inducido(grafo: Grafo, n: int, semilla: int) -> Grafo:
    """
    Subgrafo inducido por n nodos elegidos al azar con random.Random(semilla).
    Sugerencia: usar grafo.subgrafo(nodos_elegidos).
    """
    raise NotImplementedError("TODO: Eduardo")


def correr_experimento(grafo: Grafo, tamaños: list[int] | None = None,
                       semilla: int = 42) -> list[dict]:
    """
    Para cada tamaño n: construye el subgrafo inducido y mide dfs_componentes,
    bfs_camino (entre dos nodos de la componente mayor), articulaciones_puentes
    y ufds_componentes.

    Devuelve una fila por tamaño, por ejemplo:
        {"n": 500, "m": 312, "dfs_ms": 0.41, "bfs_ms": 0.12,
         "tarjan_ms": 0.90, "ufds_ms": 0.55}
    """
    tamaños = tamaños or TAMANOS_POR_DEFECTO
    raise NotImplementedError("TODO: Eduardo")


def exportar_csv(filas: list[dict], ruta: str) -> None:
    """Guarda las filas en CSV (cabecera = claves del primer dict). Usar el módulo csv."""
    raise NotImplementedError("TODO: Eduardo")
