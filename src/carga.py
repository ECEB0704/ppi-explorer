"""
Carga y limpieza del dataset (formato Netzschleuder / KONECT).

edges.csv  -> "# source, target" y luego filas "u,v" (enteros).
nodes.csv  -> "# index, _pos"   y luego filas 67,"array([ x, y])".

Cada par (u, v) representa una interacción NO dirigida: el orden de las
columnas no implica dirección.
"""
from __future__ import annotations


def leer_aristas(ruta: str) -> list[tuple[int, int]]:
    """Lee edges.csv y devuelve la lista cruda de pares (u, v), sin limpiar."""
    aristas: list[tuple[int, int]] = []
    with open(ruta, encoding="utf-8") as f:
        for num_linea, linea in enumerate(f, start=1):
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            partes = linea.split(",")
            if len(partes) < 2:
                raise ValueError(f"{ruta}:{num_linea}: se esperaban dos columnas")
            try:
                aristas.append((int(partes[0]), int(partes[1])))
            except ValueError as e:
                raise ValueError(f"{ruta}:{num_linea}: valor no entero") from e
    return aristas


def leer_nodos(ruta: str) -> tuple[list[int], dict[int, tuple[float, float]]]:
    """
    Lee nodes.csv.

    Devuelve (nodos, pos): la lista de IDs en orden ascendente y un diccionario
    ID -> (x, y) con las coordenadas de dibujo.
    """
    pos: dict[int, tuple[float, float]] = {}
    with open(ruta, encoding="utf-8") as f:
        for num_linea, linea in enumerate(f, start=1):
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            ident, resto = linea.split(",", 1)
            # resto = "array([ -4.20377369, -13.86229077])"
            limpio = (resto.replace('"', "").replace("array([", "")
                      .replace("])", "").split(","))
            try:
                x, y = float(limpio[0]), float(limpio[1])
                pos[int(ident)] = (x, y)
            except (ValueError, IndexError) as e:
                raise ValueError(f"{ruta}:{num_linea}: posición inválida") from e
    nodos = sorted(pos)
    return nodos, pos


def limpiar(aristas: list[tuple[int, int]], nodos: list[int]
            ) -> tuple[list[tuple[int, int]], int, int]:
    """
    Limpia la lista de aristas para un grafo simple NO dirigido.

    - Retira los lazos (u == v).
    - Normaliza cada par como (min, max) y retira duplicados, incluido el
      caso (v, u) cuando ya existe (u, v).
    - Verifica que ambos extremos existan en la lista de nodos.

    Devuelve (aristas_limpias ordenadas, n_lazos, n_duplicados).
    Complejidad: O(E log E) por el ordenamiento final.
    """
    conjunto_nodos = set(nodos)
    vistas: set[tuple[int, int]] = set()
    n_lazos = 0
    n_duplicados = 0
    for u, v in aristas:
        if u not in conjunto_nodos or v not in conjunto_nodos:
            raise ValueError(f"La arista ({u}, {v}) usa un nodo inexistente")
        if u == v:
            n_lazos += 1
            continue
        par = (u, v) if u < v else (v, u)
        if par in vistas:
            n_duplicados += 1
            continue
        vistas.add(par)
    return sorted(vistas), n_lazos, n_duplicados
