"""01 · Resumen de la red — «La red, completa.» (Leonardo)."""
from __future__ import annotations

from collections import Counter

import customtkinter as ctk

from src.gui import tema
from src.gui.dibujo import crear_lienzo, dibujar_grafo, mensaje_en_lienzo
from src.gui.widgets import Tabla, Tarjeta, VistaBase, etiqueta_mono


class VistaResumen(VistaBase):
    TITULO = [("La red, ", False), ("completa.", True)]
    SUBTITULO = "Topología global · componentes conexas · listas de adyacencia"
    RESPONSABLE = "Leonardo"

    def construir(self) -> None:
        # La tabla ocupa todo el ancho, como en la pantalla 01 de Figma.
        self.panel.grid_configure(rowspan=1, pady=(0, tema.ESPACIO))
        self.inferior.grid_configure(columnspan=2, padx=tema.MARGEN)
        self.lienzo.grid_columnconfigure(0, weight=1)
        self.lienzo.grid_rowconfigure(1, weight=1)
        self.lbl_lienzo = etiqueta_mono(self.lienzo, "Red completa", tamano=10)
        self.lbl_lienzo.grid(row=0, column=0, sticky="w", padx=16, pady=(10, 0))
        self.fig, self.ax, self.canvas = crear_lienzo(self.lienzo)
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=8)
        self.lbl_foco = etiqueta_mono(self.lienzo, "", tamano=10, anchor="w",
                                      justify="left", wraplength=420)
        self.lbl_foco.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 6))
        self.lbl_limpieza = etiqueta_mono(self.lienzo, "", tamano=9, anchor="w",
                                          justify="left", wraplength=420)
        self.lbl_limpieza.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 10))

        # El panel se puede desplazar también en la altura mínima de la app.
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(0, weight=1)
        panel = ctk.CTkScrollableFrame(
            self.panel, fg_color=tema.TARJETA, corner_radius=tema.RADIO,
            scrollbar_button_color=tema.TAUPE_CLARO,
            scrollbar_button_hover_color=tema.TAUPE)
        panel.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        panel.grid_columnconfigure((0, 1), weight=1, uniform="metricas")
        self.metricas = {}
        for i, (clave, titulo) in enumerate((
            ("nodos", "Nodos"), ("aristas", "Aristas"),
            ("grado_medio", "Grado medio"), ("densidad", "Densidad"),
            ("grado_maximo", "Grado máximo"), ("aislados", "Aislados"),
        )):
            tarjeta = Tarjeta(panel)
            tarjeta.grid(row=i // 2, column=i % 2, sticky="nsew", padx=3, pady=3)
            etiqueta_mono(tarjeta, titulo, tamano=10, height=18).pack(anchor="w", padx=10, pady=(6, 0))
            valor = ctk.CTkLabel(
                tarjeta, text="—", font=tema.fuente_titulo(25), height=28,
                text_color=tema.VIOLETA if clave == "nodos" else tema.TEXTO)
            valor.pack(anchor="w", padx=10, pady=(0, 4))
            self.metricas[clave] = valor

        self.lbl_componentes = etiqueta_mono(panel, "Componentes por tamaño",
                                              tamano=10, negrita=True, height=18)
        self.lbl_componentes.grid(row=3, column=0, columnspan=2, sticky="w", padx=6, pady=(12, 4))
        self.barras = []
        for i, titulo in enumerate(("Mayor componente", "Resto: 7 o más nodos",
                                    "Resto: 2 a 6 nodos", "Resto: aislados")):
            marco = ctk.CTkFrame(panel, fg_color="transparent")
            marco.grid(row=4 + i, column=0, columnspan=2, sticky="ew", padx=6, pady=3)
            etiqueta_mono(marco, titulo, tamano=9, height=14).pack(anchor="w")
            detalle = etiqueta_mono(marco, "—", tamano=9, color=tema.TEXTO, height=14)
            detalle.pack(anchor="w")
            barra = ctk.CTkProgressBar(
                marco, height=7, corner_radius=2, fg_color=tema.FONDO,
                progress_color=tema.VIOLETA if i == 0 else tema.TAUPE)
            barra.set(0)
            barra.pack(fill="x", pady=(2, 4))
            self.barras.append((detalle, barra))

        self.inferior.grid_columnconfigure(0, weight=1)
        self.inferior.grid_rowconfigure(1, weight=1)
        etiqueta_mono(self.inferior, "Proteínas destacadas · 10 mayores grados",
                      tamano=10, negrita=True).grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.tabla = Tabla(self.inferior, [
            ("id", "ID", 70, "e"), ("grado", "Grado", 80, "e"),
            ("componente", "Componente", 110, "w"),
            ("tamano", "Tamaño comp.", 120, "e"),
            ("articulacion", "¿Articulación?", 150, "center"),
        ], alto_filas=5)
        self.tabla.grid(row=1, column=0, sticky="nsew")
        self.tabla.arbol.bind("<<TreeviewSelect>>", self._seleccionar_proteina)
        self.lbl_distribucion = etiqueta_mono(self.inferior, "", tamano=9, anchor="w",
                                              justify="left", wraplength=800)
        self.lbl_distribucion.grid(row=2, column=0, sticky="ew", pady=(5, 0))

    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        g = estado.grafo
        resumen = g.resumen()
        aislados = sum(g.grado(u) == 0 for u in g.nodos)
        valores = {**resumen, "aislados": aislados}
        valores["grado_medio"] = f"{resumen['grado_medio']:.3f}"
        valores["densidad"] = f"{100 * resumen['densidad']:.3f} %"
        for clave, lbl in self.metricas.items():
            lbl.configure(text=str(valores[clave]))
        self.lbl_lienzo.configure(text=f"RED COMPLETA · {g.num_nodos()} NODOS · {g.num_aristas()} ARISTAS")
        self.lbl_limpieza.configure(text=(
            f"LIMPIEZA: {estado.n_registros} REGISTROS · {estado.n_lazos} LAZOS RETIRADOS\n"
            f"{estado.n_duplicados} DUPLICADOS · Σ GRADOS = {sum(map(g.grado, g.nodos))} = 2·E"))

        componentes = estado.componentes
        # Los grupos son disjuntos incluso para un dataset formado por aislados.
        grupos = [componentes[:1],
                  [c for c in componentes[1:] if len(c) >= 7],
                  [c for c in componentes[1:] if 2 <= len(c) <= 6],
                  [c for c in componentes[1:] if len(c) == 1]]
        self.lbl_componentes.configure(text=f"COMPONENTES POR TAMAÑO · {len(componentes)}")
        for grupo, (lbl, barra) in zip(grupos, self.barras):
            total = sum(map(len, grupo))
            fraccion = total / g.num_nodos() if g.num_nodos() else 0
            lbl.configure(text=f"{len(grupo)} COMP. · {total} NODOS · {fraccion:.2%}")
            barra.set(fraccion)

        destacados = sorted(g.nodos, key=lambda u: (-g.grado(u), u))[:10]
        self.tabla.poner_filas([
            (u, g.grado(u), f"C{estado.etiqueta[u]}", len(estado.componente_de(u)),
             "PENDIENTE" if estado.criticas is None else
             ("SÍ" if u in estado.criticas[0] else "NO"))
            for u in destacados
        ])
        distribucion = Counter(map(g.grado, g.nodos))
        self.lbl_distribucion.configure(text=(
            f"{len(destacados)} DE {g.num_nodos()} PROTEÍNAS · "
            f"{len(distribucion)} GRADOS DISTINTOS · "
            f"GRADO 0: {aislados} · GRADO 1: {distribucion[1]} · "
            "ARTICULACIONES: " + ("MÓDULO PENDIENTE" if estado.criticas is None else "CALCULADAS")))
        self._dibujar(destacados[:1])

    def _seleccionar_proteina(self, _evento=None) -> None:
        seleccion = self.tabla.arbol.selection()
        if self.estado is not None and seleccion:
            u = int(self.tabla.arbol.item(seleccion[0], "values")[0])
            self._dibujar([u])

    def _dibujar(self, foco: list[int]) -> None:
        g = self.estado.grafo
        if not g.nodos:
            mensaje_en_lienzo(self.ax, "La red no contiene proteínas")
            self.lbl_foco.configure(text="SIN DATOS")
        else:
            dibujar_grafo(self.ax, g, resaltar_nodos=foco, etiquetas=foco)
            u = foco[0]
            self.lbl_foco.configure(text=(
                f"FOCO: #{u} · GRADO {g.grado(u)} · C{self.estado.etiqueta[u]}\n"
                "SELECCIONE UNA PROTEÍNA EN LA TABLA PARA RESALTARLA"))
        self.canvas.draw_idle()
