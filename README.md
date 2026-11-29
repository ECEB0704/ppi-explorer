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
| `ufds_componentes` | Union-Find | Leonardo | Listo y validado contra DFS |
| `vista_resumen.py`, `vista_componentes.py` | 01 Resumen, 02 Componentes | Leonardo | Listo |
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

## Entrega de Leonardo

Implementación en `feat/leonardo`, tomando como referencia las pantallas
[01 Resumen y 02 Componentes de Figma](https://www.figma.com/design/e1BAWEkv7oetqW3Vy7Nt19/Complejidad-Algoritmica---DISE%C3%91OS?node-id=0-1).
La interfaz usa `tema.py`, `Tabla`, `Tarjeta` y el dibujo existente con las
coordenadas de `nodes.csv`; los valores ilustrativos de Figma se sustituyen
por cálculos sobre el dataset cargado.

- **Resumen:** grafo completo, seis tarjetas (nodos, aristas, grado medio,
  densidad, grado máximo y aislados), barras con la proporción de nodos por
  grupo de componentes, limpieza y suma de grados. La tabla muestra las diez
  proteínas de mayor grado; seleccionar una resalta su posición en la red.
  El panel tiene desplazamiento vertical para ventanas pequeñas.
- **Componentes:** índice desplazable de todas las componentes, con tamaño,
  aristas, porcentaje de la red y grado máximo. El filtro establece un tamaño
  mínimo inclusivo. La selección inicial es C1; al cambiarla se dibuja el
  subgrafo completo y se muestran todos sus miembros en una lista desplazable.
- **Exportación:** el botón guarda los miembros de la selección en
  `resultados/componente_<id>.csv`, con columnas `componente,proteina,grado`.
  Reexportar la misma componente reemplaza ese archivo. Se usa UTF-8 con BOM
  para facilitar su apertura en Excel. Se incluyen los aislados con grado 0.
- **Datos nuevos:** títulos y métricas se recalculan al cargar otra carpeta;
  también se contemplan redes vacías y componentes de un solo nodo.
- **Módulos pendientes:** la columna de articulaciones muestra `PENDIENTE`
  hasta que se implemente Hopcroft-Tarjan. No se copian el diámetro, distancia
  media, excentricidades ni tiempos ilustrativos de Figma.

### Validación para el informe

Sobre los datos originales del repositorio se leyeron 2277 interacciones y
se retiraron 74 lazos, sin duplicados. El grafo simple resultante contiene
1870 proteínas y 2203 interacciones, con suma de grados 4406 = 2 × 2203.

| Comprobación | DFS iterativo | UFDS | Resultado |
|---|---:|---:|---|
| Proteínas cubiertas | 1870 | 1870 | Coinciden |
| Componentes conexas | 173 | 173 | Coinciden |
| Tamaño de la mayor | 1458 | 1458 | Coinciden |
| Componentes de un nodo | 24 | 24 | Coinciden |
| Partición completa de proteínas | 173 conjuntos | 173 conjuntos | Idénticos |

La componente mayor representa el 77.97 % de las proteínas. Las otras cuatro
componentes de siete nodos reúnen 28 proteínas (1.50 %); las 144 componentes
de dos a seis nodos reúnen 360 (19.25 %), y los 24 aislados representan 1.28 %.

Para comprobar **DFS = UFDS** se agruparon los nodos por representante UFDS
y se comparó el conjunto de conjuntos de miembros contra las componentes
de DFS. Los identificadores de componente y las raíces de UFDS pueden ser
distintos; lo que debe coincidir es la partición. La comparación cubre los
1870 nodos y detecta particiones diferentes aunque tengan la misma cantidad
de componentes. `coinciden_particiones` implementa esta comprobación en la
pantalla 02 y el test del dataset contrasta también todos los conjuntos.

Pruebas reproducibles desde la raíz del repositorio:

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\python main.py
```

Resultado de esta entrega: **22 pruebas pasadas y 3 saltadas**. Las saltadas
corresponden a `articulaciones_puentes`, `subgrafo_inducido` y `medir`, todavía
pendientes de Eduardo. Se verifican además redes vacías, aislados, IDs no
consecutivos, ciclos, aristas repetidas, nodos inexistentes, una cadena de
5000 nodos y los 64 grafos simples posibles de cuatro nodos contra NetworkX
(usado únicamente en pruebas). También se prueba la exportación CSV.

La muestra de diez datos preparada por el equipo se incorporó al informe
como Tabla 2, al final de la sección 2.1, después de la tabla de archivos.
La tabla de proteínas destacadas de la app es un ranking por grado y no
sustituye esa muestra.

### Guion breve para sustentar DFS y UFDS

1. **Representación:** una lista de adyacencia por proteína. Una interacción
   no dirigida aparece en las listas de ambos extremos. Los aislados están
   incluidos con lista vacía.
2. **DFS iterativo:** recorrer todos los nodos. Desde cada nodo no visitado,
   iniciar una pila y descubrir todos los nodos alcanzables: forman una
   componente. Marcar al apilar evita agregar un nodo repetidas veces.
   Al vaciar la pila, continuar buscando otro origen no visitado.
3. **Corrección de DFS:** solo se llega a un nodo mediante aristas, por lo
   que todos los descubiertos están conectados al origen. Si hubiera otro
   nodo alcanzable sin descubrir, el recorrido habría explorado el primer
   enlace hacia él. Por tanto, cada recorrido obtiene exactamente una
   componente. El bucle exterior cubre también componentes separadas y aislados.
4. **Costo de DFS:** el recorrido visita cada nodo una vez y examina dos
   entradas por arista: O(V + E), con O(V) de espacio auxiliar. Esta función
   ordena además los miembros y las componentes para ofrecer IDs estables;
   esa presentación añade hasta O(V log V). La cota de la función completa
   es O(V + E + V log V). La pila explícita evita el límite de recursión.
5. **UFDS:** inicialmente cada nodo es su propio conjunto. Por cada arista
   se unen las raíces de sus extremos; si ya coinciden, no se hace nada.
   El árbol de menor rango se cuelga del de mayor rango. Si los rangos son
   iguales, solo aumenta el rango de la raíz elegida. El rango es una cota
   de altura; no se recalcula cuando se comprimen caminos.
6. **Compresión:** `encontrar` busca la raíz y luego hace que todos los nodos
   del camino apunten directamente a ella. Se devuelve la raíz final de
   cada proteína, incluidos los aislados. Complejidad amortizada:
   O((V + E) · α(V)), con O(V) de espacio. Las uniones siguen las aristas,
   por lo que no pueden unir componentes desconectadas, y todo camino queda
   unido al procesar sus aristas.
7. **Cierre de la validación:** son dos técnicas distintas que producen
   exactamente los mismos 173 grupos; la comparación no depende del nombre
   de sus etiquetas ni se limita a contar grupos.
