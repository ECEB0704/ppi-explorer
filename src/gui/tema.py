"""
Sistema visual de la aplicación (regla 60-30-10).

60 %  Gris Porcelana  -> fondos y tarjetas
30 %  Taupe Seta      -> menú, etiquetas, bordes, nodos no seleccionados
10 %  Ultra Violeta   -> SOLO el foco: opción activa, botón principal,
                         camino / nodos resaltados, cifra principal

Fuentes:
    Space Grotesk Bold     -> títulos
    Space Grotesk Regular  -> textos
    JetBrains Mono         -> cifras, IDs, tablas y etiquetas (en MAYÚSCULAS)
"""
from __future__ import annotations

import os
import tkinter.font as tkfont

import customtkinter as ctk

# ------------------------------------------------------------------ colores
FONDO = "#E4E3DE"          # 60 % Gris Porcelana
TARJETA = "#F4F3EF"        # tarjetas sobre el fondo
TAUPE = "#8B7E71"          # 30 % Taupe Seta
TAUPE_CLARO = "#C9C2B8"    # aristas, separadores
BORDE = "#D3CEC6"          # borde de 1 px de tarjetas
VIOLETA = "#6B2BFF"        # 10 % Ultra Violeta (foco)
VIOLETA_HOVER = "#5A1FE6"
VIOLETA_SUAVE = "#E7DEFF"  # fondo de chips/selección (derivado del violeta)
TEXTO = "#2B2724"          # texto principal
TEXTO_SECUNDARIO = TAUPE
BLANCO = "#FFFFFF"
ERROR = "#C0392B"          # solo para errores

# ------------------------------------------------------------------ medidas
RADIO = 12                 # esquinas de tarjetas
RADIO_CONTROL = 10         # botones y campos
BORDE_ANCHO = 1
ANCHO_MENU = 260
ANCHO_PANEL = 340
ALTO_BARRA = 56
MARGEN = 20
ESPACIO = 12

# ------------------------------------------------------------------ fuentes
_RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARPETA_FUENTES = os.path.join(_RAIZ, "fonts")

_ARCHIVOS_FUENTE = [
    "SpaceGrotesk-Regular.ttf",
    "SpaceGrotesk-Bold.ttf",
    "JetBrainsMono-Regular.ttf",
    "JetBrainsMono-Bold.ttf",
]

FAMILIA_TEXTO = "Space Grotesk"
FAMILIA_MONO = "JetBrains Mono"
RESPALDO_TEXTO = "Segoe UI"
RESPALDO_MONO = "Consolas"

# Familias efectivas (se resuelven en inicializar_fuentes()).
familia_texto = RESPALDO_TEXTO
familia_mono = RESPALDO_MONO


def cargar_archivos_fuente() -> None:
    """Registra los .ttf de fonts/ (antes de crear la ventana)."""
    for nombre in _ARCHIVOS_FUENTE:
        ruta = os.path.join(CARPETA_FUENTES, nombre)
        try:
            if os.path.exists(ruta):
                ctk.FontManager.load_font(ruta)
        except Exception:
            pass  # se usará la fuente de respaldo
    # También para matplotlib (etiquetas de nodos en el lienzo).
    try:
        from matplotlib import font_manager
        for nombre in _ARCHIVOS_FUENTE:
            ruta = os.path.join(CARPETA_FUENTES, nombre)
            if os.path.exists(ruta):
                font_manager.fontManager.addfont(ruta)
    except Exception:
        pass


def inicializar_fuentes(raiz) -> None:
    """Comprueba qué familias quedaron disponibles; si no, usa las de respaldo."""
    global familia_texto, familia_mono

    def disponible(familia: str) -> bool:
        # tkfont.families() no lista las fuentes privadas cargadas en Windows,
        # así que se comprueba la familia que Tk resuelve realmente.
        try:
            real = tkfont.Font(raiz, family=familia, size=12).actual()["family"]
            return real.lower() == familia.lower()
        except Exception:
            return False

    familia_texto = FAMILIA_TEXTO if disponible(FAMILIA_TEXTO) else RESPALDO_TEXTO
    familia_mono = FAMILIA_MONO if disponible(FAMILIA_MONO) else RESPALDO_MONO


# Legibilidad: las vistas piden tamaños "de diseño" (9, 10, 12...). Aquí se
# agranda el texto pequeño de forma uniforme para que se lea bien en pantalla
# sin tocar cada vista. Los títulos grandes no cambian.
AUMENTO_MONO = 2       # rótulos, cifras pequeñas, IDs
AUMENTO_TEXTO = 1      # textos de párrafo y botones
LIMITE_AUMENTO = 16    # desde este tamaño ya no se agranda
MINIMO_MONO = 12       # ningún texto en mono baja de 12 px
MINIMO_TEXTO = 14      # ningún texto normal baja de 14 px


def _ajustar(tamano: int, aumento: int, minimo: int) -> int:
    if tamano >= LIMITE_AUMENTO:
        return tamano
    return max(tamano + aumento, minimo)


def fuente_titulo(tamano: int = 34) -> ctk.CTkFont:
    return ctk.CTkFont(family=familia_texto, size=tamano, weight="bold")


def fuente_texto(tamano: int = 14, negrita: bool = False) -> ctk.CTkFont:
    return ctk.CTkFont(family=familia_texto, size=_ajustar(tamano, AUMENTO_TEXTO, MINIMO_TEXTO),
                       weight="bold" if negrita else "normal")


def fuente_mono(tamano: int = 12, negrita: bool = False) -> ctk.CTkFont:
    return ctk.CTkFont(family=familia_mono, size=_ajustar(tamano, AUMENTO_MONO, MINIMO_MONO),
                       weight="bold" if negrita else "normal")


def familia_mono_matplotlib() -> str:
    """Familia para matplotlib (con respaldo genérico)."""
    try:
        from matplotlib import font_manager
        font_manager.findfont(FAMILIA_MONO, fallback_to_default=False)
        return FAMILIA_MONO
    except Exception:
        return "monospace"
