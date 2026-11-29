"""
03 · Conectividad — ¿Están conectadas dos proteínas?   (responsable: Esteban)

Camino mínimo (en número de interacciones) entre dos proteínas con BFS.
Si están en componentes distintas se responde en O(1) con la etiqueta de
componentes precalculada al cargar el dataset.
"""
from __future__ import annotations

import csv
import os
import time

import customtkinter as ctk

from src.algoritmos import bfs_camino
from src.gui import tema
from src.gui.dibujo import crear_lienzo, dibujar_grafo, mensaje_en_lienzo
from src.gui.widgets import (Tabla, Tarjeta, VistaBase, boton_principal,
                             boton_secundario, campo, etiqueta_mono)

LIMITE_COMPONENTE = 300   # hasta este tamaño se dibuja la componente completa
CHIPS_POR_FILA = 5


class VistaConectividad(VistaBase):
    TITULO = [("¿Están ", False), ("conectadas?", True)]
    SUBTITULO = "Análisis de rutas mínimas · BFS · O(V + E)"
    RESPONSABLE = "Esteban"

    # ================================================================ widgets
    def construir(self) -> None:
        self.ultimo_camino: list[int] | None = None
        self.ultimo_par: tuple[int, int] | None = None

        # ---------------- lienzo (centro)
        self.lienzo.grid_columnconfigure(0, weight=1)
        self.lienzo.grid_rowconfigure(1, weight=1)
        self.lbl_lienzo = etiqueta_mono(self.lienzo, "Subgrafo de la componente",
                                        tamano=10, anchor="w")
        self.lbl_lienzo.grid(row=0, column=0, sticky="w", padx=18, pady=(12, 0))
        self.fig, self.ax, self.canvas = crear_lienzo(self.lienzo)
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew",
                                         padx=10, pady=(0, 10))
        mensaje_en_lienzo(self.ax, "Ingrese dos proteínas y busque el camino")
        self.canvas.draw_idle()

        # ---------------- panel derecho
        p = self.panel
        relleno = {"padx": 20}
        etiqueta_mono(p, "Proteína origen (ID)", tamano=10).pack(anchor="w", pady=(16, 4), **relleno)
        self.ent_origen = campo(p, "p. ej. 67")
        self.ent_origen.pack(fill="x", **relleno)
        etiqueta_mono(p, "Proteína destino (ID)", tamano=10).pack(anchor="w", pady=(10, 4), **relleno)
        self.ent_destino = campo(p, "p. ej. 1426")
        self.ent_destino.pack(fill="x", **relleno)
        for entrada in (self.ent_origen, self.ent_destino):
            entrada.bind("<Return>", lambda _e: self.buscar())

        boton_principal(p, "Buscar camino (BFS)", self.buscar).pack(
            fill="x", pady=(14, 4), **relleno)
        self.lbl_error = ctk.CTkLabel(p, text="", text_color=tema.ERROR, height=20,
                                      font=tema.fuente_texto(13), anchor="w",
                                      justify="left", wraplength=tema.ANCHO_PANEL - 44)
        self.lbl_error.pack(fill="x", **relleno)

        # tarjetas de resultado
        self.res_componente = self._tarjeta_resultado(p, "Misma componente")
        fila = ctk.CTkFrame(p, fg_color="transparent")
        fila.pack(fill="x", pady=(8, 0), **relleno)
        fila.grid_columnconfigure((0, 1), weight=1, uniform="r")
        self.res_longitud = self._tarjeta_resultado(fila, "Longitud", grid=(0, 0))
        self.res_tiempo = self._tarjeta_resultado(fila, "Tiempo BFS", grid=(0, 1))

        etiqueta_mono(p, "Secuencia del camino", tamano=10).pack(
            anchor="w", pady=(10, 6), **relleno)
        self.marco_chips = ctk.CTkFrame(p, fg_color="transparent")
        self.marco_chips.pack(fill="x", **relleno)
        etiqueta_mono(self.marco_chips, "—", tamano=12).grid(row=0, column=0, sticky="w")

        # ---------------- tabla inferior
        self.inferior.grid_columnconfigure(0, weight=1)
        self.inferior.grid_rowconfigure(0, weight=1)
        self.tabla = Tabla(self.inferior, [
            ("paso", "Paso", 70, "e"),
            ("proteina", "Proteína", 120, "e"),
            ("grado", "Grado", 90, "e"),
            ("componente", "Componente", 120, "e"),
        ], alto_filas=5)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        pie = ctk.CTkFrame(self.inferior, fg_color="transparent")
        pie.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self.lbl_export = etiqueta_mono(pie, "", tamano=10, anchor="w")
        self.lbl_export.pack(side="left")
        self.btn_exportar = boton_secundario(pie, "Exportar ruta (.csv)", self.exportar)
        self.btn_exportar.pack(side="right")
        self.btn_exportar.configure(state="disabled")

    def _tarjeta_resultado(self, master, rotulo: str, grid: tuple | None = None):
        """Tarjeta pequeña: rótulo + valor principal + detalle. Devuelve (valor, detalle)."""
        tarjeta = Tarjeta(master, fg_color=tema.FONDO)
        if grid:
            tarjeta.grid(row=grid[0], column=grid[1], sticky="nsew",
                         padx=(0, 4) if grid[1] == 0 else (4, 0))
        else:
            tarjeta.pack(fill="x", padx=20, pady=(6, 0))
        etiqueta_mono(tarjeta, rotulo, tamano=9).pack(anchor="w", padx=14, pady=(8, 0))
        valor = ctk.CTkLabel(tarjeta, text="—", text_color=tema.TEXTO,
                             font=tema.fuente_titulo(24), anchor="w")
        valor.pack(anchor="w", padx=14)
        detalle = etiqueta_mono(tarjeta, "", tamano=9, anchor="w")
        detalle.pack(anchor="w", padx=14, pady=(0, 8))
        return valor, detalle

    # ================================================================ estado
    def actualizar(self, estado) -> None:
        super().actualizar(estado)
        self._limpiar_resultados()
        mensaje_en_lienzo(self.ax, "Ingrese dos proteínas y busque el camino")
        self.canvas.draw_idle()

    def _limpiar_resultados(self) -> None:
        self.ultimo_camino = None
        self.ultimo_par = None
        for valor, detalle in (self.res_componente, self.res_longitud, self.res_tiempo):
            valor.configure(text="—", text_color=tema.TEXTO)
            detalle.configure(text="")
        self._poner_chips([])
        self.tabla.poner_filas([])
        self.btn_exportar.configure(state="disabled")
        self.lbl_export.configure(text="", text_color=tema.TAUPE)

    # ================================================================ validación
    def _leer_id(self, entrada: ctk.CTkEntry, nombre: str) -> int:
        texto = entrada.get().strip()
        if not texto:
            raise ValueError(f"Ingrese la proteína {nombre}.")
        try:
            valor = int(texto)
        except ValueError:
            raise ValueError(f"La proteína {nombre} debe ser un número entero "
                             f"(se recibió «{texto}»).") from None
        grafo = self.estado.grafo
        minimo, maximo = grafo.nodos[0], grafo.nodos[-1]
        if valor not in grafo:
            raise ValueError(f"La proteína {nombre} {valor} está fuera del rango "
                             f"{minimo}–{maximo}.")
        return valor

    def validar(self) -> tuple[int, int]:
        """Devuelve (origen, destino) o lanza ValueError con un mensaje claro."""
        s = self._leer_id(self.ent_origen, "origen")
        t = self._leer_id(self.ent_destino, "destino")
        if s == t:
            raise ValueError("El origen y el destino deben ser proteínas distintas.")
        return s, t

    # ================================================================ acción
    def buscar(self) -> None:
        if self.estado is None:
            return
        try:
            s, t = self.validar()
        except ValueError as error:
            self._limpiar_resultados()
            self.lbl_error.configure(text=str(error))
            return
        self.lbl_error.configure(text="")

        estado = self.estado
        inicio = time.perf_counter()
        camino = bfs_camino(estado.grafo.adj, estado.etiqueta, s, t)
        ms = (time.perf_counter() - inicio) * 1000

        self._limpiar_resultados()
        self.ultimo_par = (s, t)
        self.res_tiempo[0].configure(text=f"{ms:.3f}")
        self.res_tiempo[1].configure(text="ms · perf_counter")

        cs, ct = estado.etiqueta[s], estado.etiqueta[t]
        if camino is None:
            self.res_componente[0].configure(text="No")
            self.res_componente[1].configure(
                text=f"C{cs} ({len(estado.componente_de(s))} nodos) · "
                     f"C{ct} ({len(estado.componente_de(t))} nodos)")
            self.res_longitud[0].configure(text="∞")
            self.res_longitud[1].configure(text="no existe camino")
            self.lbl_export.configure(text="NO EXISTE CAMINO · RESPUESTA O(1) POR ETIQUETA")
            self._dibujar_sin_camino(s, t)
            return

        self.ultimo_camino = camino
        tam = len(estado.componente_de(s))
        self.res_componente[0].configure(text="Sí")
        self.res_componente[1].configure(text=f"C{cs} · {tam} nodos")
        saltos = len(camino) - 1
        self.res_longitud[0].configure(text=str(saltos), text_color=tema.VIOLETA)
        self.res_longitud[1].configure(text="interacción" if saltos == 1 else "interacciones")
        self._poner_chips(camino)
        self.tabla.poner_filas([
            (i, u, estado.grafo.grado(u), f"C{estado.etiqueta[u]}")
            for i, u in enumerate(camino)
        ])
        self.btn_exportar.configure(state="normal")
        self._dibujar_camino(camino)

    # ================================================================ dibujo
    def _dibujar_camino(self, camino: list[int]) -> None:
        estado = self.estado
        componente = estado.componente_de(camino[0])
        if len(componente) <= LIMITE_COMPONENTE:
            nodos = componente
            descripcion = f"Componente C{estado.etiqueta[camino[0]]} completa · {len(nodos)} nodos"
        else:
            # Componente grande: camino + vecinos directos de sus nodos.
            nodos = set(camino)
            for u in camino:
                nodos.update(estado.grafo.vecinos(u))
            descripcion = (f"Camino y vecinos · {len(nodos)} de {len(componente)} "
                           f"nodos de C{estado.etiqueta[camino[0]]}")
        sub = estado.grafo.subgrafo(nodos)
        aristas_camino = list(zip(camino, camino[1:]))
        etiquetas = True if sub.num_nodos() <= 120 else camino
        dibujar_grafo(self.ax, sub, resaltar_nodos=camino,
                      resaltar_aristas=aristas_camino, etiquetas=etiquetas)
        self.lbl_lienzo.configure(text=descripcion.upper())
        self.canvas.draw_idle()

    def _dibujar_sin_camino(self, s: int, t: int) -> None:
        """Muestra el vecindario de cada proteína: no hay arista que las una."""
        g = self.estado.grafo
        nodos = {s, t, *g.vecinos(s), *g.vecinos(t)}
        sub = g.subgrafo(nodos)
        dibujar_grafo(self.ax, sub, resaltar_nodos=(s, t), etiquetas=True)
        self.lbl_lienzo.configure(text=f"Vecindarios de {s} y {t} · componentes distintas".upper())
        self.canvas.draw_idle()

    def _poner_chips(self, camino: list[int]) -> None:
        for hijo in self.marco_chips.winfo_children():
            hijo.destroy()
        if not camino:
            etiqueta_mono(self.marco_chips, "—", tamano=12).grid(row=0, column=0, sticky="w")
            return
        for i, u in enumerate(camino):
            chip = ctk.CTkLabel(self.marco_chips, text=str(u), fg_color=tema.VIOLETA,
                                text_color=tema.BLANCO, corner_radius=10,
                                font=tema.fuente_mono(12, negrita=True),
                                width=52, height=28)
            chip.grid(row=i // CHIPS_POR_FILA, column=i % CHIPS_POR_FILA,
                      padx=(0, 6), pady=(0, 6), sticky="w")

    # ================================================================ exportar
    def exportar(self) -> None:
        if not self.ultimo_camino or not self.ultimo_par:
            return
        carpeta = self.app.carpeta_resultados
        os.makedirs(carpeta, exist_ok=True)
        s, t = self.ultimo_par
        ruta = os.path.join(carpeta, f"ruta_{s}_{t}.csv")
        try:
            exportar_ruta(ruta, self.ultimo_camino, self.estado.grafo, self.estado.etiqueta)
        except OSError as error:
            self.lbl_export.configure(text=f"ERROR AL GUARDAR: {error}", text_color=tema.ERROR)
            return
        self.lbl_export.configure(text=f"GUARDADO EN resultados/{os.path.basename(ruta)}",
                                  text_color=tema.TAUPE)


def exportar_ruta(ruta: str, camino: list[int], grafo, etiqueta: dict[int, int]) -> None:
    """Escribe el camino como CSV: paso, proteina, grado, componente."""
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["paso", "proteina", "grado", "componente"])
        for i, u in enumerate(camino):
            escritor.writerow([i, u, grafo.grado(u), etiqueta[u]])
