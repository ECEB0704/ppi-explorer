"""
04 · Proteínas críticas — "Qué sostiene la red."       (responsable: Eduardo)
"""
from __future__ import annotations

from collections import Counter

import customtkinter as ctk

from src.gui import tema
from src.gui.dibujo import crear_lienzo, dibujar_grafo, mensaje_en_lienzo
from src.gui.widgets import Tabla, Tarjeta, VistaBase, etiqueta_mono

RADIO_VECINDARIO = 2  # saltos alrededor de la proteína seleccionada


def _vecindario(grafo, origen: int, radio: int = RADIO_VECINDARIO) -> set[int]:
    """Nodos alcanzables desde `origen` en hasta `radio` saltos (incluido él)."""
    visitados = {origen}
    frontera = {origen}
    for _ in range(radio):
        siguiente = set()
        for u in frontera:
            for v in grafo.vecinos(u):
                if v not in visitados:
                    siguiente.add(v)
        visitados |= siguiente
        frontera = siguiente
    return visitados


def piezas_al_quitar(grafo, componentes: list[list[int]], etiqueta: dict[int, int],
                     u: int) -> int:
    """
    Número de piezas en que se divide la componente de `u` al retirarlo.

    Se calcula un DFS sobre el subgrafo inducido por los demás miembros de su
    componente; para una articulación siempre da >= 2. Complejidad O(V' + E')
    sobre esa componente.
    """
    from src.algoritmos import dfs_componentes
    miembros = componentes[etiqueta[u] - 1]
    restantes = [x for x in miembros if x != u]
    if not restantes:
        return 0
    sub = grafo.subgrafo(restantes)
    _, piezas = dfs_componentes(sub.adj)
    return len(piezas)


class VistaCriticas(VistaBase):
    TITULO = [("Qué sostiene ", False), ("la red.", True)]
    SUBTITULO = "Puntos de articulación y puentes · Hopcroft-Tarjan · O(V + E)"
    RESPONSABLE = "Eduardo"

    def construir(self) -> None:
        # Tabla a todo el ancho debajo del lienzo y el panel (como en 01).
        self.panel.grid_configure(rowspan=1, pady=(0, tema.ESPACIO))
        self.inferior.grid_configure(columnspan=2, padx=tema.MARGEN)
        self._seleccionada: int | None = None

        # ---------------- lienzo (centro): vecindario de la proteína crítica
        self.lienzo.grid_columnconfigure(0, weight=1)
        self.lienzo.grid_rowconfigure(1, weight=1)
        self.lbl_lienzo = etiqueta_mono(self.lienzo, "Vecindario de la proteína crítica",
                                        tamano=10, anchor="w")
        self.lbl_lienzo.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        self.fig, self.ax, self.canvas = crear_lienzo(self.lienzo)
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 6))
        self.lbl_simulacion = etiqueta_mono(self.lienzo, "", tamano=10, anchor="w",
                                            justify="left", wraplength=480)
        self.lbl_simulacion.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 10))

        # ---------------- panel derecho: cifras de criticidad
        panel = ctk.CTkScrollableFrame(
            self.panel, fg_color=tema.TARJETA, corner_radius=tema.RADIO,
            scrollbar_button_color=tema.TAUPE_CLARO,
            scrollbar_button_hover_color=tema.TAUPE)
        panel.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure((0, 1), weight=1, uniform="metricas")

        self.cifras = {}
        for i, (clave, titulo) in enumerate((
            ("articulaciones", "Articulaciones"), ("puentes", "Puentes"),
            ("bloques", "Comp. biconexas"), ("bloque_mayor", "Bloque más grande"),
        )):
            tarjeta = Tarjeta(panel)
            tarjeta.grid(row=i // 2, column=i % 2, sticky="nsew", padx=3, pady=3)
            etiqueta_mono(tarjeta, titulo, tamano=10, height=18).pack(anchor="w", padx=10, pady=(6, 0))
            valor = ctk.CTkLabel(
                tarjeta, text="—", font=tema.fuente_titulo(25), height=28,
                text_color=tema.VIOLETA if clave == "articulaciones" else tema.TEXTO)
            valor.pack(anchor="w", padx=10, pady=(0, 4))
            self.cifras[clave] = valor

        self.lbl_mayor = etiqueta_mono(panel, "", tamano=9, negrita=True, anchor="w",
                                       justify="left", wraplength=280)
        self.lbl_mayor.grid(row=2, column=0, columnspan=2, sticky="ew", padx=6, pady=(10, 4))

        etiqueta_mono(panel, "Simulación · retirar la proteína seleccionada",
                      tamano=10, negrita=True, anchor="w", justify="left",
                      wraplength=280).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=6, pady=(12, 4))
        self.tarjeta_sim = Tarjeta(panel, fg_color=tema.FONDO)
        self.tarjeta_sim.grid(row=4, column=0, columnspan=2, sticky="ew", padx=6, pady=(0, 6))
        etiqueta_mono(self.tarjeta_sim, "Piezas resultantes", tamano=9).pack(
            anchor="w", padx=14, pady=(10, 0))
        self.lbl_piezas = ctk.CTkLabel(self.tarjeta_sim, text="—", text_color=tema.VIOLETA,
                                       font=tema.fuente_titulo(24), anchor="w")
        self.lbl_piezas.pack(anchor="w", padx=14)
        self.lbl_piezas_detalle = etiqueta_mono(self.tarjeta_sim, "", tamano=9, anchor="w",
                                                justify="left", wraplength=260)
        self.lbl_piezas_detalle.pack(anchor="w", padx=14, pady=(0, 10))

        # ---------------- tabla inferior: ranking de articulaciones
        self.inferior.grid_columnconfigure(0, weight=1)
        self.inferior.grid_rowconfigure(1, weight=1)
        etiqueta_mono(self.inferior, "Ranking de articulaciones · por grado",
                      tamano=10, negrita=True).grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.tabla = Tabla(self.inferior, [
            ("id", "Proteína", 90, "e"), ("grado", "Grado", 80, "e"),
            ("componente", "Componente", 110, "w"),
            ("puentes", "Puentes incidentes", 150, "e"),
            ("piezas", "Piezas al quitar", 140, "e"),
        ], alto_filas=7)
        self.tabla.grid(row=1, column=0, sticky="nsew")
        self.tabla.arbol.bind("<<TreeviewSelect>>", self._seleccionar)

    # ------------------------------------------------------------ actualizar
    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        # estado.criticas = (articulaciones, puentes, bloques), calculado una
        # sola vez al cargar el dataset; es None mientras no esté implementado.
        if estado.criticas is None:
            self.mostrar_aviso(self.lienzo, self.RESPONSABLE,
                               "articulaciones_puentes() en src/algoritmos.py "
                               "(Hopcroft-Tarjan iterativo).")
            return

        g = estado.grafo
        articulaciones, puentes, bloques = estado.criticas
        mayor = set(estado.componentes[0]) if estado.componentes else set()
        ap_mayor = articulaciones & mayor
        puentes_mayor = sum(1 for p, u in puentes if p in mayor)
        bloques_mayor = sum(1 for b in bloques if b <= mayor)
        bloque_max = max((len(b) for b in bloques), default=0)

        self.cifras["articulaciones"].configure(text=str(len(articulaciones)))
        self.cifras["puentes"].configure(text=str(len(puentes)))
        self.cifras["bloques"].configure(text=str(len(bloques)))
        self.cifras["bloque_mayor"].configure(text=str(bloque_max))
        self.lbl_mayor.configure(text=(
            f"EN LA COMPONENTE MAYOR ({len(mayor)} NODOS): {len(ap_mayor)} ARTICULACIONES · "
            f"{puentes_mayor} PUENTES · {bloques_mayor} BLOQUES BICONEXOS"))

        # Caché por versión del dataset: piezas al quitar cada articulación.
        if estado.extra.get("piezas_version") != estado.version:
            estado.extra["piezas"] = {
                u: piezas_al_quitar(g, estado.componentes, estado.etiqueta, u)
                for u in articulaciones
            }
            estado.extra["piezas_version"] = estado.version
        self._piezas = estado.extra["piezas"]

        incidentes = Counter()
        for p, u in puentes:
            incidentes[p] += 1
            incidentes[u] += 1
        self._incidentes = incidentes

        filas = sorted(articulaciones, key=lambda u: (-g.grado(u), u))
        self.tabla.poner_filas([
            (u, g.grado(u), f"C{estado.etiqueta[u]}", incidentes[u], self._piezas[u])
            for u in filas
        ])
        if filas:
            item = self.tabla.arbol.get_children()[0]
            self.tabla.arbol.selection_set(item)
            self.tabla.arbol.focus(item)
        else:
            self._dibujar(None)

    # ------------------------------------------------------------ selección
    def _seleccionar(self, _evento=None) -> None:
        seleccion = self.tabla.arbol.selection()
        if self.estado is not None and seleccion:
            u = int(self.tabla.arbol.item(seleccion[0], "values")[0])
            if u != self._seleccionada:
                self._dibujar(u)

    def _dibujar(self, u: int | None) -> None:
        self._seleccionada = u
        estado = self.estado
        g = estado.grafo
        if u is None:
            mensaje_en_lienzo(self.ax, "La red no tiene puntos de articulación")
            self.lbl_simulacion.configure(text="")
            self.lbl_piezas.configure(text="—")
            self.lbl_piezas_detalle.configure(text="")
            self.canvas.draw_idle()
            return

        articulaciones, puentes, _ = estado.criticas
        vecindario = _vecindario(g, u)
        sub = g.subgrafo(vecindario)
        ap_en_vecindario = [v for v in vecindario if v in articulaciones]
        puentes_en_vecindario = [(p, v) for p, v in puentes
                                 if p in vecindario and v in vecindario]
        dibujar_grafo(self.ax, sub, resaltar_nodos=ap_en_vecindario,
                     resaltar_aristas=puentes_en_vecindario,
                     etiquetas=True if sub.num_nodos() <= 80 else ap_en_vecindario)
        self.canvas.draw_idle()

        piezas = self._piezas.get(u, 0)
        self.lbl_lienzo.configure(text=(
            f"VECINDARIO DE #{u} A {RADIO_VECINDARIO} SALTOS · {sub.num_nodos()} NODOS · "
            f"{sub.num_aristas()} ARISTAS"))
        self.lbl_simulacion.configure(text=(
            f"GRADO {g.grado(u)} · C{estado.etiqueta[u]} · "
            f"{self._incidentes[u]} PUENTES INCIDENTES"))
        self.lbl_piezas.configure(text=str(piezas))
        self.lbl_piezas_detalle.configure(text=(
            f"AL RETIRAR LA PROTEÍNA #{u}, SU COMPONENTE C{estado.etiqueta[u]} "
            f"(1 PIEZA) SE DIVIDE EN {piezas} PIEZAS."))
