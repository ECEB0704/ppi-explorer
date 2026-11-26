"""
Análisis complementario TB1 - Grupo 3 (Análisis de redes biológicas)
Red PPI de levadura (interactome_yeast, Netzschleuder/KONECT).

Implementa SIN librerías de grafos:
  1) Componentes conexas con DFS iterativo (pila explícita)      O(V+E)
  2) Puntos de articulación, puentes y componentes biconexas
     (Hopcroft-Tarjan, DFS iterativo con low-link)               O(V+E)
  3) Demostración: si el CSV se leyera como DIRIGIDO (source->target),
     Kosaraju devuelve 1870 SCC de tamaño 1 (el grafo es un DAG).
Luego valida los resultados contra networkx (solo como verificación).

Uso:  python -I analisis_tb1.py <carpeta_dataset> <carpeta_salida>
"""
import sys, os, collections

D, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- carga
def leer_csv_pares(ruta):
    pares = []
    with open(ruta) as f:
        for linea in f:
            if linea.startswith('#') or not linea.strip():
                continue
            a, b = linea.strip().split(',')[:2]
            pares.append((int(a), int(b)))
    return pares


def leer_nodos(ruta):
    nodos, pos = [], {}
    with open(ruta) as f:
        for linea in f:
            if linea.startswith('#'):
                continue
            i, resto = linea.split(',', 1)
            nums = resto.replace('"', '').replace('array([', '').replace('])', '').split(',')
            pos[int(i)] = (float(nums[0]), float(nums[1]))
            nodos.append(int(i))
    return nodos, pos


crudas = leer_csv_pares(f"{D}/edges.csv")
nodos, pos = leer_nodos(f"{D}/nodes.csv")
V = set(nodos)
assert all(a in V and b in V for a, b in crudas)
lazos = sum(1 for a, b in crudas if a == b)
aristas = sorted({(min(a, b), max(a, b)) for a, b in crudas if a != b})
adj = {v: [] for v in nodos}
for a, b in aristas:
    adj[a].append(b)
    adj[b].append(a)
n, m = len(nodos), len(aristas)


# ------------------------------------------ 1) componentes conexas (DFS)
def componentes_dfs(adj):
    etiqueta, comps = {}, []
    for origen in adj:
        if origen in etiqueta:
            continue
        cid = len(comps)
        pila = [origen]
        etiqueta[origen] = cid
        miembros = []
        while pila:
            u = pila.pop()
            miembros.append(u)
            for v in adj[u]:
                if v not in etiqueta:
                    etiqueta[v] = cid
                    pila.append(v)
        comps.append(miembros)
    return etiqueta, comps


etiqueta, comps = componentes_dfs(adj)


# --------------- 2) articulación / puentes / biconexas (Hopcroft-Tarjan)
def biconexas_iterativo(adj):
    disc, low, padre = {}, {}, {}
    t = 0
    articulacion, puentes, bloques = set(), [], []
    pila_aristas = []
    for raiz in adj:
        if raiz in disc:
            continue
        disc[raiz] = low[raiz] = t; t += 1
        padre[raiz] = None
        hijos_raiz = 0
        pila = [(raiz, iter(adj[raiz]))]
        while pila:
            u, it = pila[-1]
            avanzo = False
            for v in it:
                if v not in disc:                       # arista de árbol
                    padre[v] = u
                    disc[v] = low[v] = t; t += 1
                    pila_aristas.append((u, v))
                    pila.append((v, iter(adj[v])))
                    if u == raiz:
                        hijos_raiz += 1
                    avanzo = True
                    break
                elif v != padre[u] and disc[v] < disc[u]:  # arista de retroceso
                    low[u] = min(low[u], disc[v])
                    pila_aristas.append((u, v))
            if avanzo:
                continue
            pila.pop()                                   # u terminado
            p = padre[u]
            if p is not None:
                low[p] = min(low[p], low[u])
                if low[u] > disc[p]:
                    puentes.append((p, u))
                if low[u] >= disc[p]:
                    if padre[p] is not None:
                        articulacion.add(p)
                    bloque = set()
                    while True:
                        a, b = pila_aristas.pop()
                        bloque.update((a, b))
                        if (a, b) == (p, u):
                            break
                    bloques.append(bloque)
        if hijos_raiz >= 2:
            articulacion.add(raiz)
    return articulacion, puentes, bloques


AP, BR, BLOQ = biconexas_iterativo(adj)


# --------------- 3) lectura (incorrecta) como dirigido + Kosaraju
def kosaraju(nodos, arcos):
    g = {v: [] for v in nodos}; gt = {v: [] for v in nodos}
    for a, b in arcos:
        g[a].append(b); gt[b].append(a)
    visto, orden = set(), []
    for s in nodos:
        if s in visto:
            continue
        visto.add(s)
        pila = [(s, iter(g[s]))]
        while pila:
            u, it = pila[-1]
            for v in it:
                if v not in visto:
                    visto.add(v); pila.append((v, iter(g[v]))); break
            else:
                pila.pop(); orden.append(u)
    comp, scc = {}, []
    for s in reversed(orden):
        if s in comp:
            continue
        cid = len(scc); comp[s] = cid; pila = [s]; miem = []
        while pila:
            u = pila.pop(); miem.append(u)
            for v in gt[u]:
                if v not in comp:
                    comp[v] = cid; pila.append(v)
        scc.append(miem)
    return scc


arcos_dirigidos = [(a, b) for a, b in crudas if a != b]
scc_mal = kosaraju(nodos, arcos_dirigidos)
arcos_simetricos = arcos_dirigidos + [(b, a) for a, b in arcos_dirigidos]
scc_sim = kosaraju(nodos, arcos_simetricos)

# ---------------------------------------------------------------- reporte
grado = {v: len(adj[v]) for v in nodos}
tam = sorted((len(c) for c in comps), reverse=True)
mayor = max(comps, key=len)
ap_mayor = AP & set(mayor)
bloq_3 = [b for b in BLOQ if len(b) >= 3]
lineas = [
    f"Nodos: {n} | registros originales: {len(crudas)} | lazos: {lazos} | aristas limpias: {m}",
    f"source<target en todas las filas: {all(a < b for a, b in crudas if a != b)}",
    f"Componentes conexas (DFS): {len(comps)} | aislados: {tam.count(1)} | mayor: {tam[0]} ({100*tam[0]/n:.2f} %)",
    f"Distribución de tamaños: {sorted(collections.Counter(tam).items())}",
    f"Suma de grados: {sum(grado.values())} = 2*{m}",
    f"Nodos de grado 1: {sum(1 for g in grado.values() if g == 1)} ({100*sum(1 for g in grado.values() if g == 1)/n:.1f} %)",
    f"Top grado: {sorted(grado.items(), key=lambda x: -x[1])[:5]}",
    f"Puntos de articulación: {len(AP)} (en componente mayor: {len(ap_mayor)})",
    f"Puentes: {len(BR)} | componentes biconexas: {len(BLOQ)} (con >=3 nodos: {len(bloq_3)}; mayor: {max(len(b) for b in BLOQ)})",
    f"SCC leyendo source->target como dirigido: {len(scc_mal)} (mayor: {max(len(c) for c in scc_mal)})",
    f"SCC del grafo simétrico (u->v y v->u): {len(scc_sim)} -> igual a componentes conexas: "
    f"{set(map(frozenset, scc_sim)) == set(map(frozenset, comps))}",
]

# validación independiente con networkx
try:
    import networkx as nx
    G = nx.Graph(); G.add_nodes_from(nodos); G.add_edges_from(aristas)
    ok = (set(map(frozenset, comps)) == set(map(frozenset, nx.connected_components(G)))
          and AP == set(nx.articulation_points(G))
          and {frozenset(e) for e in BR} == {frozenset(e) for e in nx.bridges(G)}
          and set(map(frozenset, BLOQ)) == set(map(frozenset, nx.biconnected_components(G))))
    lineas.append(f"Validación con networkx (CC, AP, puentes, biconexas): {ok}")
    L = G.subgraph(mayor)
    lineas.append(f"Componente mayor: diámetro {nx.diameter(L)}, distancia media {nx.average_shortest_path_length(L):.2f}")
except ImportError:
    pass

open(f"{OUT}/resultados.txt", "w").write("\n".join(lineas) + "\n")
print("\n".join(lineas))

# ---------------------------------------------------------------- figuras
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AZUL, NAR, GRIS, ROJO = "#24577a", "#d4762c", "#9aa5b1", "#c0392b"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

# Figura: distribución de grados (log-log) + tamaños de componentes
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.7))
cnt = collections.Counter(g for g in grado.values() if g > 0)
ks = sorted(cnt)
a1.scatter(ks, [cnt[k] / n for k in ks], s=14, color=AZUL)
a1.set_xscale("log"); a1.set_yscale("log")
a1.set_xlabel("Grado k (número de interacciones)"); a1.set_ylabel("P(k)")
a1.set_title("a) Distribución de grados (log-log)", fontsize=9, loc="left")
for s in ("top", "right"): a1.spines[s].set_visible(False)
ct = collections.Counter(tam)
etq = [str(k) for k in sorted(ct)]
vals = [ct[k] for k in sorted(ct)]
b = a2.bar(etq, vals, color=[AZUL if k == tam[0] else NAR for k in sorted(ct)])
for r, v in zip(b, vals):
    a2.text(r.get_x() + r.get_width() / 2, v + 1.5, str(v), ha="center", fontsize=8)
a2.set_xlabel("Tamaño de la componente (nodos)"); a2.set_ylabel("N.º de componentes")
a2.set_title("b) Componentes conexas por tamaño", fontsize=9, loc="left")
for s in ("top", "right"): a2.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_grados_componentes.png", dpi=220)
plt.close(fig)

# Figura: puntos de articulación en una región de la componente mayor
import networkx as nx
G = nx.Graph(); G.add_nodes_from(nodos); G.add_edges_from(aristas)
centro = 57  # tercer nodo de mayor grado
region = set(nx.ego_graph(G, centro, radius=2).nodes())
H = G.subgraph(region)
pos_h = nx.kamada_kawai_layout(H)
fig, ax = plt.subplots(figsize=(6.6, 3.9))
puentes_set = {frozenset(e) for e in BR}
col_e = [ROJO if frozenset(e) in puentes_set else GRIS for e in H.edges()]
nx.draw_networkx_edges(H, pos_h, ax=ax, edge_color=col_e, width=0.9)
cols = [ROJO if v in AP else AZUL for v in H.nodes()]
sz = [70 if v in AP else 28 for v in H.nodes()]
nx.draw_networkx_nodes(H, pos_h, ax=ax, node_color=cols, node_size=sz, linewidths=0)
lab = {v: str(v) for v in H.nodes() if v in AP and H.degree(v) >= 4}
nx.draw_networkx_labels(H, pos_h, labels=lab, ax=ax, font_size=7, font_color="black",
                        verticalalignment="bottom")
ax.set_axis_off()
ax.set_title(f"Vecindario a 2 saltos de la proteína {centro}: {H.number_of_nodes()} nodos, "
             f"{H.number_of_edges()} aristas", fontsize=9, loc="left")
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker='o', ls='', color=ROJO, label='Punto de articulación'),
                   Line2D([], [], marker='o', ls='', color=AZUL, label='Otro nodo'),
                   Line2D([], [], color=ROJO, label='Puente')],
          loc="lower left", fontsize=7, frameon=False)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_articulacion.png", dpi=220)
plt.close(fig)
print("region", H.number_of_nodes(), H.number_of_edges(), "AP en region", len(AP & region))
