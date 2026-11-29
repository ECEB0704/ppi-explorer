"""
05 · Rendimiento — "Tiempo lineal."                    (responsable: Eduardo)
"""
from __future__ import annotations

import os
import threading

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src import experimentos
from src.gui import tema
from src.gui.widgets import (Tabla, boton_principal, boton_secundario, campo,
                             etiqueta_mono, responsable_de, VistaBase)

SERIES = [
    ("dfs_ms", "DFS", tema.TAUPE),
    ("bfs_ms", "BFS", tema.TAUPE_CLARO),
    ("tarjan_ms", "Hopcroft-Tarjan", tema.VIOLETA),
    ("ufds_ms", "UFDS", "#C9A227"),
]


def r_cuadrado(xs: list[float], ys: list[float]) -> float:
    """
    Coeficiente de determinación de la recta de mínimos cuadrados y = a·x + b,
    sin librerías externas. Devuelve 0.0 si no hay varianza en xs.
    """
    n = len(xs)
    if n < 2:
        return 0.0
    media_x = sum(xs) / n
    media_y = sum(ys) / n
    sxx = sum((x - media_x) ** 2 for x in xs)
    if sxx == 0:
        return 0.0
    sxy = sum((x - media_x) * (y - media_y) for x, y in zip(xs, ys))
    pendiente = sxy / sxx
    intercepto = media_y - pendiente * media_x
    sc_total = sum((y - media_y) ** 2 for y in ys)
    if sc_total == 0:
        return 1.0
    sc_residual = sum((y - (pendiente * x + intercepto)) ** 2 for x, y in zip(xs, ys))
    return 1 - sc_residual / sc_total


class VistaRendimiento(VistaBase):
    TITULO = [("Tiempo ", False), ("lineal.", True)]
    SUBTITULO = "Mediana de 30 repeticiones · subgrafos inducidos · semilla 42"
    RESPONSABLE = "Eduardo"

    def construir(self) -> None:
        self.filas: list[dict] = []
        self._ejecutando = False

        # ---------------- lienzo (centro): tiempo vs. |V| + |E|
        self.lienzo.grid_columnconfigure(0, weight=1)
        self.lienzo.grid_rowconfigure(1, weight=1)
        self.lbl_lienzo = etiqueta_mono(self.lienzo, "Tiempo vs. tamaño del subgrafo",
                                        tamano=10, anchor="w")
        self.lbl_lienzo.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        self.fig = Figure(figsize=(6, 4), dpi=100, facecolor=tema.TARJETA)
        self.ax = self.fig.add_axes((0.11, 0.12, 0.86, 0.82))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.lienzo)
        self.canvas.get_tk_widget().configure(bg=tema.TARJETA, highlightthickness=0, bd=0)
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self._graficar_vacio()

        # ---------------- panel derecho: parámetros + R²
        p = self.panel
        relleno = {"padx": 20}
        etiqueta_mono(p, "Parámetros del experimento", tamano=10, negrita=True).pack(
            anchor="w", pady=(20, 10), **relleno)
        etiqueta_mono(p, "Repeticiones por medición", tamano=10).pack(anchor="w", pady=(0, 4), **relleno)
        self.ent_repeticiones = campo(p, "30")
        self.ent_repeticiones.insert(0, "30")
        self.ent_repeticiones.pack(fill="x", **relleno)
        etiqueta_mono(p, "Semilla", tamano=10).pack(anchor="w", pady=(10, 4), **relleno)
        self.ent_semilla = campo(p, "42")
        self.ent_semilla.insert(0, "42")
        self.ent_semilla.pack(fill="x", **relleno)
        etiqueta_mono(p, "Tamaños (separados por coma)", tamano=10).pack(anchor="w", pady=(10, 4), **relleno)
        self.ent_tamanos = campo(p, "250,500,...")
        self.ent_tamanos.insert(0, ",".join(map(str, experimentos.TAMANOS_POR_DEFECTO)))
        self.ent_tamanos.pack(fill="x", **relleno)

        self.btn_ejecutar = boton_principal(p, "Ejecutar experimento", self.ejecutar)
        self.btn_ejecutar.pack(fill="x", pady=(16, 6), **relleno)
        self.lbl_estado = etiqueta_mono(p, "", tamano=10, anchor="w", justify="left",
                                        wraplength=tema.ANCHO_PANEL - 44)
        self.lbl_estado.pack(fill="x", **relleno)

        etiqueta_mono(p, "R² (ajuste lineal vs. |V| + |E|)", tamano=10, negrita=True).pack(
            anchor="w", pady=(18, 6), **relleno)
        self.lbl_r2 = {}
        for clave, nombre, color in SERIES:
            fila = ctk.CTkFrame(p, fg_color="transparent")
            fila.pack(fill="x", pady=2, **relleno)
            etiqueta_mono(fila, nombre, tamano=10, color=tema.TEXTO).pack(side="left")
            lbl = etiqueta_mono(fila, "—", tamano=10, color=tema.VIOLETA)
            lbl.pack(side="right")
            self.lbl_r2[clave] = lbl

        # ---------------- tabla inferior: resultados numéricos
        self.inferior.grid_columnconfigure(0, weight=1)
        self.inferior.grid_rowconfigure(1, weight=1)
        fila_titulo = ctk.CTkFrame(self.inferior, fg_color="transparent")
        fila_titulo.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        etiqueta_mono(fila_titulo, "Tiempos medidos (ms)", tamano=10, negrita=True).pack(side="left")
        self.btn_exportar = boton_secundario(fila_titulo, "Exportar tiempos (.csv)", self.exportar)
        self.btn_exportar.pack(side="right")
        self.btn_exportar.configure(state="disabled")
        self.tabla = Tabla(self.inferior, [
            ("n", "N", 70, "e"), ("m", "M", 70, "e"),
            ("dfs_ms", "DFS (ms)", 90, "e"), ("bfs_ms", "BFS (ms)", 90, "e"),
            ("tarjan_ms", "Tarjan (ms)", 100, "e"), ("ufds_ms", "UFDS (ms)", 90, "e"),
        ], alto_filas=7)
        self.tabla.grid(row=1, column=0, sticky="nsew")

    # ------------------------------------------------------------ dibujo
    def _graficar_vacio(self) -> None:
        ax = self.ax
        ax.clear()
        ax.set_facecolor(tema.TARJETA)
        ax.text(0.5, 0.5, "EJECUTE EL EXPERIMENTO PARA VER LA GRÁFICA", ha="center",
                va="center", color=tema.TAUPE, fontsize=11,
                family=tema.familia_mono_matplotlib(), transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        for borde in ax.spines.values():
            borde.set_visible(False)
        self.canvas.draw_idle()

    def _graficar(self, filas: list[dict]) -> dict[str, float]:
        ax = self.ax
        ax.clear()
        ax.set_facecolor(tema.TARJETA)
        xs = [fila["n"] + fila["m"] for fila in filas]
        r2 = {}
        for clave, nombre, color in SERIES:
            ys = [fila[clave] for fila in filas]
            ancho = 2.4 if clave == "tarjan_ms" else 1.3
            ax.plot(xs, ys, marker="o", markersize=4, linewidth=ancho,
                    color=color, label=nombre)
            r2[clave] = r_cuadrado(xs, ys)
        ax.set_xlabel("|V| + |E| del subgrafo", color=tema.TEXTO,
                      family=tema.familia_mono_matplotlib(), fontsize=11)
        ax.set_ylabel("Tiempo (ms, mediana de repeticiones)", color=tema.TEXTO,
                      family=tema.familia_mono_matplotlib(), fontsize=11)
        ax.tick_params(colors=tema.TAUPE, labelsize=8)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_color(tema.TAUPE_CLARO)
        ax.legend(frameon=False, fontsize=10, labelcolor=tema.TEXTO, loc="upper left")
        self.canvas.draw_idle()
        return r2

    # ------------------------------------------------------------ parámetros
    def _leer_parametros(self) -> tuple[int, int, list[int]]:
        repeticiones = int(self.ent_repeticiones.get().strip() or "30")
        semilla = int(self.ent_semilla.get().strip() or "42")
        texto = self.ent_tamanos.get().strip()
        tamanos = [int(t) for t in texto.split(",") if t.strip()] if texto else None
        if repeticiones <= 0:
            raise ValueError("Las repeticiones deben ser un entero positivo.")
        if not tamanos:
            raise ValueError("Ingrese al menos un tamaño.")
        return repeticiones, semilla, tamanos

    # ------------------------------------------------------------ acción
    def ejecutar(self) -> None:
        if self.estado is None or self._ejecutando:
            return
        try:
            repeticiones, semilla, tamanos = self._leer_parametros()
        except ValueError as error:
            self.lbl_estado.configure(text=str(error), text_color=tema.ERROR)
            return

        self._ejecutando = True
        self.btn_ejecutar.configure(state="disabled")
        self.lbl_estado.configure(
            text=f"EJECUTANDO · {len(tamanos)} TAMAÑOS · {repeticiones} REPETICIONES…",
            text_color=tema.TAUPE)
        grafo = self.estado.grafo

        def trabajo() -> None:
            try:
                filas = experimentos.correr_experimento(
                    grafo, tamanos, semilla, repeticiones)
            except NotImplementedError as error:
                self.after(0, self._al_fallar, error)
                return
            except Exception as error:  # parámetros inválidos, etc.
                self.after(0, self._al_fallar, error)
                return
            self.after(0, self._al_terminar, filas)

        threading.Thread(target=trabajo, daemon=True).start()

    def _al_fallar(self, error: Exception) -> None:
        self._ejecutando = False
        self.btn_ejecutar.configure(state="normal")
        if isinstance(error, NotImplementedError):
            self.lbl_estado.configure(
                text=f"PENDIENTE: {responsable_de(error)} · correr_experimento()",
                text_color=tema.ERROR)
        else:
            self.lbl_estado.configure(text=f"ERROR: {error}", text_color=tema.ERROR)

    def _al_terminar(self, filas: list[dict]) -> None:
        self._ejecutando = False
        self.btn_ejecutar.configure(state="normal")
        self.filas = filas
        self.lbl_estado.configure(
            text=f"LISTO · {len(filas)} TAMAÑOS MEDIDOS", text_color=tema.TAUPE)
        r2 = self._graficar(filas)
        for clave, _, _ in SERIES:
            self.lbl_r2[clave].configure(text=f"{r2[clave]:.4f}")
        self.btn_exportar.configure(state="normal")
        self.tabla.poner_filas([
            (f["n"], f["m"], f"{f['dfs_ms']:.3f}", f"{f['bfs_ms']:.3f}",
             f"{f['tarjan_ms']:.3f}", f"{f['ufds_ms']:.3f}")
            for f in filas
        ])
        self._guardar_figura()

    # ------------------------------------------------------------ exportar
    def _guardar_figura(self) -> None:
        carpeta = self.app.carpeta_resultados
        try:
            os.makedirs(carpeta, exist_ok=True)
            self.fig.savefig(os.path.join(carpeta, "fig_rendimiento.png"),
                             dpi=200, facecolor=tema.TARJETA)
        except OSError:
            pass  # la gráfica sigue visible aunque no se pueda guardar

    def exportar(self) -> None:
        if not self.filas:
            return
        carpeta = self.app.carpeta_resultados
        ruta = os.path.join(carpeta, "tiempos.csv")
        try:
            os.makedirs(carpeta, exist_ok=True)
            experimentos.exportar_csv(self.filas, ruta)
        except OSError as error:
            self.lbl_estado.configure(text=f"ERROR AL GUARDAR: {error}", text_color=tema.ERROR)
            return
        self.lbl_estado.configure(text="GUARDADO EN resultados/tiempos.csv", text_color=tema.TAUPE)
