"""
Experimentos de rendimiento: tiempo de los algoritmos vs. tamaño del grafo.
Responsable: Eduardo.

Idea: tomar subgrafos inducidos de tamaño creciente (muestreo reproducible
con semilla), medir cada algoritmo varias veces con time.perf_counter y
quedarse con la mediana en ms. Se espera crecimiento lineal en V + E.
"""
from __future__ import annotations

import csv
import random
import statistics
import time
from typing import Callable

from src import algoritmos
from src.grafo import Grafo

TAMANOS_POR_DEFECTO = [250, 500, 750, 1000, 1250, 1500, 1870]


def medir(funcion: Callable, *args, repeticiones: int = 30) -> float:
    """
    Ejecuta `funcion(*args)` `repeticiones` veces y devuelve la MEDIANA del
    tiempo en milisegundos (time.perf_counter).
    """
    tiempos = []
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        funcion(*args)
        tiempos.append((time.perf_counter() - inicio) * 1000)
    return statistics.median(tiempos)


def subgrafo_inducido(grafo: Grafo, n: int, semilla: int) -> Grafo:
    """
    Subgrafo inducido por n nodos elegidos al azar con random.Random(semilla).
    Sugerencia: usar grafo.subgrafo(nodos_elegidos).
    """
    azar = random.Random(semilla)
    nodos_elegidos = azar.sample(grafo.nodos, n)
    return grafo.subgrafo(nodos_elegidos)


def correr_experimento(grafo: Grafo, tamaños: list[int] | None = None,
                       semilla: int = 42, repeticiones: int = 30) -> list[dict]:
    """
    Para cada tamaño n: construye el subgrafo inducido y mide dfs_componentes,
    bfs_camino (entre dos nodos de la componente mayor), articulaciones_puentes
    y ufds_componentes.

    Devuelve una fila por tamaño, por ejemplo:
        {"n": 500, "m": 312, "dfs_ms": 0.41, "bfs_ms": 0.12,
         "tarjan_ms": 0.90, "ufds_ms": 0.55}
    """
    tamaños = tamaños or TAMANOS_POR_DEFECTO
    filas = []
    for n in tamaños:
        n = min(n, grafo.num_nodos())
        sub = subgrafo_inducido(grafo, n, semilla)
        aristas = sub.aristas()

        dfs_ms = medir(algoritmos.dfs_componentes, sub.adj, repeticiones=repeticiones)
        etiqueta, componentes = algoritmos.dfs_componentes(sub.adj)
        mayor = max(componentes, key=len)
        s, t = mayor[0], mayor[-1]
        bfs_ms = medir(algoritmos.bfs_camino, sub.adj, etiqueta, s, t,
                       repeticiones=repeticiones)
        tarjan_ms = medir(algoritmos.articulaciones_puentes, sub.adj, sub.nodos,
                          repeticiones=repeticiones)
        ufds_ms = medir(algoritmos.ufds_componentes, sub.nodos, aristas,
                        repeticiones=repeticiones)

        filas.append({
            "n": sub.num_nodos(), "m": sub.num_aristas(),
            "dfs_ms": dfs_ms, "bfs_ms": bfs_ms,
            "tarjan_ms": tarjan_ms, "ufds_ms": ufds_ms,
        })
    return filas


def exportar_csv(filas: list[dict], ruta: str) -> None:
    """Guarda las filas en CSV (cabecera = claves del primer dict). Usar el módulo csv."""
    if not filas:
        raise ValueError("No hay filas que exportar")
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
