"""
Componentes reutilizables de la interfaz: tarjetas, tabla, aviso de módulo en
desarrollo y la clase base de todas las vistas.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from src.gui import tema


# ====================================================================== básicos
class Tarjeta(ctk.CTkFrame):
    """Contenedor plano: fondo claro, borde de 1 px, esquinas redondeadas."""

    def __init__(self, master, **kw):
        kw.setdefault("fg_color", tema.TARJETA)
        kw.setdefault("corner_radius", tema.RADIO)
        kw.setdefault("border_width", tema.BORDE_ANCHO)
        kw.setdefault("border_color", tema.BORDE)
        super().__init__(master, **kw)


def etiqueta_mono(master, texto: str, color: str = tema.TAUPE, tamano: int = 11,
                  negrita: bool = False, **kw) -> ctk.CTkLabel:
    """Etiqueta en JetBrains Mono y MAYÚSCULAS (rótulos, cifras, IDs)."""
    return ctk.CTkLabel(master, text=texto.upper(), text_color=color,
                        font=tema.fuente_mono(tamano, negrita), **kw)


def boton_principal(master, texto: str, comando, **kw) -> ctk.CTkButton:
    """Botón de acción principal (violeta)."""
    return ctk.CTkButton(master, text=texto, command=comando,
                         fg_color=tema.VIOLETA, hover_color=tema.VIOLETA_HOVER,
                         text_color=tema.BLANCO, corner_radius=tema.RADIO_CONTROL,
                         font=tema.fuente_texto(14, negrita=True), height=42, **kw)


def boton_secundario(master, texto: str, comando, **kw) -> ctk.CTkButton:
    """Botón secundario (contorno taupe)."""
    return ctk.CTkButton(master, text=texto, command=comando,
                         fg_color="transparent", hover_color=tema.FONDO,
                         text_color=tema.TEXTO, border_color=tema.TAUPE,
                         border_width=tema.BORDE_ANCHO,
                         corner_radius=tema.RADIO_CONTROL,
                         font=tema.fuente_texto(13), height=38, **kw)


def campo(master, placeholder: str = "", **kw) -> ctk.CTkEntry:
    return ctk.CTkEntry(master, placeholder_text=placeholder,
                        fg_color=tema.BLANCO, border_color=tema.BORDE,
                        border_width=tema.BORDE_ANCHO, text_color=tema.TEXTO,
                        corner_radius=tema.RADIO_CONTROL,
                        font=tema.fuente_mono(14), height=40, **kw)


class Aviso(Tarjeta):
    """Aviso elegante para funciones aún no implementadas."""

    def __init__(self, master, responsable: str, detalle: str = ""):
        super().__init__(master)
        etiqueta_mono(self, "● Módulo en desarrollo", color=tema.TAUPE,
                      tamano=11, negrita=True).pack(anchor="w", padx=20, pady=(18, 4))
        ctk.CTkLabel(self, text=f"Módulo en desarrollo – responsable: {responsable}",
                     text_color=tema.TEXTO, font=tema.fuente_texto(16, negrita=True),
                     anchor="w", justify="left").pack(anchor="w", padx=20)
        if detalle:
            ctk.CTkLabel(self, text=detalle, text_color=tema.TAUPE,
                         font=tema.fuente_texto(13), anchor="w", justify="left",
                         wraplength=520).pack(anchor="w", padx=20, pady=(4, 0))
        ctk.CTkFrame(self, height=0, fg_color="transparent").pack(pady=(0, 14))


def responsable_de(error: NotImplementedError) -> str:
    """Extrae el nombre de 'TODO: Nombre' del mensaje del error."""
    texto = str(error)
    return texto.split("TODO:", 1)[1].strip() if "TODO:" in texto else "por asignar"


# ====================================================================== tabla
_estilo_listo = False


def _configurar_estilo_tabla() -> None:
    global _estilo_listo
    if _estilo_listo:
        return
    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("PPI.Treeview", background=tema.TARJETA,
                     fieldbackground=tema.TARJETA, foreground=tema.TEXTO,
                     font=(tema.familia_mono, 11), rowheight=28,
                     borderwidth=0, relief="flat")
    estilo.configure("PPI.Treeview.Heading", background=tema.TARJETA,
                     foreground=tema.TAUPE, font=(tema.familia_mono, 10, "bold"),
                     borderwidth=0, relief="flat", padding=(8, 6))
    estilo.map("PPI.Treeview.Heading", background=[("active", tema.TARJETA)])
    estilo.map("PPI.Treeview", background=[("selected", tema.VIOLETA_SUAVE)],
               foreground=[("selected", tema.TEXTO)])
    estilo.layout("PPI.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    _estilo_listo = True


class Tabla(Tarjeta):
    """
    Tabla con cabecera en MAYÚSCULAS y JetBrains Mono.

    columnas: lista de (clave, título, ancho, alineación) donde alineación es
    "w" (izquierda), "center" o "e" (derecha, para números).
    """

    def __init__(self, master, columnas: list[tuple[str, str, int, str]],
                 alto_filas: int = 6, **kw):
        super().__init__(master, **kw)
        _configurar_estilo_tabla()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        claves = [c[0] for c in columnas]
        self.arbol = ttk.Treeview(self, columns=claves, show="headings",
                                  height=alto_filas, style="PPI.Treeview",
                                  selectmode="browse")
        for clave, titulo, ancho, alinear in columnas:
            self.arbol.heading(clave, text=titulo.upper(), anchor=alinear)
            self.arbol.column(clave, width=ancho, anchor=alinear, stretch=True)
        self.arbol.tag_configure("par", background=tema.TARJETA)
        self.arbol.tag_configure("impar", background="#EFEDE8")
        barra = ctk.CTkScrollbar(self, command=self.arbol.yview,
                                 button_color=tema.TAUPE_CLARO,
                                 button_hover_color=tema.TAUPE)
        self.arbol.configure(yscrollcommand=barra.set)
        self.arbol.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)
        barra.grid(row=0, column=1, sticky="ns", padx=(0, 6), pady=10)

    def poner_filas(self, filas: list[tuple]) -> None:
        self.arbol.delete(*self.arbol.get_children())
        for i, fila in enumerate(filas):
            self.arbol.insert("", tk.END, values=fila,
                              tags=("par" if i % 2 == 0 else "impar",))


# ====================================================================== vista
class VistaBase(ctk.CTkFrame):
    """
    Estructura común de una pantalla:

        ┌ encabezado: título grande + subtítulo ───────────────┐
        │ lienzo (centro)                    │ panel derecho   │
        │                                    │                 │
        ├ inferior (tabla) ──────────────────┤                 │
        └────────────────────────────────────┴─────────────────┘

    Las subclases definen TITULO (lista de (texto, resaltado)), SUBTITULO,
    RESPONSABLE y sobrescriben construir() y actualizar(estado).
    """

    TITULO: list[tuple[str, bool]] = [("Vista", False)]
    SUBTITULO = ""
    RESPONSABLE = ""

    def __init__(self, master, app):
        super().__init__(master, fg_color=tema.FONDO, corner_radius=0)
        self.app = app
        self.estado = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0, minsize=tema.ANCHO_PANEL)
        self.grid_rowconfigure(1, weight=3)
        self.grid_rowconfigure(2, weight=2)

        # Encabezado
        self.encabezado = ctk.CTkFrame(self, fg_color="transparent")
        self.encabezado.grid(row=0, column=0, columnspan=2, sticky="ew",
                             padx=tema.MARGEN, pady=(tema.MARGEN, tema.ESPACIO))
        self._fila_titulo = ctk.CTkFrame(self.encabezado, fg_color="transparent")
        self._fila_titulo.pack(anchor="w")
        self._partes_titulo: list[ctk.CTkLabel] = []
        self.poner_titulo(self.TITULO)
        self.lbl_subtitulo = ctk.CTkLabel(self.encabezado, text=self.SUBTITULO,
                                          text_color=tema.TAUPE,
                                          font=tema.fuente_texto(15), anchor="w")
        self.lbl_subtitulo.pack(anchor="w", pady=(2, 0))

        # Zonas
        self.lienzo = Tarjeta(self)
        self.lienzo.grid(row=1, column=0, sticky="nsew",
                         padx=(tema.MARGEN, tema.ESPACIO), pady=(0, tema.ESPACIO))
        self.panel = Tarjeta(self, width=tema.ANCHO_PANEL)
        self.panel.grid(row=1, column=1, rowspan=2, sticky="nsew",
                        padx=(0, tema.MARGEN), pady=(0, tema.MARGEN))
        self.panel.grid_propagate(False)
        self.inferior = ctk.CTkFrame(self, fg_color="transparent")
        self.inferior.grid(row=2, column=0, sticky="nsew",
                           padx=(tema.MARGEN, tema.ESPACIO), pady=(0, tema.MARGEN))

        self.construir()

    # ------------------------------------------------------------ título
    def poner_titulo(self, partes: list[tuple[str, bool]]) -> None:
        """Título en Space Grotesk Bold; las partes resaltadas van en violeta."""
        contenedor = self._fila_titulo
        for lbl in self._partes_titulo:
            lbl.destroy()
        self._partes_titulo = []
        for texto, resaltado in partes:
            lbl = ctk.CTkLabel(contenedor, text=texto,
                               text_color=tema.VIOLETA if resaltado else tema.TEXTO,
                               font=tema.fuente_titulo(38))
            lbl.pack(side="left")
            self._partes_titulo.append(lbl)

    # ------------------------------------------------------------ ayuda
    def mostrar_aviso(self, contenedor, responsable: str, detalle: str = "") -> Aviso:
        """Limpia `contenedor` y muestra el aviso de módulo en desarrollo."""
        for hijo in contenedor.winfo_children():
            hijo.destroy()
        aviso = Aviso(contenedor, responsable or self.RESPONSABLE, detalle)
        aviso.pack(padx=20, pady=20, anchor="nw", fill="x")
        return aviso

    def rotulo_zona(self, contenedor, texto: str) -> None:
        """Rótulo pequeño en mono para identificar una zona vacía."""
        etiqueta_mono(contenedor, texto, tamano=10).pack(anchor="w", padx=18, pady=(14, 0))

    # ------------------------------------------------------------ a sobrescribir
    def construir(self) -> None:
        """Crea los widgets de la vista (una sola vez)."""

    def actualizar(self, estado) -> None:
        """Recibe el estado compartido (grafo, componentes...) y refresca la vista."""
        self.estado = estado
