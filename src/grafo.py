"""Representación del grafo no dirigido mediante listas de adyacencia."""
from __future__ import annotations

from typing import Iterable


class Grafo:
    """
    Grafo simple, no dirigido y no ponderado.

    Atributos:
        nodos: lista de IDs (orden ascendente).
        pos:   ID -> (x, y), coordenadas solo para dibujar.
        adj:   ID -> lista de vecinos (orden ascendente, para resultados
               deterministas en DFS/BFS).
    """

    def __init__(self, nodos: Iterable[int], aristas: Iterable[tuple[int, int]],
                 pos: dict[int, tuple[float, float]] | None = None):
        self.nodos: list[int] = sorted(nodos)
        self.pos: dict[int, tuple[float, float]] = dict(pos or {})
        self.adj: dict[int, list[int]] = {u: [] for u in self.nodos}
        self._m = 0
        for u, v in aristas:
            self.adj[u].append(v)
            self.adj[v].append(u)
            self._m += 1
        for vecinos in self.adj.values():
            vecinos.sort()

    # ------------------------------------------------------------ consultas
    def vecinos(self, u: int) -> list[int]:
        return self.adj[u]

    def grado(self, u: int) -> int:
        return len(self.adj[u])

    def num_nodos(self) -> int:
        return len(self.nodos)

    def num_aristas(self) -> int:
        return self._m

    def aristas(self) -> list[tuple[int, int]]:
        """Cada arista una sola vez, como (u, v) con u < v."""
        return [(u, v) for u in self.nodos for v in self.adj[u] if u < v]

    def __contains__(self, u: int) -> bool:
        return u in self.adj

    def resumen(self) -> dict:
        """Métricas básicas: nodos, aristas, grado medio, densidad, grado máximo."""
        n, m = self.num_nodos(), self.num_aristas()
        grado_max = max((len(v) for v in self.adj.values()), default=0)
        return {
            "nodos": n,
            "aristas": m,
            "grado_medio": (2 * m / n) if n else 0.0,
            "densidad": (2 * m / (n * (n - 1))) if n > 1 else 0.0,
            "grado_maximo": grado_max,
        }

    def subgrafo(self, nodos: Iterable[int]) -> "Grafo":
        """Subgrafo inducido por el conjunto de nodos dado. O(V' + E')."""
        conjunto = set(nodos)
        aristas = [(u, v) for u in conjunto for v in self.adj[u]
                   if v in conjunto and u < v]
        pos = {u: self.pos[u] for u in conjunto if u in self.pos}
        return Grafo(conjunto, aristas, pos)
