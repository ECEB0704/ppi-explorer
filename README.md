# Explorador de redes PPI – *S. cerevisiae*

Aplicación de escritorio en Python para analizar la red de interacción
proteína–proteína (PPI) de la levadura *Saccharomyces cerevisiae* como un
**grafo no dirigido y no ponderado**. Proyecto del curso **Complejidad
Algorítmica** (UPC).

Tras la limpieza del dataset (se retiran 74 lazos) la red tiene **1870 nodos y
2203 aristas**. Todos los algoritmos se implementan **sin librerías de grafos**
y en tiempo lineal:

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

Las pruebas de funciones aún no implementadas aparecen como **SKIPPED** y se
activan solas cuando la función deja de lanzar `NotImplementedError`.

## Estructura

```
ppi-explorer/
├── main.py                 # arranca la app
├── requirements.txt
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
    └── test_algoritmos.py
```

## Responsables

| Módulo | Contenido | Responsable | Estado |
|---|---|---|---|
| `src/carga.py`, `src/grafo.py` | Carga, limpieza y grafo | Esteban | Listo |
| `src/gui/` (tema, widgets, dibujo, app) | Base de la interfaz | Esteban | Listo |
| `bfs_camino` + `vista_conectividad.py` | 03 Conectividad | Esteban | Listo |
| `dfs_componentes` | Componentes con DFS iterativo | Leonardo | Listo (a sustentar) |
| `ufds_componentes` | Union-Find | Leonardo | Pendiente |
| `vista_resumen.py`, `vista_componentes.py` | 01 Resumen, 02 Componentes | Leonardo | Pendiente |
| `articulaciones_puentes` | Hopcroft-Tarjan iterativo | Eduardo | Pendiente |
| `src/experimentos.py` | Medición de tiempos | Eduardo | Pendiente |
| `vista_criticas.py`, `vista_rendimiento.py` | 04 Proteínas críticas, 05 Rendimiento | Eduardo | Pendiente |

Cada archivo pendiente tiene comentarios `# TODO (<responsable>): ...` que
describen qué debe ir en el lienzo, el panel derecho y la tabla inferior.
Mientras una función lance `NotImplementedError`, su vista muestra
"Módulo en desarrollo – responsable: <nombre>".

## Convenciones de diseño

- Regla 60-30-10: fondo Gris Porcelana `#E4E3DE` (tarjetas `#F4F3EF`), Taupe
  Seta `#8B7E71` para menú, etiquetas, bordes y nodos (aristas `#C9C2B8`) y
  Ultra Violeta `#6B2BFF` **solo** para el foco.
- Texto `#2B2724`; rojo `#C0392B` solo para errores.
- Títulos en Space Grotesk Bold, textos en Space Grotesk Regular; cifras, IDs,
  tablas y rótulos en MAYÚSCULAS con JetBrains Mono.
- Usar siempre las constantes de `src/gui/tema.py` y los componentes de
  `src/gui/widgets.py` (no escribir colores sueltos).

## Trabajo con git

1. Una rama por integrante: `feat/leonardo`, `feat/esteban`, `feat/eduardo`.
2. Antes de empezar: `git checkout main && git pull`, luego volver a la rama
   propia y traer los cambios (`git merge main`).
3. Commits pequeños y con mensajes descriptivos en español.
4. Solo se integra a `main` si `pytest` pasa completo (sin fallos).
5. No modificar `data/` ni subir el contenido generado en `resultados/`.
