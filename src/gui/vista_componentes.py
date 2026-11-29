"""02 · Componentes — exploración y validación DFS/UFDS (Leonardo)."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import customtkinter as ctk

from src.algoritmos import ufds_componentes
from src.gui import tema
from src.gui.dibujo import crear_lienzo, dibujar_grafo, mensaje_en_lienzo
from src.gui.widgets import Tabla, VistaBase, boton_secundario, campo, etiqueta_mono


def coinciden_particiones(componentes: list[list[int]], representantes: dict[int, int]) -> bool:
    """Compara todos los miembros; no depende de las etiquetas elegidas por UFDS."""
    grupos = defaultdict(set)
    for u, raiz in representantes.items():
        grupos[raiz].add(u)
    return {frozenset(c) for c in componentes} == {frozenset(c) for c in grupos.values()}


def exportar_componente(ruta, cid: int, miembros: list[int], grafo) -> None:
    """CSV de todos los miembros seleccionados, incluso si son aislados."""
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["componente", "proteina", "grado"])
        escritor.writerows((cid, u, grafo.grado(u)) for u in miembros)


class VistaComponentes(VistaBase):
    TITULO = [("Componentes", True), (" conexas.", False)]
    SUBTITULO = "Calculadas con DFS iterativo · recorrido O(V + E) · validación con UFDS"
    RESPONSABLE = "Leonardo"

    def construir(self) -> None:
        self.componente_seleccionada: int | None = None
        self._filas = []
        # Pantalla 02: índice a la izquierda, dibujo a la derecha, miembros debajo.
        self.grid_columnconfigure(0, weight=0, minsize=500)
        self.grid_columnconfigure(1, weight=1, minsize=0)
        self.grid_rowconfigure(1, weight=3)
        self.grid_rowconfigure(2, weight=1)
        self.panel.grid_configure(row=1, column=0, rowspan=1,
                                  padx=(tema.MARGEN, tema.ESPACIO), pady=(0, tema.ESPACIO))
        self.lienzo.grid_configure(row=1, column=1, padx=(0, tema.MARGEN))
        self.inferior.grid_configure(columnspan=2, padx=tema.MARGEN)
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(3, weight=1)
        etiqueta_mono(self.panel, "Índice · tamaño mínimo de componente", tamano=10, negrita=True).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 4))
        self.filtro = campo(self.panel, "Tamaño mínimo (nodos)")
        self.filtro.grid(row=1, column=0, sticky="ew", padx=14)
        self.filtro.bind("<KeyRelease>", self._filtrar)
        self.lbl_filtro = etiqueta_mono(self.panel, "", tamano=9, anchor="w")
        self.lbl_filtro.grid(row=2, column=0, sticky="ew", padx=14)
        self.tabla = Tabla(self.panel, [
            ("id", "ID", 55, "w"), ("tamano", "Nodos", 75, "e"),
            ("aristas", "Aristas", 90, "e"), ("porcentaje", "% red", 80, "e"),
            ("maximo", "Gr. máx.", 100, "e"),
        ], alto_filas=8)
        self.tabla.grid(row=3, column=0, sticky="nsew", padx=6, pady=(0, 6))
        self.tabla.arbol.bind("<<TreeviewSelect>>", self._seleccionar)
        self.lbl_totales = etiqueta_mono(self.panel, "", tamano=10, anchor="w",
                                         justify="left", wraplength=350)
        self.lbl_totales.grid(row=4, column=0, sticky="ew", padx=14, pady=4)
        self.lbl_validacion = etiqueta_mono(self.panel, "", tamano=10, negrita=True,
                                            anchor="w", justify="left", wraplength=350)
        self.lbl_validacion.grid(row=5, column=0, sticky="ew", padx=14, pady=(0, 12))

        self.lienzo.grid_columnconfigure(0, weight=1)
        self.lienzo.grid_rowconfigure(2, weight=1)
        self.lbl_lienzo = etiqueta_mono(self.lienzo, "Componente seleccionada", tamano=10,
                                        anchor="w", justify="left", wraplength=440)
        self.lbl_lienzo.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 0))
        self.lbl_metricas = etiqueta_mono(self.lienzo, "", tamano=10, anchor="w",
                                          justify="left", wraplength=440)
        self.lbl_metricas.grid(row=1, column=0, sticky="ew", padx=14, pady=4)
        self.fig, self.ax, self.canvas = crear_lienzo(self.lienzo)
        self.canvas.get_tk_widget().grid(row=2, column=0, sticky="nsew", padx=8, pady=(0, 8))

        self.inferior.grid_columnconfigure(0, weight=1)
        self.inferior.grid_columnconfigure(1, weight=0)
        self.inferior.grid_rowconfigure(1, weight=1)
        self.lbl_miembros = etiqueta_mono(self.inferior, "Proteínas identificadas", tamano=10,
                                          negrita=True)
        self.lbl_miembros.grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.miembros = ctk.CTkTextbox(
            self.inferior, height=90, fg_color=tema.TARJETA, text_color=tema.TEXTO,
            border_width=tema.BORDE_ANCHO, border_color=tema.BORDE,
            corner_radius=tema.RADIO, font=tema.fuente_mono(12), wrap="word",
            scrollbar_button_color=tema.TAUPE_CLARO, scrollbar_button_hover_color=tema.TAUPE)
        self.miembros.grid(row=1, column=0, sticky="nsew", padx=(0, tema.ESPACIO))
        self.miembros.configure(state="disabled")
        self.btn_exportar = boton_secundario(self.inferior, "Exportar CSV", self.exportar)
        self.btn_exportar.grid(row=1, column=1, sticky="n")
        self.btn_exportar.configure(state="disabled")
        self.lbl_export = etiqueta_mono(self.inferior, "", tamano=10, anchor="w",
                                         justify="left", wraplength=700)
        self.lbl_export.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        g = estado.grafo
        componentes = estado.componentes
        n = g.num_nodos()
        self.poner_titulo([(str(len(componentes)), True), (" componentes.", False)])
        rep = ufds_componentes(g.nodos, g.aristas())
        coinciden = coinciden_particiones(componentes, rep)
        self.lbl_validacion.configure(
            text=(f"DFS = UFDS · COINCIDEN ✓\n{len(componentes)} CONJUNTOS · {n} NODOS VERIFICADOS"
                  if coinciden else "DFS ≠ UFDS · LAS PARTICIONES NO COINCIDEN"),
            text_color=tema.VIOLETA if coinciden else tema.ERROR)
        mayor = len(componentes[0]) if componentes else 0
        self.lbl_totales.configure(text=(
            f"MAYOR: {mayor} NODOS ({100 * mayor / n if n else 0:.2f} %)\n"
            f"AISLADOS: {sum(len(c) == 1 for c in componentes)}"))
        self._filas = [
            (f"C{cid}", len(c), sum(g.grado(u) for u in c) // 2,
             f"{100 * len(c) / n:.2f}", max(map(g.grado, c), default=0))
            for cid, c in enumerate(componentes, 1)
        ]
        self.filtro.delete(0, "end")
        self.componente_seleccionada = None
        self._filtrar()

    def _filtrar(self, _evento=None) -> None:
        if self.estado is None:
            return
        texto = self.filtro.get().strip()
        try:
            minimo = int(texto) if texto else 0
            if minimo < 0:
                raise ValueError
        except ValueError:
            self.lbl_filtro.configure(text="INGRESE UN ENTERO NO NEGATIVO", text_color=tema.ERROR)
            return
        filas = [fila for fila in self._filas if fila[1] >= minimo]
        anterior = self.componente_seleccionada
        self.tabla.poner_filas(filas)
        self.lbl_filtro.configure(text=f"{len(filas)} DE {len(self._filas)} COMPONENTES", text_color=tema.TAUPE)
        if not filas:
            self._mostrar_componente(None)
            return
        indice = next((i for i, f in enumerate(filas) if f[0] == f"C{anterior}"), 0)
        item = self.tabla.arbol.get_children()[indice]
        self.tabla.arbol.selection_set(item)
        self.tabla.arbol.focus(item)
        self.tabla.arbol.see(item)
        self._seleccionar()

    def _seleccionar(self, _evento=None) -> None:
        seleccion = self.tabla.arbol.selection()
        if self.estado is not None and seleccion:
            cid = int(self.tabla.arbol.item(seleccion[0], "values")[0][1:])
            if cid != self.componente_seleccionada:
                self._mostrar_componente(cid)

    def _mostrar_componente(self, cid: int | None) -> None:
        self.componente_seleccionada = cid
        self.lbl_export.configure(text="", text_color=tema.TAUPE)
        self.btn_exportar.configure(state="normal" if cid is not None else "disabled")
        miembros = self.estado.componentes[cid - 1] if cid is not None else []
        self.miembros.configure(state="normal")
        self.miembros.delete("1.0", "end")
        self.miembros.insert("1.0", ", ".join(map(str, miembros)) if miembros else "Sin miembros seleccionados.")
        self.miembros.configure(state="disabled")
        self.miembros.yview_moveto(0)
        self.lbl_miembros.configure(text=f"PROTEÍNAS IDENTIFICADAS · {len(miembros)} MIEMBROS")
        if cid is None:
            self.lbl_lienzo.configure(text="SIN COMPONENTE SELECCIONADA")
            self.lbl_metricas.configure(text="")
            mensaje_en_lienzo(self.ax, "No hay componentes que mostrar")
        else:
            sub = self.estado.grafo.subgrafo(miembros)
            n, m = sub.num_nodos(), sub.num_aristas()
            hub = min(miembros, key=lambda u: (-sub.grado(u), u))
            self.lbl_lienzo.configure(text=f"SUBGRAFO C{cid} · {n} NODOS · {m} ARISTAS")
            topologia = "AISLADO" if n == 1 else ("ÁRBOL" if m == n - 1 else "CON CICLOS")
            self.lbl_metricas.configure(text=(
                f"GRADO MEDIO {2 * m / n:.2f} · {topologia}\n"
                f"MAYOR GRADO: #{hub} ({sub.grado(hub)})"))
            dibujar_grafo(self.ax, sub, resaltar_nodos=[hub],
                          etiquetas=True if n <= 60 else [hub])
        self.canvas.draw_idle()

    def exportar(self) -> None:
        cid = self.componente_seleccionada
        if self.estado is None or cid is None:
            return
        ruta = Path(self.app.carpeta_resultados) / f"componente_{cid}.csv"
        try:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            exportar_componente(ruta, cid, self.estado.componentes[cid - 1], self.estado.grafo)
        except OSError as error:
            self.lbl_export.configure(text=f"ERROR AL GUARDAR: {error}", text_color=tema.ERROR)
            return
        self.lbl_export.configure(text=f"GUARDADO EN resultados/{ruta.name}", text_color=tema.TAUPE)
