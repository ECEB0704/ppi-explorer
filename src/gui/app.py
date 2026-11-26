"""
Ventana principal: barra superior, menú lateral, navegación entre vistas y
carga del dataset (una sola vez al iniciar o al elegir otra carpeta).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src import algoritmos
from src.carga import leer_aristas, leer_nodos, limpiar
from src.grafo import Grafo
from src.gui import tema
from src.gui.vista_componentes import VistaComponentes
from src.gui.vista_conectividad import VistaConectividad
from src.gui.vista_criticas import VistaCriticas
from src.gui.vista_rendimiento import VistaRendimiento
from src.gui.vista_resumen import VistaResumen
from src.gui.widgets import boton_secundario, etiqueta_mono

RAIZ_PROYECTO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARPETA_DATOS = os.path.join(RAIZ_PROYECTO, "data")
CARPETA_RESULTADOS = os.path.join(RAIZ_PROYECTO, "resultados")


# ====================================================================== estado
@dataclass
class EstadoRed:
    """Estado compartido por todas las vistas (se calcula una sola vez)."""
    carpeta: str
    grafo: Grafo
    etiqueta: dict[int, int]            # nodo -> id de componente (desde 1)
    componentes: list[list[int]]        # de mayor a menor
    n_registros: int                    # filas originales de edges.csv
    n_lazos: int
    n_duplicados: int
    # (articulaciones, puentes, bloques) o None si aún no está implementado
    criticas: tuple | None = None
    version: int = 0
    extra: dict = field(default_factory=dict)   # caché libre para las vistas

    def componente_de(self, u: int) -> list[int]:
        return self.componentes[self.etiqueta[u] - 1]


def cargar_estado(carpeta: str, version: int = 0) -> EstadoRed:
    """Lee edges.csv y nodes.csv de `carpeta`, limpia, construye el grafo y precalcula."""
    ruta_aristas = os.path.join(carpeta, "edges.csv")
    ruta_nodos = os.path.join(carpeta, "nodes.csv")
    for ruta in (ruta_aristas, ruta_nodos):
        if not os.path.isfile(ruta):
            raise FileNotFoundError(f"No se encontró {os.path.basename(ruta)} en {carpeta}")
    crudas = leer_aristas(ruta_aristas)
    nodos, pos = leer_nodos(ruta_nodos)
    aristas, n_lazos, n_dup = limpiar(crudas, nodos)
    grafo = Grafo(nodos, aristas, pos)
    etiqueta, componentes = algoritmos.dfs_componentes(grafo.adj)
    try:
        criticas = algoritmos.articulaciones_puentes(grafo.adj, grafo.nodos)
    except NotImplementedError:
        criticas = None
    return EstadoRed(carpeta, grafo, etiqueta, componentes, len(crudas),
                     n_lazos, n_dup, criticas, version)


# ====================================================================== app
OPCIONES_MENU = [
    ("resumen", "01", "Resumen de la red", VistaResumen),
    ("componentes", "02", "Componentes", VistaComponentes),
    ("conectividad", "03", "Conectividad", VistaConectividad),
    ("criticas", "04", "Proteínas críticas", VistaCriticas),
    ("rendimiento", "05", "Rendimiento", VistaRendimiento),
]


class App(ctk.CTk):
    def __init__(self, vista_inicial: str = "conectividad"):
        ctk.set_appearance_mode("light")
        tema.cargar_archivos_fuente()
        super().__init__(fg_color=tema.FONDO)
        tema.inicializar_fuentes(self)

        self.title("Explorador de redes PPI – S. cerevisiae")
        self.geometry("1440x900")
        self.minsize(1180, 740)
        self.carpeta_resultados = CARPETA_RESULTADOS

        self.estado: EstadoRed | None = None
        self.vistas: dict[str, ctk.CTkFrame] = {}
        self.botones_menu: dict[str, ctk.CTkButton] = {}
        self.vista_actual: str | None = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._crear_barra_superior()
        self._crear_menu()
        self.contenido = ctk.CTkFrame(self, fg_color=tema.FONDO, corner_radius=0)
        self.contenido.grid(row=1, column=1, sticky="nsew")
        self.contenido.grid_columnconfigure(0, weight=1)
        self.contenido.grid_rowconfigure(0, weight=1)

        for clave, _, _, clase in OPCIONES_MENU:
            self.vistas[clave] = clase(self.contenido, self)

        self.cargar_carpeta(CARPETA_DATOS, inicial=True)
        self.mostrar(vista_inicial)

    # ------------------------------------------------------------ barra
    def _crear_barra_superior(self) -> None:
        barra = ctk.CTkFrame(self, fg_color=tema.TARJETA, corner_radius=0,
                             height=tema.ALTO_BARRA)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew")
        barra.grid_propagate(False)
        barra.grid_columnconfigure(1, weight=1)
        barra.grid_rowconfigure(0, weight=1)

        izq = ctk.CTkFrame(barra, fg_color="transparent")
        izq.grid(row=0, column=0, sticky="w", padx=tema.MARGEN)
        ctk.CTkFrame(izq, width=12, height=12, corner_radius=6,
                     fg_color=tema.VIOLETA).pack(side="left", padx=(0, 10))
        etiqueta_mono(izq, "Explorador de redes PPI – S. cerevisiae",
                      color=tema.TEXTO, tamano=13, negrita=True).pack(side="left")

        self.marco_stats = ctk.CTkFrame(barra, fg_color="transparent")
        self.marco_stats.grid(row=0, column=2, sticky="e", padx=tema.MARGEN)
        self.lbl_stats: dict[str, ctk.CTkLabel] = {}
        for i, clave in enumerate(("nodos", "aristas", "componentes", "articulaciones")):
            if i:
                etiqueta_mono(self.marco_stats, "·", tamano=12).pack(side="left", padx=8)
            etiqueta_mono(self.marco_stats, clave, tamano=11).pack(side="left", padx=(0, 6))
            lbl = etiqueta_mono(self.marco_stats, "—", color=tema.TEXTO, tamano=12, negrita=True)
            lbl.pack(side="left")
            self.lbl_stats[clave] = lbl

        # borde inferior de 1 px
        ctk.CTkFrame(self, height=1, fg_color=tema.BORDE, corner_radius=0).grid(
            row=0, column=0, columnspan=2, sticky="sew")

    def _actualizar_barra(self) -> None:
        e = self.estado
        if e is None:
            for lbl in self.lbl_stats.values():
                lbl.configure(text="—")
            return
        self.lbl_stats["nodos"].configure(text=str(e.grafo.num_nodos()))
        self.lbl_stats["aristas"].configure(text=str(e.grafo.num_aristas()))
        self.lbl_stats["componentes"].configure(text=str(len(e.componentes)))
        self.lbl_stats["articulaciones"].configure(
            text=str(len(e.criticas[0])) if e.criticas is not None else "—")

    # ------------------------------------------------------------ menú
    def _crear_menu(self) -> None:
        menu = ctk.CTkFrame(self, fg_color=tema.TARJETA, corner_radius=0,
                            width=tema.ANCHO_MENU)
        menu.grid(row=1, column=0, sticky="nsw")
        menu.grid_propagate(False)
        menu.pack_propagate(False)
        ctk.CTkFrame(self, width=1, fg_color=tema.BORDE, corner_radius=0).grid(
            row=1, column=0, sticky="nse")

        etiqueta_mono(menu, "Navegación red", tamano=11, negrita=True).pack(
            anchor="w", padx=24, pady=(26, 14))
        for clave, numero, texto, _ in OPCIONES_MENU:
            boton = ctk.CTkButton(
                menu, text=f"{numero}    {texto}", anchor="w", height=42,
                corner_radius=21, fg_color="transparent", hover_color=tema.FONDO,
                text_color=tema.TAUPE, font=tema.fuente_texto(14),
                command=lambda c=clave: self.mostrar(c))
            boton.pack(fill="x", padx=14, pady=3)
            self.botones_menu[clave] = boton

        abajo = ctk.CTkFrame(menu, fg_color="transparent")
        abajo.pack(side="bottom", fill="x", padx=14, pady=20)
        self.lbl_carpeta = etiqueta_mono(abajo, "", tamano=10, anchor="w",
                                         justify="left", wraplength=220)
        self.lbl_carpeta.pack(fill="x", padx=6, pady=(0, 8))
        boton_secundario(abajo, "Cargar dataset (.csv)", self.elegir_carpeta).pack(fill="x")

    def _marcar_menu(self, activa: str) -> None:
        for clave, boton in self.botones_menu.items():
            if clave == activa:
                boton.configure(fg_color=tema.VIOLETA, hover_color=tema.VIOLETA_HOVER,
                                text_color=tema.BLANCO,
                                font=tema.fuente_texto(14, negrita=True))
            else:
                boton.configure(fg_color="transparent", hover_color=tema.FONDO,
                                text_color=tema.TAUPE, font=tema.fuente_texto(14))

    # ------------------------------------------------------------ navegación
    def mostrar(self, clave: str) -> None:
        if self.vista_actual and self.vista_actual != clave:
            self.vistas[self.vista_actual].grid_forget()
        self.vista_actual = clave
        vista = self.vistas[clave]
        vista.grid(row=0, column=0, sticky="nsew")
        self._marcar_menu(clave)
        self._refrescar_vista(vista)

    def _refrescar_vista(self, vista) -> None:
        """Pasa el estado a la vista solo si cambió desde la última vez."""
        if self.estado is None:
            return
        if getattr(vista, "_version_vista", None) == self.estado.version:
            return
        vista._version_vista = self.estado.version
        try:
            vista.actualizar(self.estado)
        except NotImplementedError as error:
            from src.gui.widgets import responsable_de
            vista.mostrar_aviso(vista.lienzo, responsable_de(error) or vista.RESPONSABLE)

    # ------------------------------------------------------------ datos
    def cargar_carpeta(self, carpeta: str, inicial: bool = False) -> bool:
        version = (self.estado.version + 1) if self.estado else 0
        try:
            nuevo = cargar_estado(carpeta, version)
        except Exception as error:  # datos ausentes o con formato inválido
            messagebox.showerror("No se pudo cargar el dataset", str(error), parent=self)
            return False
        self.estado = nuevo
        self._actualizar_barra()
        nombre = os.path.basename(os.path.normpath(carpeta))
        self.lbl_carpeta.configure(
            text=f"DATASET: {nombre}/\nLAZOS RETIRADOS {nuevo.n_lazos} · "
                 f"DUPLICADOS {nuevo.n_duplicados}")
        if not inicial and self.vista_actual:
            self._refrescar_vista(self.vistas[self.vista_actual])
        return True

    def elegir_carpeta(self) -> None:
        carpeta = filedialog.askdirectory(
            parent=self, title="Carpeta con edges.csv y nodes.csv",
            initialdir=self.estado.carpeta if self.estado else CARPETA_DATOS)
        if carpeta:
            self.cargar_carpeta(carpeta)


def ejecutar(vista_inicial: str = "conectividad") -> None:
    App(vista_inicial).mainloop()
