"""
Algoritmos sobre el grafo no dirigido, implementados SIN librerías de grafos.

Todas las funciones reciben la lista de adyacencia `adj: dict[int, list[int]]`
(o los nodos y aristas) y trabajan en tiempo lineal O(V + E), salvo que se
indique lo contrario.
"""
from __future__ import annotations

from collections import deque


# ======================================================================
# 1) Componentes conexas – DFS iterativo              (responsable: Leonardo)
# ======================================================================
def dfs_componentes(adj: dict[int, list[int]]
                    ) -> tuple[dict[int, int], list[list[int]]]:
    """
    Encuentra las componentes conexas con un DFS iterativo (pila explícita).

    Devuelve:
        etiqueta:    nodo -> id de su componente (ids desde 1).
        componentes: lista de componentes (cada una, lista ordenada de nodos),
                     de mayor a menor tamaño. La componente en la posición i
                     tiene id i + 1, es decir, la componente 1 es la mayor.

    Recorrido: O(V + E). Cada nodo entra a la pila una sola vez y cada
    lista de adyacencia se recorre una sola vez. Se usa una pila explícita en
    lugar de recursión para no superar el límite de recursión de Python en
    componentes grandes (la mayor tiene 1458 nodos). El ordenamiento de
    miembros y componentes añade hasta O(V log V) para la salida determinista.
    """
    visitado: set[int] = set()
    componentes: list[list[int]] = []

    for origen in adj:                      # recorre todos los nodos
        if origen in visitado:
            continue
        # Nueva componente: DFS desde `origen`.
        miembros: list[int] = []
        pila = [origen]
        visitado.add(origen)                # se marca al apilar, no al sacar
        while pila:
            u = pila.pop()
            miembros.append(u)
            for v in adj[u]:
                if v not in visitado:
                    visitado.add(v)
                    pila.append(v)
        miembros.sort()
        componentes.append(miembros)

    # Orden: mayor tamaño primero; a igual tamaño, por el menor ID (determinista).
    componentes.sort(key=lambda c: (-len(c), c[0]))

    # Etiquetas desde 1 según el orden final.
    etiqueta: dict[int, int] = {}
    for cid, comp in enumerate(componentes, start=1):
        for u in comp:
            etiqueta[u] = cid
    return etiqueta, componentes


# ======================================================================
# 2) Camino mínimo – BFS                                (responsable: Esteban)
# ======================================================================
def bfs_camino(adj: dict[int, list[int]], etiqueta: dict[int, int],
               s: int, t: int) -> list[int] | None:
    """
    Camino con el menor número de interacciones entre s y t (BFS).

    Si s y t están en componentes distintas responde None en O(1) usando la
    etiqueta precalculada por `dfs_componentes`, sin recorrer el grafo.
    En otro caso recorre por niveles guardando el padre de cada nodo y
    reconstruye el camino de t hacia s.

    Complejidad: O(V + E) en el peor caso (acotado por la componente).
    """
    if s not in adj or t not in adj:
        raise KeyError("Nodo inexistente")
    if etiqueta[s] != etiqueta[t]:
        return None
    if s == t:
        return [s]

    padre: dict[int, int | None] = {s: None}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for v in adj[u]:
            if v in padre:
                continue
            padre[v] = u
            if v == t:                       # se puede cortar al descubrir t
                camino = [t]
                while padre[camino[-1]] is not None:
                    camino.append(padre[camino[-1]])
                camino.reverse()
                return camino
            cola.append(v)
    return None  # no debería ocurrir si la etiqueta es correcta


# ======================================================================
# 3) Puntos de articulación y puentes – Hopcroft-Tarjan (responsable: Eduardo)
# ======================================================================
def articulaciones_puentes(adj: dict[int, list[int]], nodos: list[int]
                           ) -> tuple[set[int], list[tuple[int, int]], list[set[int]]]:
    """
    Puntos de articulación, puentes y componentes biconexas (Hopcroft-Tarjan).

    Debe implementarse con DFS ITERATIVO (pila de (nodo, iterador de vecinos))
    manteniendo disc[u] (tiempo de descubrimiento) y low[u] (menor disc
    alcanzable con una arista de retroceso). Reglas:
        - (p, u) es puente si low[u] >  disc[p].
        - p no raíz es articulación si low[u] >= disc[p] para algún hijo u.
        - la raíz es articulación si tiene >= 2 hijos en el árbol DFS.
    Las componentes biconexas se obtienen con una pila de aristas.
    Ver referencia/analisis_tb1.py (función biconexas_iterativo).

    Devuelve (articulaciones, puentes, bloques_biconexos).
    Esperado en el dataset: 460 articulaciones y 1098 puentes.
    Complejidad objetivo: O(V + E).
    """
    disc: dict[int, int] = {}
    low: dict[int, int] = {}
    padre: dict[int, int | None] = {}
    tiempo = 0
    articulaciones: set[int] = set()
    puentes: list[tuple[int, int]] = []
    bloques: list[set[int]] = []
    pila_aristas: list[tuple[int, int]] = []

    for raiz in nodos:
        if raiz in disc:
            continue
        disc[raiz] = low[raiz] = tiempo
        tiempo += 1
        padre[raiz] = None
        hijos_raiz = 0
        pila = [(raiz, iter(adj[raiz]))]
        while pila:
            u, it = pila[-1]
            avanzo = False
            for v in it:
                if v not in disc:                          # arista de árbol
                    padre[v] = u
                    disc[v] = low[v] = tiempo
                    tiempo += 1
                    pila_aristas.append((u, v))
                    pila.append((v, iter(adj[v])))
                    if u == raiz:
                        hijos_raiz += 1
                    avanzo = True
                    break
                elif v != padre[u] and disc[v] < disc[u]:   # arista de retroceso
                    low[u] = min(low[u], disc[v])
                    pila_aristas.append((u, v))
            if avanzo:
                continue
            pila.pop()                                      # u terminado
            p = padre[u]
            if p is not None:
                low[p] = min(low[p], low[u])
                if low[u] > disc[p]:
                    puentes.append((p, u))
                if low[u] >= disc[p]:
                    if padre[p] is not None:
                        articulaciones.add(p)
                    bloque: set[int] = set()
                    while True:
                        a, b = pila_aristas.pop()
                        bloque.update((a, b))
                        if (a, b) == (p, u):
                            break
                    bloques.append(bloque)
        if hijos_raiz >= 2:
            articulaciones.add(raiz)

    return articulaciones, puentes, bloques


# ======================================================================
# 4) Componentes con Union-Find (UFDS)                 (responsable: Leonardo)
# ======================================================================
def ufds_componentes(nodos: list[int], aristas: list[tuple[int, int]]
                     ) -> dict[int, int]:
    """
    Componentes conexas con Union-Find (unión por rango + compresión de caminos).

    Devuelve nodo -> representante (raíz) de su conjunto. Dos nodos
    están en la misma componente si y solo si tienen el mismo representante.
    Sirve para validar `dfs_componentes` (deben salir 173 conjuntos).

    Complejidad amortizada: O((V + E) · α(V)); espacio adicional O(V).
    Los extremos de cada arista deben pertenecer a `nodos` (ValueError si no).
    """
    padre = {u: u for u in nodos}
    rango = {u: 0 for u in nodos}

    def encontrar(u: int) -> int:
        # Buscar la raíz sin recursión y comprimir todo el camino hasta ella.
        raiz = u
        while padre[raiz] != raiz:
            raiz = padre[raiz]
        while padre[u] != u:
            siguiente = padre[u]
            padre[u] = raiz
            u = siguiente
        return raiz

    for u, v in aristas:
        if u not in padre or v not in padre:
            raise ValueError(f"La arista ({u}, {v}) usa un nodo inexistente")
        ru, rv = encontrar(u), encontrar(v)
        if ru == rv:
            continue
        # El árbol de menor rango queda bajo el de mayor rango.
        if rango[ru] < rango[rv]:
            ru, rv = rv, ru
        padre[rv] = ru
        if rango[ru] == rango[rv]:
            rango[ru] += 1

    # Incluir también los aislados y devolver raíces, no padres intermedios.
    return {u: encontrar(u) for u in nodos}
