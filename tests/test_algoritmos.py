"""
Pruebas con los valores esperados del dataset (data/).

Las pruebas de funciones aún no implementadas se marcan como SKIP
automáticamente (al lanzar NotImplementedError) y pasan a ejecutarse en
cuanto el responsable las implemente.

networkx se usa SOLO aquí, como verificación independiente.
"""
import os
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from src import algoritmos, experimentos  # noqa: E402
from src.carga import leer_aristas, leer_nodos, limpiar  # noqa: E402
from src.grafo import Grafo  # noqa: E402

DATOS = os.path.join(RAIZ, "data")


def llamar_o_saltar(funcion, *args, **kw):
    """Ejecuta la función; si aún no está implementada, marca la prueba como skip."""
    try:
        return funcion(*args, **kw)
    except NotImplementedError as error:
        pytest.skip(f"Pendiente de implementar ({error})")


# ------------------------------------------------------------------ fixtures
@pytest.fixture(scope="module")
def crudas():
    return leer_aristas(os.path.join(DATOS, "edges.csv"))


@pytest.fixture(scope="module")
def nodos_pos():
    return leer_nodos(os.path.join(DATOS, "nodes.csv"))


@pytest.fixture(scope="module")
def limpieza(crudas, nodos_pos):
    return limpiar(crudas, nodos_pos[0])


@pytest.fixture(scope="module")
def grafo(limpieza, nodos_pos):
    nodos, pos = nodos_pos
    return Grafo(nodos, limpieza[0], pos)


@pytest.fixture(scope="module")
def comps(grafo):
    return algoritmos.dfs_componentes(grafo.adj)


# ------------------------------------------------------------------ carga
def test_lectura(crudas, nodos_pos):
    nodos, pos = nodos_pos
    assert len(crudas) == 2277
    assert len(nodos) == 1870
    assert nodos == list(range(1870))
    assert len(pos) == 1870
    assert pos[67] == pytest.approx((-4.20377369, -13.86229077))


def test_limpieza(limpieza):
    aristas, n_lazos, n_dup = limpieza
    assert n_lazos == 74
    assert n_dup == 0
    assert len(aristas) == 2203
    assert all(u < v for u, v in aristas)


def test_limpieza_casos_borde():
    aristas, lazos, dup = limpiar([(0, 1), (1, 0), (2, 2), (1, 2)], [0, 1, 2])
    assert aristas == [(0, 1), (1, 2)]
    assert (lazos, dup) == (1, 1)
    with pytest.raises(ValueError):
        limpiar([(0, 9)], [0, 1])


# ------------------------------------------------------------------ grafo
def test_grafo_basico(grafo):
    assert grafo.num_nodos() == 1870
    assert grafo.num_aristas() == 2203
    assert sum(grafo.grado(u) for u in grafo.nodos) == 4406
    r = grafo.resumen()
    assert r["nodos"] == 1870 and r["aristas"] == 2203
    assert r["grado_medio"] == pytest.approx(4406 / 1870)
    assert r["densidad"] == pytest.approx(2 * 2203 / (1870 * 1869))
    # no dirigido: simetría de la adyacencia
    assert all(u in grafo.vecinos(v) for u in grafo.nodos for v in grafo.vecinos(u))


def test_subgrafo(grafo):
    sub = grafo.subgrafo([67, 69, 159, 1426])
    assert sub.num_nodos() == 4
    assert sub.num_aristas() >= 3
    assert set(sub.pos) == {67, 69, 159, 1426}


# ------------------------------------------------------------------ DFS
def test_dfs_componentes(comps):
    etiqueta, componentes = comps
    assert len(componentes) == 173
    assert len(componentes[0]) == 1458
    assert sum(1 for c in componentes if len(c) == 1) == 24
    assert sum(len(c) for c in componentes) == 1870
    tamaños = [len(c) for c in componentes]
    assert tamaños == sorted(tamaños, reverse=True)
    assert min(etiqueta.values()) == 1 and max(etiqueta.values()) == 173
    assert all(etiqueta[u] == i + 1 for i, c in enumerate(componentes) for u in c)


# ------------------------------------------------------------------ BFS
def test_bfs_camino(grafo, comps):
    etiqueta, _ = comps
    assert algoritmos.bfs_camino(grafo.adj, etiqueta, 67, 1426) == [67, 69, 159, 1426]


def test_bfs_sin_camino(grafo, comps):
    etiqueta, _ = comps
    assert etiqueta[0] != etiqueta[67]
    assert algoritmos.bfs_camino(grafo.adj, etiqueta, 0, 67) is None


def test_bfs_mismo_nodo(grafo, comps):
    etiqueta, _ = comps
    assert algoritmos.bfs_camino(grafo.adj, etiqueta, 5, 5) == [5]


def test_bfs_camino_valido(grafo, comps):
    """Cada paso del camino debe ser una arista real."""
    etiqueta, componentes = comps
    mayor = componentes[0]
    camino = algoritmos.bfs_camino(grafo.adj, etiqueta, mayor[0], mayor[-1])
    assert camino[0] == mayor[0] and camino[-1] == mayor[-1]
    assert all(b in grafo.vecinos(a) for a, b in zip(camino, camino[1:]))


# ------------------------------------------------------------------ Hopcroft-Tarjan (Eduardo)
def test_articulaciones_puentes(grafo):
    ap, puentes, bloques = llamar_o_saltar(algoritmos.articulaciones_puentes,
                                           grafo.adj, grafo.nodos)
    assert len(ap) == 460
    assert len(puentes) == 1098


# ------------------------------------------------------------------ UFDS (Leonardo)
def test_ufds_componentes(grafo, comps):
    rep = algoritmos.ufds_componentes(grafo.nodos, grafo.aristas())
    assert len(set(rep.values())) == 173
    _, componentes = comps
    grupos = {}
    for u, raiz in rep.items():
        grupos.setdefault(raiz, set()).add(u)
    # Comprobar los 1870 miembros, no solo el número de conjuntos o 4 pares.
    assert set(map(frozenset, componentes)) == set(map(frozenset, grupos.values()))
    assert set(rep) == set(grafo.nodos)
    assert all(rep[raiz] == raiz for raiz in rep.values())


@pytest.mark.parametrize("nodos,aristas,esperado", [
    ([], [], []),
    ([42], [], [{42}]),
    ([-8, 10, 500], [], [{-8}, {10}, {500}]),
    ([10, 20, 30, 40], [(10, 20), (20, 30), (30, 10), (20, 10), (40, 40)],
     [{10, 20, 30}, {40}]),
    ([1, 2, 3, 4, 5, 6], [(1, 2), (3, 4), (5, 6), (2, 4), (6, 4)],
     [{1, 2, 3, 4, 5, 6}]),
])
def test_ufds_casos_borde(nodos, aristas, esperado):
    originales = nodos[:], aristas[:]
    rep = algoritmos.ufds_componentes(nodos, aristas)
    grupos = {}
    for u, raiz in rep.items():
        grupos.setdefault(raiz, set()).add(u)
    assert set(map(frozenset, grupos.values())) == set(map(frozenset, esperado))
    assert all(rep[raiz] == raiz for raiz in rep.values())
    assert (nodos, aristas) == originales


def test_ufds_nodo_inexistente():
    with pytest.raises(ValueError, match="nodo inexistente"):
        algoritmos.ufds_componentes([1], [(1, 2)])


def test_ufds_cadena_larga():
    nodos = list(range(5000))
    rep = algoritmos.ufds_componentes(nodos, list(zip(nodos, nodos[1:])))
    assert len(rep) == 5000
    assert len(set(rep.values())) == 1


def test_ufds_todos_los_grafos_de_cuatro_nodos():
    """Oráculo independiente: los 64 grafos simples sobre cuatro nodos."""
    import itertools
    import networkx as nx

    nodos = [-10, 5, 80, 999]
    posibles = list(itertools.combinations(nodos, 2))
    for mascara in range(1 << len(posibles)):
        aristas = [arista for i, arista in enumerate(posibles) if mascara & (1 << i)]
        g = nx.Graph()
        g.add_nodes_from(nodos)
        g.add_edges_from(aristas)
        rep = algoritmos.ufds_componentes(nodos, aristas)
        grupos = {}
        for u, raiz in rep.items():
            grupos.setdefault(raiz, set()).add(u)
        assert set(map(frozenset, grupos.values())) == set(map(frozenset, nx.connected_components(g)))


# ------------------------------------------------------------------ experimentos (Eduardo)
def test_subgrafo_inducido(grafo):
    sub = llamar_o_saltar(experimentos.subgrafo_inducido, grafo, 250, 42)
    assert sub.num_nodos() == 250
    again = experimentos.subgrafo_inducido(grafo, 250, 42)
    assert sub.nodos == again.nodos  # reproducible con la semilla


def test_medir():
    ms = llamar_o_saltar(experimentos.medir, sum, range(1000), repeticiones=5)
    assert ms >= 0


# ------------------------------------------------------------------ verificación con networkx
def test_verificacion_networkx(grafo, comps):
    nx = pytest.importorskip("networkx")
    G = nx.Graph()
    G.add_nodes_from(grafo.nodos)
    G.add_edges_from(grafo.aristas())
    _, componentes = comps
    assert set(map(frozenset, componentes)) == set(map(frozenset, nx.connected_components(G)))
    assert len(set(nx.articulation_points(G))) == 460
    assert len(list(nx.bridges(G))) == 1098
    largo = len(algoritmos.bfs_camino(grafo.adj, comps[0], 67, 1426)) - 1
    assert largo == nx.shortest_path_length(G, 67, 1426)
