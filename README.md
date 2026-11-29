# Explorador de redes PPI – *S. cerevisiae*

Aplicación de escritorio en Python para analizar la red de interacción
proteína–proteína (PPI) de la levadura *Saccharomyces cerevisiae* como un
**grafo no dirigido y no ponderado**. Proyecto del curso **Complejidad
Algorítmica** (UPC).

Tras la limpieza del dataset (se retiran 74 lazos) la red tiene **1870 nodos y
2203 aristas**. Los algoritmos de producción se implementan **sin librerías
de grafos**. Estas son las complejidades de sus recorridos y operaciones
(el ordenamiento para presentar las componentes se detalla más adelante):

| Pregunta | Algoritmo | Complejidad |
|---|---|---|
| ¿Cuántas piezas tiene la red? | DFS iterativo / Union-Find | O(V + E) / O((V + E)·α(V)) |
| ¿Están conectadas dos proteínas? | BFS (camino mínimo) | O(V + E) |
| ¿Qué proteínas sostienen la red? | Hopcroft-Tarjan (articulaciones y puentes) | O(V + E) |

### Valores de referencia

| Métrica | Valor |
|---|---|
| Nodos / aristas | 1870 / 2203 |
| Suma de grados | 4406 |
| Componentes conexas | 173 (mayor: 1458 nodos; 24 aislados) |
| Puntos de articulación | 460 |
| Puentes | 1098 |
| Camino BFS 67 → 1426 | 67 → 69 → 159 → 1426 |

## Autores

- Leonardo Delgado Arriola (U202321020)
- Esteban Chavez Bardales (U20241B761)
- Eduardo Velasquez Laquihuanaco (U202323350)

## Requisitos

- Python 3.11 o superior (con Tkinter, incluido en el instalador oficial).
- Dependencias: `customtkinter`, `matplotlib` y `pytest` (ver `requirements.txt`).
  `networkx` solo se usa en `tests/` como verificación independiente.

## Instalación

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
```

Al iniciar se carga `data/`, se limpia, se construye el grafo y se precalculan
las componentes una sola vez; todas las vistas comparten ese estado. El botón
**Cargar dataset (.csv)** permite elegir otra carpeta con `edges.csv` y `nodes.csv`.

## Pruebas

```bash
pytest
```

Resultado esperado: **25 pruebas pasadas**. Se comprueban los valores de
referencia y casos borde (redes vacías, aislados, ciclos, aristas repetidas,
nodos inexistentes). `networkx` se usa solo en las pruebas como verificación.

## Estructura

```
ppi-explorer/
├── main.py                 # arranca la app
├── requirements.txt
├── pytest.ini
├── data/                   # edges.csv, nodes.csv, gprops.csv (no modificar)
├── fonts/                  # Space Grotesk y JetBrains Mono
├── referencia/             # analisis_tb1.py (DFS, Hopcroft-Tarjan, Kosaraju)
├── resultados/             # tiempos.csv, rutas exportadas y figuras
├── src/
│   ├── carga.py            # lectura y limpieza del CSV
│   ├── grafo.py            # clase Grafo (listas de adyacencia)
│   ├── algoritmos.py       # DFS, BFS, Hopcroft-Tarjan, UFDS
│   ├── experimentos.py     # medición de tiempos
│   └── gui/
│       ├── tema.py         # paleta, fuentes y constantes de estilo
│       ├── widgets.py      # tarjetas, tabla, aviso y clase base de las vistas
│       ├── dibujo.py       # dibujo del grafo con matplotlib embebido
│       ├── app.py          # ventana, barra superior, menú y estado compartido
│       ├── vista_resumen.py
│       ├── vista_componentes.py
│       ├── vista_conectividad.py
│       ├── vista_criticas.py
│       └── vista_rendimiento.py
└── tests/
    ├── test_algoritmos.py
    └── test_componentes.py
```

## Responsables

| Módulo | Contenido | Responsable |
|---|---|---|
| `src/carga.py`, `src/grafo.py` | Carga, limpieza y grafo | Esteban |
| `src/gui/` (tema, widgets, dibujo, app) | Base de la interfaz | Esteban |
| `bfs_camino` + `vista_conectividad.py` | 03 Conectividad | Esteban |
| `dfs_componentes`, `ufds_componentes` | Componentes con DFS iterativo y Union-Find | Leonardo |
| `vista_resumen.py`, `vista_componentes.py` | 01 Resumen, 02 Componentes | Leonardo |
| `articulaciones_puentes` | Hopcroft-Tarjan iterativo | Eduardo |
| `src/experimentos.py` | Medición de tiempos | Eduardo |
| `vista_criticas.py`, `vista_rendimiento.py` | 04 Proteínas críticas, 05 Rendimiento | Eduardo |

## Convenciones de diseño

- Regla 60-30-10: fondo Gris Porcelana `#E4E3DE` (tarjetas `#F4F3EF`), Taupe
  Seta `#8B7E71` para menú, etiquetas, bordes y nodos (aristas `#C9C2B8`) y
  Ultra Violeta `#6B2BFF` **solo** para el foco.
- Texto `#2B2724`; rojo `#C0392B` solo para errores.
- Títulos en Space Grotesk Bold, textos en Space Grotesk Regular; cifras, IDs,
  tablas y rótulos en MAYÚSCULAS con JetBrains Mono.
- Usar siempre las constantes de `src/gui/tema.py` y los componentes de
  `src/gui/widgets.py` (no escribir colores sueltos).
