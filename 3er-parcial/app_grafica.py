from __future__ import annotations

import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import P   ath

# Importar el motor lógico desde proposiciones.py
try:
    from proposiciones import (
        BaseReglas,
        ParserLogico,
        EvaluadorLogico,
        EncadenamientoAdelante,
        EncadenamientoAtras,
        ARCHIVO_DEFECTO,
        ALFABETO_PROPOSICIONES,
    )
except ImportError:
    sys.path.append(str(Path(__file__).parent))
    from proposiciones import (
        BaseReglas,
        ParserLogico,
        EvaluadorLogico,
        EncadenamientoAdelante,
        EncadenamientoAtras,
        ARCHIVO_DEFECTO,
        ALFABETO_PROPOSICIONES,
    )

# Importar interfaz de voz (opcional si aún no creas voz.py)
try:
    from voz import InterfazVoz
except ImportError:
    InterfazVoz = None


class AppGraficaSistemasExpertos(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Sistemas Expertos - Visualizador de Grafos y Lógica Proposicional")
        self.geometry("1120x760")
        self.minsize(950, 650)

        self.modelos_grafo: list[dict[str, bool]] = []
        self.fallos_grafo: list[dict[str, bool]] = []
        self._ultimo_resumen_hablado: str = ""

        # Instancia central de la base de conocimiento
        self.base = BaseReglas()
        if Path(ARCHIVO_DEFECTO).exists():
            try:
                self.base.cargar(ARCHIVO_DEFECTO)
            except Exception:
                pass

        # Interfaz de voz
        self.voz = InterfazVoz(idioma="es-MX") if InterfazVoz is not None else None

        self._configurar_estilos()
        self._construir_encabezado()
        self._construir_pestanas()

        self.actualizar_tablas()
        self.actualizar_selector_arbol()

    def _configurar_estilos(self) -> None:
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.COLOR_FONDO = "#F1F5F9"
        self.COLOR_PRIMARIO = "#2563EB"
        self.COLOR_TEXTO = "#1E293B"
        self.COLOR_VERDE = "#16A34A"
        self.COLOR_ROJO = "#DC2626"
        self.COLOR_TARJETA = "#FFFFFF"

        self.configure(bg=self.COLOR_FONDO)

        self.style.configure(".", background=self.COLOR_FONDO, foreground=self.COLOR_TEXTO, font=("Segoe UI", 10))
        self.style.configure("TNotebook", background=self.COLOR_FONDO, borderwidth=0)
        self.style.configure(
            "TNotebook.Tab",
            padding=[14, 8],
            font=("Segoe UI", 10, "bold"),
            background="#E2E8F0",
            foreground="#475569"
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", self.COLOR_PRIMARIO)],
            foreground=[("selected", "#FFFFFF")]
        )

        self.style.configure(
            "BotonPrimario.TButton",
            font=("Segoe UI", 10, "bold"),
            background=self.COLOR_PRIMARIO,
            foreground="#FFFFFF",
            padding=[12, 6]
        )
        self.style.map("BotonPrimario.TButton", background=[("active", "#1D4ED8")])

        self.style.configure(
            "BotonVerde.TButton",
            font=("Segoe UI", 10, "bold"),
            background=self.COLOR_VERDE,
            foreground="#FFFFFF",
            padding=[12, 6]
        )
        self.style.map("BotonVerde.TButton", background=[("active", "#15803D")])

        self.style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E2E8F0",
            foreground="#1E293B",
            padding=[6, 4]
        )
        self.style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))

    def _construir_encabezado(self) -> None:
        header = tk.Frame(self, bg=self.COLOR_PRIMARIO, height=65)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        lbl_titulo = tk.Label(
            header,
            text="SISTEMAS EXPERTOS: BASE DE REGLAS & ÁRBOLES SEMÁNTICOS",
            font=("Segoe UI", 14, "bold"),
            bg=self.COLOR_PRIMARIO,
            fg="#FFFFFF"
        )
        lbl_titulo.pack(side="left", padx=20, pady=8)

        lbl_sub = tk.Label(
            header,
            text="Lógica Proposicional • Encadenamiento Adelante/Atrás • Voz • Grafos",
            font=("Segoe UI", 9),
            bg=self.COLOR_PRIMARIO,
            fg="#BFDBFE"
        )
        lbl_sub.pack(side="left", padx=10, pady=12)

    def _construir_pestanas(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=15)

        self.tab_agregar = ttk.Frame(self.notebook)
        self.tab_catalogo = ttk.Frame(self.notebook)
        self.tab_arbol = ttk.Frame(self.notebook)
        self.tab_adelante = ttk.Frame(self.notebook)
        self.tab_atras = ttk.Frame(self.notebook)
        self.tab_voz = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_agregar, text="  ➕ 1. Agregar Reglas  ")
        self.notebook.add(self.tab_catalogo, text="  📋 2. Ver Proposiciones y Reglas  ")
        self.notebook.add(self.tab_arbol, text="  🌳 3. Árbol Semántico (Grafo)  ")
        self.notebook.add(self.tab_adelante, text="  ➡️ 4. Encadenamiento Adelante  ")
        self.notebook.add(self.tab_atras, text="  ⬅️ 5. Encadenamiento Atrás  ")
        self.notebook.add(self.tab_voz, text="  🎙️ 6. Interfaz de Voz  ")

        self._crear_vista_agregar()
        self._crear_vista_catalogo()
        self._crear_vista_arbol()
        self._crear_vista_encadenamiento_adelante()
        self._crear_vista_encadenamiento_atras()
        self._crear_vista_voz()

    # ----------------- VISTA 1: AGREGAR
    def _crear_vista_agregar(self) -> None:
        contenedor = tk.Frame(self.tab_agregar, bg=self.COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        card_input = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_input.pack(fill="x", pady=(0, 15), ipady=10, ipadx=10)

        lbl_instruccion = tk.Label(
            card_input,
            text="Escribe una regla usando conectores lógicos en lenguaje natural:\n('si ... entonces', 'y', 'o', 'si y solo si', 'no')",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
            justify="left"
        )
        lbl_instruccion.pack(anchor="w", padx=15, pady=(5, 10))

        bar = tk.Frame(card_input, bg=self.COLOR_TARJETA)
        bar.pack(fill="x", padx=15, pady=5)

        self.entry_regla = ttk.Entry(bar, font=("Segoe UI", 11))
        self.entry_regla.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        self.entry_regla.bind("<Return>", lambda e: self._accion_agregar_regla())

        btn_procesar = ttk.Button(
            bar,
            text="Analizar y Almacenar Regla",
            style="BotonPrimario.TButton",
            command=self._accion_agregar_regla
        )
        btn_procesar.pack(side="right")

        frame_ej = tk.Frame(card_input, bg=self.COLOR_TARJETA)
        frame_ej.pack(fill="x", padx=15, pady=(8, 0))
        tk.Label(frame_ej, text="Ejemplos rápidos:", font=("Segoe UI", 8, "italic"), bg=self.COLOR_TARJETA, fg="#64748B").pack(side="left", padx=(0, 8))

        ejemplos = [
            "si como dona entonces subire de peso",
            "si como ensalada entonces bajare de peso",
            "si como dona y como ensalada entonces subire de peso",
            "paso la materia si y solo si estudio"
        ]
        for ej in ejemplos:
            tk.Button(
                frame_ej,
                text=ej,
                font=("Segoe UI", 8),
                bg="#F1F5F9",
                relief="groove",
                command=lambda t=ej: self._cargar_ejemplo(t)
            ).pack(side="left", padx=4)

        card_res = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_res.pack(fill="both", expand=True, ipady=10, ipadx=10)

        tk.Label(
            card_res,
            text="RESULTADO DEL ANÁLISIS EN TIEMPO REAL:",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.txt_analisis = tk.Text(card_res, wrap="word", font=("Consolas", 10), bg="#F8FAFC", bd=1, relief="sunken")
        self.txt_analisis.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        self.txt_analisis.insert("1.0", "Ingresa una regla arriba o pulsa un ejemplo para ver su análisis...")
        self.txt_analisis.config(state="disabled")

    def _cargar_ejemplo(self, texto: str) -> None:
        self.entry_regla.delete(0, tk.END)
        self.entry_regla.insert(0, texto)
        self._accion_agregar_regla()

    def _accion_agregar_regla(self) -> None:
        texto = self.entry_regla.get().strip()
        if not texto:
            messagebox.showwarning("Atención", "Por favor ingresa una regla lógica.")
            return

        parser = ParserLogico(self.base)
        resultado = parser.analizar(texto)
        props = resultado["proposiciones"]
        negs = resultado["negadas"]

        if not props:
            messagebox.showwarning("Error", "No se detectaron proposiciones lógicas válidas.")
            return

        reglas_iguales = self.base.comparar_regla(props, negs)
        ya_existe = len(reglas_iguales) > 0

        if ya_existe:
            id_regla = reglas_iguales[0]
            aviso = f"⚠️ La regla ya existía previamente con el ID: {', '.join(reglas_iguales)}"
        else:
            id_regla = self.base.generar_id()
            datos = {
                "original": texto,
                "esquema": resultado["esquema"],
                "tipo_esquema": resultado["tipo_esquema"],
                "conectores": resultado["conectores"],
                "proposiciones": props,
                "negadas": negs,
                "simbolos": resultado["simbolos"],
                "posiciones": resultado["posiciones"],
            }
            self.base.almacenar(id_regla, datos)
            aviso = "✅ ¡Regla almacenada con éxito en la base de conocimientos!"

        self.actualizar_tablas()
        self.actualizar_selector_arbol()

        salida = [
            f"{aviso}\n",
            f"• ID Asignado:      {id_regla}",
            f"• Texto Original:   \"{texto}\"",
            f"• Esquema Formal:   {resultado['esquema']}",
            f"• Tipo de Esquema:  {resultado['tipo_esquema']}",
            f"• Conectores:       {', '.join(resultado['conectores'])}\n",
            "PROPOSICIONES ATÓMICAS DETECTADAS:"
        ]
        for simb, p, n in zip(resultado["simbolos"], props, negs):
            salida.append(f"   [{simb}] '{p}' -> {'NEGADA (¬)' if n else 'AFIRMADA'}")

        self.txt_analisis.config(state="normal")
        self.txt_analisis.delete("1.0", tk.END)
        self.txt_analisis.insert("1.0", "\n".join(salida))
        self.txt_analisis.config(state="disabled")

        if not ya_existe:
            self.entry_regla.delete(0, tk.END)

    # ----------------- VISTA 2: CATÁLOGO
    def _crear_vista_catalogo(self) -> None:
        contenedor = tk.Frame(self.tab_catalogo, bg=self.COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=20, pady=15)

        toolbar = tk.Frame(contenedor, bg=self.COLOR_FONDO)
        toolbar.pack(fill="x", pady=(0, 10))

        ttk.Button(toolbar, text="💾 Guardar JSON", command=self._accion_guardar).pack(side="left", padx=4)
        ttk.Button(toolbar, text="📂 Cargar JSON", command=self._accion_cargar).pack(side="left", padx=4)
        ttk.Button(toolbar, text="🗑️ Vaciar Base", command=self._accion_vaciar).pack(side="left", padx=4)
        ttk.Button(toolbar, text="🔄 Actualizar Tablas", command=self.actualizar_tablas).pack(side="right", padx=4)

        paned = ttk.PanedWindow(contenedor, orient="vertical")
        paned.pack(fill="both", expand=True)

        frame_t1 = tk.Frame(paned, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        paned.add(frame_t1, weight=1)
        tk.Label(frame_t1, text="TABLA 1: Catálogo de Proposiciones Atómicas", font=("Segoe UI", 10, "bold"), bg=self.COLOR_TARJETA, fg=self.COLOR_PRIMARIO).pack(anchor="w", padx=10, pady=(6, 2))

        self.tree_atomos = ttk.Treeview(frame_t1, columns=("simb", "prop", "reglas"), show="headings", height=5)
        self.tree_atomos.heading("simb", text="Letra / Símbolo")
        self.tree_atomos.heading("prop", text="Proposición en Lenguaje Natural")
        self.tree_atomos.heading("reglas", text="Reglas donde aparece")
        self.tree_atomos.column("simb", width=120, anchor="center")
        self.tree_atomos.column("prop", width=450, anchor="w")
        self.tree_atomos.column("reglas", width=200, anchor="center")

        scroll_t1 = ttk.Scrollbar(frame_t1, orient="vertical", command=self.tree_atomos.yview)
        self.tree_atomos.configure(yscrollcommand=scroll_t1.set)
        self.tree_atomos.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
        scroll_t1.pack(side="right", fill="y", pady=(0, 10), padx=(0, 10))

        frame_t2 = tk.Frame(paned, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        paned.add(frame_t2, weight=1)
        tk.Label(frame_t2, text="TABLA 2: Reglas Almacenadas y Esquemas Lógicos", font=("Segoe UI", 10, "bold"), bg=self.COLOR_TARJETA, fg=self.COLOR_PRIMARIO).pack(anchor="w", padx=10, pady=(6, 2))

        self.tree_reglas = ttk.Treeview(frame_t2, columns=("id", "esquema", "tipo", "conectores", "texto"), show="headings", height=6)
        self.tree_reglas.heading("id", text="ID")
        self.tree_reglas.heading("esquema", text="Esquema Lógico")
        self.tree_reglas.heading("tipo", text="Tipo")
        self.tree_reglas.heading("conectores", text="Conectores")
        self.tree_reglas.heading("texto", text="Enunciado Original")

        self.tree_reglas.column("id", width=60, anchor="center")
        self.tree_reglas.column("esquema", width=160, anchor="center")
        self.tree_reglas.column("tipo", width=160, anchor="w")
        self.tree_reglas.column("conectores", width=200, anchor="w")
        self.tree_reglas.column("texto", width=360, anchor="w")

        scroll_t2 = ttk.Scrollbar(frame_t2, orient="vertical", command=self.tree_reglas.yview)
        self.tree_reglas.configure(yscrollcommand=scroll_t2.set)
        self.tree_reglas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
        scroll_t2.pack(side="right", fill="y", pady=(0, 10), padx=(0, 10))

    def _obtener_esquema_seguro(self, regla: dict) -> str:
        if "esquema" in regla and regla["esquema"]:
            return regla["esquema"]
        parser = ParserLogico(self.base)
        texto = regla.get("original", "")
        info = parser.analizar(texto)
        regla["esquema"] = info["esquema"]
        regla["tipo_esquema"] = info["tipo_esquema"]
        regla["conectores"] = info["conectores"]
        regla["simbolos"] = info["simbolos"]
        if not regla.get("proposiciones"):
            regla["proposiciones"] = info["proposiciones"]
        if "negadas" not in regla:
            regla["negadas"] = info["negadas"]
        if "posiciones" not in regla:
            regla["posiciones"] = info["posiciones"]
        return info["esquema"]

    def actualizar_tablas(self) -> None:
        for row in self.tree_atomos.get_children():
            self.tree_atomos.delete(row)
        for row in self.tree_reglas.get_children():
            self.tree_reglas.delete(row)

        simbolos_ordenados = sorted(
            self.base.catalogo_atomos.items(),
            key=lambda x: (
                ALFABETO_PROPOSICIONES.index(x[1]) if x[1] in ALFABETO_PROPOSICIONES else 99,
                x[1]
            )
        )
        for prop, simb in simbolos_ordenados:
            reglas_asoc = sorted({c["regla"] for c in self.base.indice_proposiciones.get(prop, [])})
            self.tree_atomos.insert("", "end", values=(simb, prop, ", ".join(reglas_asoc) or "-"))

        for id_regla, r in sorted(self.base.reglas.items()):
            esq = self._obtener_esquema_seguro(r)
            conns = ", ".join(r.get("conectores", []))
            self.tree_reglas.insert(
                "",
                "end",
                values=(id_regla, esq, r.get("tipo_esquema", "-"), conns, r["original"])
            )

        self._refrescar_ayuda_atomos()

    def _accion_guardar(self) -> None:
        self.base.guardar(ARCHIVO_DEFECTO)
        messagebox.showinfo("Guardado", f"Base guardada en '{ARCHIVO_DEFECTO}'.")

    def _accion_cargar(self) -> None:
        try:
            n = self.base.cargar(ARCHIVO_DEFECTO)
            self.actualizar_tablas()
            self.actualizar_selector_arbol()
            messagebox.showinfo("Cargado", f"Se cargaron {n} reglas.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar: {e}")

    def _accion_vaciar(self) -> None:
        if messagebox.askyesno("Confirmar", "¿Vaciar toda la memoria?"):
            self.base.vaciar()
            self.actualizar_tablas()
            self.actualizar_selector_arbol()
            self.canvas_grafo.delete("all")
            self.lbl_clasificacion.config(text="Base vaciada.")

    # ----------------- VISTA 3: ÁRBOL SEMÁNTICO COMO GRAFO
    def _crear_vista_arbol(self) -> None:
        frame_contenedor = tk.Frame(self.tab_arbol, bg=self.COLOR_FONDO)
        frame_contenedor.pack(fill="both", expand=True, padx=20, pady=15)

        control_bar = tk.Frame(frame_contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        control_bar.pack(fill="x", pady=(0, 10), ipady=8, ipadx=10)

        tk.Label(
            control_bar,
            text="Selecciona vista / regla:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA
        ).pack(side="left", padx=(10, 8))

        self.combo_reglas = ttk.Combobox(control_bar, state="readonly", width=46, font=("Segoe UI", 10))
        self.combo_reglas.pack(side="left", padx=5)

        btn_dibujar = ttk.Button(
            control_bar,
            text="🎨 Generar Grafo",
            style="BotonVerde.TButton",
            command=self._accion_dibujar_arbol
        )
        btn_dibujar.pack(side="left", padx=6)

        btn_global = ttk.Button(
            control_bar,
            text="🌳 Árbol Global (Todas en Uno)",
            command=self._accion_dibujar_arbol_global
        )
        btn_global.pack(side="left", padx=4)

        btn_todas = ttk.Button(
            control_bar,
            text="🌐 Árboles Paralelos",
            command=self._accion_dibujar_todas
        )
        btn_todas.pack(side="left", padx=4)

        btn_red = ttk.Button(
            control_bar,
            text="🔗 Red de Conexión",
            command=self._accion_dibujar_red
        )
        btn_red.pack(side="left", padx=4)

        leyenda = tk.Frame(control_bar, bg=self.COLOR_TARJETA)
        leyenda.pack(side="right", padx=15)
        tk.Label(leyenda, text="Leyenda:  ", font=("Segoe UI", 9, "bold"), bg=self.COLOR_TARJETA).pack(side="left")
        tk.Label(leyenda, text="✓ Modelo", bg="#DCFCE7", fg="#166534", font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(leyenda, text="✗ Fallo", bg="#FEE2E2", fg="#991B1B", font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(leyenda, text="★ Conector", bg="#FEF3C7", fg="#92400E", font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="left", padx=2)

        frame_canvas = tk.Frame(frame_contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        frame_canvas.pack(fill="both", expand=True)

        self.canvas_grafo = tk.Canvas(frame_canvas, bg="#F8FAFC", highlightthickness=0)
        scroll_x = ttk.Scrollbar(frame_canvas, orient="horizontal", command=self.canvas_grafo.xview)
        scroll_y = ttk.Scrollbar(frame_canvas, orient="vertical", command=self.canvas_grafo.yview)
        self.canvas_grafo.configure(xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.canvas_grafo.pack(side="left", fill="both", expand=True)

        self.frame_resumen = tk.Frame(frame_contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        self.frame_resumen.pack(fill="x", pady=(10, 0), ipady=6, ipadx=10)

        self.lbl_clasificacion = tk.Label(
            self.frame_resumen,
            text="Selecciona una regla o 'Árbol Global' para evaluar la base de conocimientos.",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO
        )
        self.lbl_clasificacion.pack(side="left", padx=10)

    def actualizar_selector_arbol(self) -> None:
        opciones = [
            "🌟 [ÁRBOL GLOBAL: Todas las Reglas en un Solo Árbol]",
            "🌐 [ÁRBOLES PARALELOS (Uno al lado del otro)]",
            "🔗 [RED DE REGLAS (Grafo de Conexiones por Proposiciones)]"
        ]
        for id_regla, r in sorted(self.base.reglas.items()):
            esq = self._obtener_esquema_seguro(r)
            opciones.append(f"[{id_regla}] {esq}  —  \"{r['original'][:30]}\"")
        self.combo_reglas["values"] = opciones
        if opciones:
            self.combo_reglas.current(0)
        else:
            self.combo_reglas.set("")

    # ---------------------------------------------------------------- DIBUJADO DEL GRAFO DEL ÁRBOL
    def _accion_dibujar_arbol(self) -> None:
        sel = self.combo_reglas.get()
        if not sel:
            messagebox.showinfo("Información", "Primero agrega una regla para poder generar su árbol semántico.")
            return

        if "ÁRBOL GLOBAL" in sel:
            self._accion_dibujar_arbol_global()
            return
        elif "ÁRBOLES PARALELOS" in sel or "TODAS LAS REGLAS JUNTAS" in sel:
            self._accion_dibujar_todas()
            return
        elif "RED DE REGLAS" in sel:
            self._accion_dibujar_red()
            return

        match = re.match(r"\[(\d+)\]", sel)
        if not match:
            return
        id_regla = match.group(1)
        self._dibujar_regla_individual(id_regla)

    def _dibujar_regla_individual(self, id_regla: str) -> None:
        self.canvas_grafo.delete("all")
        regla = self.base.reglas.get(id_regla)
        if not regla:
            return

        esquema = self._obtener_esquema_seguro(regla)
        variables = sorted(
            set(re.findall(r"[a-zA-Z]\d*", esquema)),
            key=lambda x: (
                ALFABETO_PROPOSICIONES.index(x) if x in ALFABETO_PROPOSICIONES else 99,
                x
            )
        )
        if not variables:
            self.lbl_clasificacion.config(text="No hay variables proposicionales en esta regla.")
            return

        ESPACIO_HOJA = 130
        ALTO_NIVEL = 110
        MARGEN_Y = 120
        MARGEN_X = 60

        total_hojas = 2 ** len(variables)
        ancho_total = max(total_hojas * ESPACIO_HOJA + MARGEN_X * 2, 800)
        alto_total = (len(variables) + 1) * ALTO_NIVEL + MARGEN_Y + 60
        self.canvas_grafo.config(scrollregion=(0, 0, ancho_total, alto_total))

        self.modelos_grafo = []
        self.fallos_grafo = []

        rx = ancho_total / 2
        self._dibujar_nodo_capsula(
            rx, 35,
            f"REGLA [{id_regla}]: {esquema}",
            bg="#1E293B", fg="#FFFFFF", ancho=360, alto=34
        )
        self.canvas_grafo.create_text(
            rx, 68,
            text=f"\"{regla['original']}\"",
            font=("Segoe UI", 9, "italic"),
            fill="#475569"
        )

        def ev_fn(asig: dict[str, bool]) -> tuple[bool, str]:
            ev = EvaluadorLogico(esquema, asig)
            if ev.evaluar():
                self.modelos_grafo.append(asig)
                return True, "✓ MODELO"
            self.fallos_grafo.append(asig)
            return False, "✗ FALLO"

        self._dibujar_arbol_decision(
            x=rx,
            y=MARGEN_Y,
            nivel=0,
            variables=variables,
            min_x=MARGEN_X,
            max_x=ancho_total - MARGEN_X,
            asignacion={},
            evaluador_fn=ev_fn,
            alto_nivel=ALTO_NIVEL
        )

        total_ramas = len(self.modelos_grafo) + len(self.fallos_grafo)
        num_modelos = len(self.modelos_grafo)
        porc = (num_modelos / total_ramas * 100) if total_ramas else 0
        self.lbl_clasificacion.config(
            text=f"Regla [{id_regla}] ({esquema}): {num_modelos}/{total_ramas} modelos ({porc:.1f}%).",
            fg="#15803D" if num_modelos > 0 else "#B91C1C"
        )

    def _accion_dibujar_arbol_global(self) -> None:
        self.canvas_grafo.delete("all")
        if not self.base.reglas:
            self.lbl_clasificacion.config(text="No hay reglas almacenadas en la base de conocimientos.")
            return

        simbolos_globales = set()
        for _, r in self.base.reglas.items():
            esq = self._obtener_esquema_seguro(r)
            simbolos_globales.update(re.findall(r"[a-zA-Z]\d*", esq))

        variables = sorted(
            simbolos_globales,
            key=lambda x: (
                ALFABETO_PROPOSICIONES.index(x) if x in ALFABETO_PROPOSICIONES else 99,
                x
            )
        )

        if not variables:
            self.lbl_clasificacion.config(text="No se detectaron variables proposicionales para ramificar.")
            return

        num_vars = len(variables)
        total_hojas = 2 ** num_vars

        ESPACIO_HOJA = 125
        ALTO_NIVEL = 110
        MARGEN_Y = 125
        MARGEN_X = 60

        ancho_total = max(total_hojas * ESPACIO_HOJA + MARGEN_X * 2, 950)
        alto_total = (num_vars + 1) * ALTO_NIVEL + MARGEN_Y + 70
        self.canvas_grafo.config(scrollregion=(0, 0, ancho_total, alto_total))

        self.modelos_grafo = []
        self.fallos_grafo = []

        rx = ancho_total / 2

        self._dibujar_nodo_capsula(
            rx, 35,
            "ÁRBOL SEMÁNTICO GLOBAL (CONJUNCIÓN DE TODAS LAS REGLAS)",
            bg="#0F172A", fg="#38BDF8", ancho=500, alto=36
        )

        formulas_txt = " ∧ ".join(
            f"[{id_r}] {self._obtener_esquema_seguro(r)}"
            for id_r, r in sorted(self.base.reglas.items())
        )
        if len(formulas_txt) > 85:
            formulas_txt = formulas_txt[:82] + "..."
        self.canvas_grafo.create_text(
            rx, 70,
            text=f"Evaluación conjunta: {formulas_txt}",
            font=("Segoe UI", 9, "bold italic"),
            fill="#475569"
        )

        def evaluar_base_completa(asignacion: dict[str, bool]) -> tuple[bool, str]:
            fallos = []
            for id_r, r in sorted(self.base.reglas.items()):
                esq = self._obtener_esquema_seguro(r)
                ev = EvaluadorLogico(esq, asignacion)
                if not ev.evaluar():
                    fallos.append(id_r)
            if not fallos:
                self.modelos_grafo.append(asignacion)
                return True, "✓ MODELO GLOBAL"
            else:
                self.fallos_grafo.append(asignacion)
                return False, f"✗ FALLO (R{','.join(fallos)})"

        self._dibujar_arbol_decision(
            x=rx,
            y=MARGEN_Y,
            nivel=0,
            variables=variables,
            min_x=MARGEN_X,
            max_x=ancho_total - MARGEN_X,
            asignacion={},
            evaluador_fn=evaluar_base_completa,
            alto_nivel=ALTO_NIVEL
        )

        total_ramas = len(self.modelos_grafo) + len(self.fallos_grafo)
        num_modelos = len(self.modelos_grafo)
        porc = (num_modelos / total_ramas * 100) if total_ramas else 0

        if num_modelos > 0:
            clasif = f"BASE CONSISTENTE (Existen {num_modelos} modelos válidos para todas las reglas)"
            color_res = "#15803D"
        else:
            clasif = "BASE INCONSISTENTE / CONTRADICTORIA (0 modelos globales, todas las ramas fallan)"
            color_res = "#B91C1C"

        self.lbl_clasificacion.config(
            text=f"Árbol Global: {clasif}  •  {porc:.1f}% de satisfacción simultánea ({num_modelos}/{total_ramas} ramas).",
            fg=color_res
        )

    def _dibujar_arbol_decision(
        self,
        x: float,
        y: float,
        nivel: int,
        variables: list[str],
        min_x: float,
        max_x: float,
        asignacion: dict[str, bool],
        evaluador_fn,
        alto_nivel: int
    ) -> None:
        var_actual = variables[nivel]
        nombre_prop = self.base.texto_de_simbolo(var_actual)
        es_ultimo = (nivel == len(variables) - 1)

        self._dibujar_nodo_decision(x, y, var_actual, nombre_prop)

        y_hijo = y + alto_nivel
        rango = (max_x - min_x) / 2
        x_izq = min_x + rango / 2
        x_der = min_x + rango + rango / 2

        asig_v = dict(asignacion)
        asig_v[var_actual] = True
        self._dibujar_arista_grafo(x, y, x_izq, y_hijo, f"{var_actual}=V", "#16A34A")

        if es_ultimo:
            valido_v, texto_v = evaluador_fn(asig_v)
            self._dibujar_nodo_hoja(x_izq, y_hijo, texto_v, valido_v)
        else:
            self._dibujar_arbol_decision(
                x_izq, y_hijo, nivel + 1, variables,
                min_x, min_x + rango, asig_v, evaluador_fn, alto_nivel
            )

        asig_f = dict(asignacion)
        asig_f[var_actual] = False
        self._dibujar_arista_grafo(x, y, x_der, y_hijo, f"{var_actual}=F", "#DC2626")

        if es_ultimo:
            valido_f, texto_f = evaluador_fn(asig_f)
            self._dibujar_nodo_hoja(x_der, y_hijo, texto_f, valido_f)
        else:
            self._dibujar_arbol_decision(
                x_der, y_hijo, nivel + 1, variables,
                min_x + rango, max_x, asig_f, evaluador_fn, alto_nivel
            )

    def _accion_dibujar_todas(self) -> None:
        self.canvas_grafo.delete("all")
        if not self.base.reglas:
            self.lbl_clasificacion.config(text="No hay reglas almacenadas en la base de conocimientos.")
            return

        ESPACIO_HOJA = 95
        ALTO_NIVEL = 105
        MARGEN_Y = 110
        SEPARACION_ENTRE_GRAFOS = 80

        offset_x = 40
        max_alto = 0
        total_grafos = 0

        self.modelos_grafo = []
        self.fallos_grafo = []

        for id_regla, regla in sorted(self.base.reglas.items()):
            esquema = self._obtener_esquema_seguro(regla)
            simbolos = re.findall(r"[a-zA-Z]\d*", esquema)
            variables = sorted(
                set(simbolos),
                key=lambda x: (
                    ALFABETO_PROPOSICIONES.index(x) if x in ALFABETO_PROPOSICIONES else 99,
                    x
                )
            )

            if not variables:
                continue

            total_grafos += 1
            num_vars = len(variables)
            total_hojas = 2 ** num_vars
            ancho_arbol = max(total_hojas * ESPACIO_HOJA, 260)
            alto_arbol = (num_vars + 1) * ALTO_NIVEL + MARGEN_Y + 50

            if alto_arbol > max_alto:
                max_alto = alto_arbol

            rx = offset_x + ancho_arbol / 2

            self.canvas_grafo.create_rectangle(
                offset_x, 20,
                offset_x + ancho_arbol, 54,
                fill="#F1F5F9", outline="#CBD5E1", width=1
            )
            self.canvas_grafo.create_text(
                rx, 37,
                text=f"REGLA [{id_regla}]: \"{regla['original'][:30]}\"",
                font=("Segoe UI", 9, "bold"),
                fill="#1E293B"
            )

            self._dibujar_nodo_capsula(
                rx, 75, f"[{id_regla}] {esquema}",
                bg="#1E293B", fg="#FFFFFF", ancho=min(ancho_arbol - 20, 210), alto=30
            )

            def ev_fn(asig: dict[str, bool], esq_local=esquema) -> tuple[bool, str]:
                ev = EvaluadorLogico(esq_local, asig)
                if ev.evaluar():
                    return True, "✓ MODELO"
                else:
                    return False, "✗ FALLO"

            self._dibujar_arbol_decision(
                x=rx,
                y=MARGEN_Y,
                nivel=0,
                variables=variables,
                min_x=offset_x + 10,
                max_x=offset_x + ancho_arbol - 10,
                asignacion={},
                evaluador_fn=ev_fn,
                alto_nivel=ALTO_NIVEL
            )

            line_x = offset_x + ancho_arbol + (SEPARACION_ENTRE_GRAFOS / 2)
            self.canvas_grafo.create_line(line_x, 20, line_x, max(alto_arbol, 550), fill="#CBD5E1", width=1, dash=(4, 4))

            offset_x += ancho_arbol + SEPARACION_ENTRE_GRAFOS

        ancho_total = max(offset_x, 950)
        alto_total = max(max_alto + 40, 600)
        self.canvas_grafo.config(scrollregion=(0, 0, ancho_total, alto_total))

        self.lbl_clasificacion.config(
            text=f"Mostrando {total_grafos} grafos de reglas juntos en paralelo. Desplázate horizontalmente (scroll) para verlos todos.",
            fg="#2563EB"
        )

    def _accion_dibujar_red(self) -> None:
        self.canvas_grafo.delete("all")
        if not self.base.reglas:
            self.lbl_clasificacion.config(text="No hay reglas almacenadas en la base de conocimientos.")
            return

        apariciones_prop: dict[str, list[str]] = {}
        for id_regla, r in sorted(self.base.reglas.items()):
            self._obtener_esquema_seguro(r)
            for p in r.get("simbolos", []):
                apariciones_prop.setdefault(p, []).append(id_regla)

        compartidas = {p: reglas for p, reglas in apariciones_prop.items() if len(reglas) > 1}

        MARGEN_X = 80
        MARGEN_Y = 80
        ALTO_FILA = 60

        props_ordenadas = sorted(
            self.base.catalogo_atomos.items(),
            key=lambda x: (
                ALFABETO_PROPOSICIONES.index(x[1]) if x[1] in ALFABETO_PROPOSICIONES else 99,
                x[1]
            )
        )
        reglas_ordenadas = sorted(self.base.reglas.items())

        total_filas = max(len(props_ordenadas), len(reglas_ordenadas))
        alto_total = max(total_filas * ALTO_FILA + MARGEN_Y * 2, 600)
        ancho_total = 1000

        self.canvas_grafo.config(scrollregion=(0, 0, ancho_total, alto_total))

        x_props = MARGEN_X + 130
        x_reglas = ancho_total - MARGEN_X - 160

        self.canvas_grafo.create_text(x_props, 35, text="PROPOSICIONES ATÓMICAS", font=("Segoe UI", 11, "bold"), fill="#1E293B")
        self.canvas_grafo.create_text(x_reglas, 35, text="REGLAS ALMACENADAS", font=("Segoe UI", 11, "bold"), fill="#1E293B")

        pos_props: dict[str, tuple[float, float]] = {}
        for idx, (prop, simb) in enumerate(props_ordenadas):
            y = MARGEN_Y + idx * ALTO_FILA
            pos_props[simb] = (x_props, y)
            es_comp = simb in compartidas
            bg = "#FEF3C7" if es_comp else "#FFFFFF"
            fg = "#92400E" if es_comp else "#1E293B"
            pref = "★ " if es_comp else ""
            self._dibujar_nodo_capsula(x_props, y, f"{pref}[{simb}] {prop[:26]}", bg=bg, fg=fg, ancho=230, alto=32)

        for idx, (id_regla, r) in enumerate(reglas_ordenadas):
            y = MARGEN_Y + idx * ALTO_FILA
            esq = self._obtener_esquema_seguro(r)
            self._dibujar_nodo_capsula(x_reglas, y, f"[{id_regla}] {esq}", bg="#EFF6FF", fg="#1D4ED8", ancho=240, alto=32)
            for simb in set(r.get("simbolos", [])):
                if simb in pos_props:
                    px, py = pos_props[simb]
                    color_linea = "#D97706" if simb in compartidas else "#94A3B8"
                    self.canvas_grafo.create_line(px + 115, py, x_reglas - 120, y, fill=color_linea, width=2)

        self.lbl_clasificacion.config(
            text=f"Red de conexión: {len(props_ordenadas)} proposiciones, {len(reglas_ordenadas)} reglas, {len(compartidas)} compartidas.",
            fg="#2563EB"
        )

    def _dibujar_nodo_capsula(
        self,
        x: float,
        y: float,
        texto: str,
        bg: str = "#FFFFFF",
        fg: str = "#1E293B",
        ancho: float = 200,
        alto: float = 32
    ) -> None:
        x1, y1 = x - ancho / 2, y - alto / 2
        x2, y2 = x + ancho / 2, y + alto / 2
        self.canvas_grafo.create_rectangle(x1, y1, x2, y2, fill=bg, outline="#94A3B8", width=1.5)
        self.canvas_grafo.create_text(x, y, text=texto, fill=fg, font=("Segoe UI", 9, "bold"))

    def _dibujar_nodo_decision(self, x: float, y: float, simbolo: str, desc: str) -> None:
        ancho, alto = 112, 34
        self.canvas_grafo.create_rectangle(
            x - ancho / 2, y - alto / 2, x + ancho / 2, y + alto / 2,
            fill="#FFFFFF", outline="#2563EB", width=2
        )
        etiqueta = f"{simbolo}: {desc[:12]}" if desc != simbolo else simbolo
        self.canvas_grafo.create_text(x, y, text=etiqueta, fill="#1E293B", font=("Segoe UI", 8, "bold"))

    def _dibujar_nodo_hoja(self, x: float, y: float, texto: str, valido: bool) -> None:
        ancho, alto = 104, 30
        bg = "#DCFCE7" if valido else "#FEE2E2"
        fg = "#166534" if valido else "#991B1B"
        borde = "#16A34A" if valido else "#DC2626"
        self.canvas_grafo.create_rectangle(
            x - ancho / 2, y - alto / 2, x + ancho / 2, y + alto / 2,
            fill=bg, outline=borde, width=1.5
        )
        self.canvas_grafo.create_text(x, y, text=texto, fill=fg, font=("Segoe UI", 8, "bold"))

    def _dibujar_arista_grafo(self, x1: float, y1: float, x2: float, y2: float, etiqueta: str, color: str) -> None:
        self.canvas_grafo.create_line(x1, y1 + 17, x2, y2 - 15, fill=color, width=1.8)
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2
        self.canvas_grafo.create_text(mx, my, text=etiqueta, fill=color, font=("Segoe UI", 8, "bold"))

    # ----------------- VISTA 4: ENCADENAMIENTO HACIA ADELANTE
    def _crear_vista_encadenamiento_adelante(self) -> None:
        contenedor = tk.Frame(self.tab_adelante, bg=self.COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        card_top = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_top.pack(fill="x", pady=(0, 15), ipady=10, ipadx=10)

        tk.Label(
            card_top,
            text="ENCADENAMIENTO HACIA ADELANTE (DEDUCCIÓN A PARTIR DE HECHOS INICIALES)",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        ).pack(anchor="w", padx=15, pady=(5, 4))

        self.lbl_atomos_disponibles = tk.Label(
            card_top,
            text="Catálogo: carga o agrega reglas para ver los átomos disponibles.",
            font=("Segoe UI", 9),
            bg=self.COLOR_TARJETA,
            fg="#475569",
            justify="left",
            wraplength=980,
        )
        self.lbl_atomos_disponibles.pack(anchor="w", padx=15, pady=(0, 8))

        bar = tk.Frame(card_top, bg=self.COLOR_TARJETA)
        bar.pack(fill="x", padx=15, pady=5)

        tk.Label(
            bar,
            text="Hechos iniciales (separados por coma):",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
        ).pack(side="left", padx=(0, 10))

        self.entry_hechos = ttk.Entry(bar, font=("Segoe UI", 11))
        self.entry_hechos.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 10))
        self.entry_hechos.insert(0, "como dona, como ensalada")
        self.entry_hechos.bind("<Return>", lambda e: self._accion_encadenar_adelante())

        ttk.Button(
            bar,
            text="▶️ Ejecutar Deducción",
            style="BotonVerde.TButton",
            command=self._accion_encadenar_adelante,
        ).pack(side="right")

        card_res = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_res.pack(fill="both", expand=True, ipady=10, ipadx=10)

        tk.Label(
            card_res,
            text="ORDEN DE DISPARO DE REGLAS Y HECHOS DEDUCIDOS:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        ).pack(anchor="w", padx=15, pady=(8, 4))

        self.txt_adelante = tk.Text(
            card_res,
            wrap="word",
            font=("Consolas", 10),
            bg="#F8FAFC",
            bd=1,
            relief="sunken",
        )
        self.txt_adelante.pack(fill="both", expand=True, padx=15, pady=(4, 15))
        self.txt_adelante.insert(
            "1.0",
            "Ingresa hechos iniciales (por ejemplo: 'como dona, como ensalada' o 'p, r') y pulsa 'Ejecutar Deducción'.",
        )
        self.txt_adelante.config(state="disabled")

        self._refrescar_ayuda_atomos()

    def _refrescar_ayuda_atomos(self) -> None:
        if not hasattr(self, "lbl_atomos_disponibles"):
            return
        if not self.base.catalogo_atomos:
            self.lbl_atomos_disponibles.config(
                text="Catálogo vacío: agrega reglas en la pestaña 1 o carga 'reglas.json' en la pestaña 2."
            )
            return

        items = [
            f"{simb} = '{prop}'"
            for prop, simb in sorted(
                self.base.catalogo_atomos.items(),
                key=lambda x: (
                    ALFABETO_PROPOSICIONES.index(x[1]) if x[1] in ALFABETO_PROPOSICIONES else 99,
                    x[1],
                ),
            )
        ]
        self.lbl_atomos_disponibles.config(text="Átomos disponibles:  " + "  |  ".join(items))

    def _accion_encadenar_adelante(self) -> None:
        self._refrescar_ayuda_atomos()
        raw = self.entry_hechos.get().strip()
        if not raw:
            messagebox.showwarning("Atención", "Ingresa al menos un hecho inicial.")
            return

        hechos_lista = [h.strip() for h in raw.split(",") if h.strip()]
        motor = EncadenamientoAdelante(self.base)
        res = motor.ejecutar(hechos_lista)

        lineas: list[str] = []
        if res["no_reconocidos"]:
            lineas.append(f"⚠️ Hechos no reconocidos: {', '.join(res['no_reconocidos'])}\n")

        lineas.append("ORDEN DE DISPARO DE REGLAS:")
        if not res["pasos"]:
            lineas.append("  • No se disparó ninguna regla con los hechos proporcionados.")
        else:
            for p in res["pasos"]:
                val_txt = "V" if p["consecuente_valor"] else "F"
                lineas.append(
                    f"  Paso {p['paso']}: {p['resumen']}  ('{p['consecuente_texto']}' = {val_txt})"
                )

        lineas.append("\nHECHOS FINALES CONOCIDOS:")
        for simb, val in sorted(
            res["hechos_finales"].items(),
            key=lambda x: (
                ALFABETO_PROPOSICIONES.index(x[0]) if x[0] in ALFABETO_PROPOSICIONES else 99,
                x[0],
            ),
        ):
            desc = self.base.texto_de_simbolo(simb)
            estado = "V (Verdadero)" if val else "F (Falso)"
            lineas.append(f"  • {simb} ('{desc}') -> {estado}")

        self.txt_adelante.config(state="normal")
        self.txt_adelante.delete("1.0", tk.END)
        self.txt_adelante.insert("1.0", "\n".join(lineas))
        self.txt_adelante.config(state="disabled")

    # ----------------- VISTA 5: ENCADENAMIENTO HACIA ATRÁS
    def _crear_vista_encadenamiento_atras(self) -> None:
        contenedor = tk.Frame(self.tab_atras, bg=self.COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        card_top = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_top.pack(fill="x", pady=(0, 15), ipady=10, ipadx=10)

        tk.Label(
            card_top,
            text="ENCADENAMIENTO HACIA ATRÁS (DEMOSTRACIÓN DE META Y SUBMETAS)",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        ).pack(anchor="w", padx=15, pady=(5, 4))

        tk.Label(
            card_top,
            text="Escribe una META (ej. '¿subire de peso?', 'subire de peso' o 'q') y opcionalmente los hechos conocidos:",
            font=("Segoe UI", 9),
            bg=self.COLOR_TARJETA,
            fg="#475569",
        ).pack(anchor="w", padx=15, pady=(0, 8))

        fila1 = tk.Frame(card_top, bg=self.COLOR_TARJETA)
        fila1.pack(fill="x", padx=15, pady=4)

        tk.Label(
            fila1,
            text="Meta a demostrar:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            width=18,
            anchor="w",
        ).pack(side="left")

        self.entry_meta = ttk.Entry(fila1, font=("Segoe UI", 11))
        self.entry_meta.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 10))
        self.entry_meta.insert(0, "¿subire de peso?")
        self.entry_meta.bind("<Return>", lambda e: self._accion_encadenar_atras())

        ttk.Button(
            fila1,
            text="🔍 Demostrar Meta",
            style="BotonPrimario.TButton",
            command=self._accion_encadenar_atras,
        ).pack(side="right")

        fila2 = tk.Frame(card_top, bg=self.COLOR_TARJETA)
        fila2.pack(fill="x", padx=15, pady=4)

        tk.Label(
            fila2,
            text="Hechos conocidos:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            width=18,
            anchor="w",
        ).pack(side="left")

        self.entry_hechos_atras = ttk.Entry(fila2, font=("Segoe UI", 10))
        self.entry_hechos_atras.pack(side="left", fill="x", expand=True, ipady=4)
        self.entry_hechos_atras.insert(0, "como dona")
        self.entry_hechos_atras.bind("<Return>", lambda e: self._accion_encadenar_atras())

        card_res = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_res.pack(fill="both", expand=True, ipady=10, ipadx=10)

        self.lbl_veredicto_atras = tk.Label(
            card_res,
            text="CADENA DE REGLAS Y SUBMETAS:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        )
        self.lbl_veredicto_atras.pack(anchor="w", padx=15, pady=(8, 4))

        self.txt_atras = tk.Text(
            card_res,
            wrap="word",
            font=("Consolas", 10),
            bg="#F8FAFC",
            bd=1,
            relief="sunken",
        )
        self.txt_atras.pack(fill="both", expand=True, padx=15, pady=(4, 15))
        self.txt_atras.insert(
            "1.0",
            "Ingresa una meta y los hechos conocidos, luego presiona 'Demostrar Meta'.",
        )
        self.txt_atras.config(state="disabled")

    def _accion_encadenar_atras(self) -> None:
        meta_raw = self.entry_meta.get().strip()
        if not meta_raw:
            messagebox.showwarning("Atención", "Ingresa una meta para intentar demostrarla.")
            return

        hechos_raw = self.entry_hechos_atras.get().strip()
        hechos = [h.strip() for h in hechos_raw.split(",") if h.strip()] if hechos_raw else []

        motor = EncadenamientoAtras(self.base)
        res = motor.ejecutar(meta_raw, hechos)

        if res["demostrable"]:
            self.lbl_veredicto_atras.config(
                text="RESULTADO: SÍ SE PUEDE DEMOSTRAR — CADENA DE REGLAS Y SUBMETAS:",
                fg=self.COLOR_VERDE,
            )
        else:
            self.lbl_veredicto_atras.config(
                text="RESULTADO: NO SE PUEDE DEMOSTRAR — CADENA DE REGLAS Y SUBMETAS:",
                fg=self.COLOR_ROJO,
            )

        lineas: list[str] = []
        if res["meta_simbolo"]:
            val_txt = "V" if res["meta_valor"] else "F"
            lineas.append(f"Meta evaluada: {res['meta_simbolo']} ('{res['meta_texto']}') = {val_txt}\n")
        if res["no_reconocidos"]:
            lineas.append(f"⚠️ Hechos no reconocidos: {', '.join(res['no_reconocidos'])}\n")

        lineas.extend(res["cadena"] or ["(Sin pasos registrados)"])

        self.txt_atras.config(state="normal")
        self.txt_atras.delete("1.0", tk.END)
        self.txt_atras.insert("1.0", "\n".join(lineas))
        self.txt_atras.config(state="disabled")

    # ----------------- VISTA 6: INTERFAZ DE VOZ
    def _crear_vista_voz(self) -> None:
        contenedor = tk.Frame(self.tab_voz, bg=self.COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        card_top = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_top.pack(fill="x", pady=(0, 15), ipady=10, ipadx=10)

        tk.Label(
            card_top,
            text="INTERFAZ DE VOZ (DICTADO POR MICRÓFONO Y RESPUESTA HABLADA)",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        ).pack(anchor="w", padx=15, pady=(5, 4))

        estado_inicial = (
            "Listo para escuchar o leer resultados."
            if self.voz is not None
            else "Módulo voz.py no encontrado (puedes probar texto y respuesta cuando esté listo)."
        )
        self.lbl_estado_voz = tk.Label(
            card_top,
            text=f"Estado: {estado_inicial}",
            font=("Segoe UI", 9, "italic"),
            bg=self.COLOR_TARJETA,
            fg="#475569",
        )
        self.lbl_estado_voz.pack(anchor="w", padx=15, pady=(0, 8))

        fila_modo = tk.Frame(card_top, bg=self.COLOR_TARJETA)
        fila_modo.pack(fill="x", padx=15, pady=4)

        tk.Label(
            fila_modo,
            text="Modo de acción:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
        ).pack(side="left", padx=(0, 8))

        self.combo_modo_voz = ttk.Combobox(
            fila_modo,
            state="readonly",
            width=34,
            font=("Segoe UI", 10),
            values=[
                "Encadenamiento Atrás (Meta)",
                "Encadenamiento Adelante (Hechos)",
                "Agregar Nueva Regla",
            ],
        )
        self.combo_modo_voz.current(0)
        self.combo_modo_voz.pack(side="left", padx=(0, 15))

        self.var_leer_auto = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            fila_modo,
            text="Leer respuesta en voz alta",
            variable=self.var_leer_auto,
        ).pack(side="left")

        fila_texto = tk.Frame(card_top, bg=self.COLOR_TARJETA)
        fila_texto.pack(fill="x", padx=15, pady=8)

        self.entry_voz = ttk.Entry(fila_texto, font=("Segoe UI", 11))
        self.entry_voz.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 10))
        self.entry_voz.insert(0, "¿subire de peso?")
        self.entry_voz.bind("<Return>", lambda e: self._accion_procesar_voz())

        ttk.Button(
            fila_texto,
            text="🎤 Hablar",
            style="BotonVerde.TButton",
            command=self._accion_escuchar_voz,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            fila_texto,
            text="⚡ Procesar Texto",
            style="BotonPrimario.TButton",
            command=self._accion_procesar_voz,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            fila_texto,
            text="🔊 Leer Respuesta",
            command=self._accion_leer_respuesta_voz,
        ).pack(side="right")

        card_res = tk.Frame(contenedor, bg=self.COLOR_TARJETA, bd=1, relief="solid")
        card_res.pack(fill="both", expand=True, ipady=10, ipadx=10)

        tk.Label(
            card_res,
            text="TRANSCRIPCIÓN Y RESPUESTA DEL MOTOR LÓGICO:",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_PRIMARIO,
        ).pack(anchor="w", padx=15, pady=(8, 4))

        self.txt_voz = tk.Text(
            card_res,
            wrap="word",
            font=("Consolas", 10),
            bg="#F8FAFC",
            bd=1,
            relief="sunken",
        )
        self.txt_voz.pack(fill="both", expand=True, padx=15, pady=(4, 15))
        self.txt_voz.insert(
            "1.0",
            "Pulsa '🎤 Hablar' para dictar o edita el texto y presiona '⚡ Procesar Texto'.",
        )
        self.txt_voz.config(state="disabled")

    def _set_estado_voz(self, msg: str) -> None:
        self.after(0, lambda: self.lbl_estado_voz.config(text=f"Estado: {msg}"))

    def _accion_escuchar_voz(self) -> None:
        if self.voz is None:
            messagebox.showwarning("Voz", "Crea el archivo voz.py para habilitar la captura por micrófono.")
            return
        self.voz.escuchar_async(
            on_estado=self._set_estado_voz,
            on_resultado=lambda texto: self.after(0, lambda: self._recibir_transcripcion_voz(texto)),
            on_error=lambda err: self.after(0, lambda: messagebox.showwarning("Voz", err)),
        )

    def _recibir_transcripcion_voz(self, texto: str) -> None:
        self.entry_voz.delete(0, tk.END)
        self.entry_voz.insert(0, texto)
        self._accion_procesar_voz()

    def _accion_procesar_voz(self) -> None:
        texto = self.entry_voz.get().strip()
        if not texto:
            messagebox.showwarning("Atención", "Dicta o escribe un enunciado primero.")
            return

        modo = self.combo_modo_voz.get()
        salida: list[str] = [f"Entrada detectada: \"{texto}\"\n"]
        hablar_txt = ""

        if "Atrás" in modo:
            hechos_base = [
                h.strip()
                for h in getattr(self, "entry_hechos_atras", tk.Entry()).get().split(",")
                if h.strip()
            ] if hasattr(self, "entry_hechos_atras") else []
            motor = EncadenamientoAtras(self.base)
            res = motor.ejecutar(texto, hechos_base)
            meta_desc = res["meta_texto"] or texto
            if res["demostrable"]:
                salida.append("RESULTADO: SÍ SE PUEDE DEMOSTRAR\n")
                hablar_txt = f"Sí se puede demostrar la meta {meta_desc}."
            else:
                salida.append("RESULTADO: NO SE PUEDE DEMOSTRAR\n")
                hablar_txt = f"No se puede demostrar la meta {meta_desc}."
            salida.extend(res["cadena"] or [])

        elif "Adelante" in modo:
            hechos = [h.strip() for h in texto.split(",") if h.strip()]
            motor = EncadenamientoAdelante(self.base)
            res = motor.ejecutar(hechos)
            if res["pasos"]:
                salida.append("REGLAS DISPARADAS:")
                for p in res["pasos"]:
                    salida.append(f"  • {p['resumen']} ('{p['consecuente_texto']}')")
                conclusiones = ", ".join(p["consecuente_texto"] for p in res["pasos"])
                hablar_txt = f"Se dedujo: {conclusiones}."
            else:
                salida.append("No se disparó ninguna regla con esos hechos.")
                hablar_txt = "No se pudo deducir ninguna regla nueva con esos hechos."

        else:
            parser = ParserLogico(self.base)
            res = parser.analizar(texto)
            if not res["proposiciones"]:
                salida.append("No se detectaron proposiciones válidas.")
                hablar_txt = "No detecté proposiciones válidas en esa regla."
            else:
                iguales = self.base.comparar_regla(res["proposiciones"], res["negadas"])
                if iguales:
                    salida.append(f"Regla duplicada (ya existe en {', '.join(iguales)}).")
                    hablar_txt = "Esa regla ya existe en la base de conocimiento."
                else:
                    id_r = self.base.generar_id()
                    self.base.almacenar(
                        id_r,
                        {
                            "original": texto,
                            "esquema": res["esquema"],
                            "tipo_esquema": res["tipo_esquema"],
                            "conectores": res["conectores"],
                            "proposiciones": res["proposiciones"],
                            "negadas": res["negadas"],
                            "simbolos": res["simbolos"],
                            "posiciones": res["posiciones"],
                        },
                    )
                    self.actualizar_tablas()
                    self.actualizar_selector_arbol()
                    salida.append(f"Regla [{id_r}] almacenada: {res['esquema']}")
                    hablar_txt = f"Regla {id_r} guardada con esquema {res['esquema']}."

        self.txt_voz.config(state="normal")
        self.txt_voz.delete("1.0", tk.END)
        self.txt_voz.insert("1.0", "\n".join(salida))
        self.txt_voz.config(state="disabled")

        self._ultimo_resumen_hablado = hablar_txt
        if self.voz is not None and self.var_leer_auto.get() and hablar_txt:
            self.voz.hablar(hablar_txt, on_error=self._set_estado_voz)

    def _accion_leer_respuesta_voz(self) -> None:
        if self.voz is None:
            messagebox.showwarning("Voz", "Crea el archivo voz.py para habilitar la respuesta hablada.")
            return
        if self._ultimo_resumen_hablado:
            self.voz.hablar(self._ultimo_resumen_hablado, on_error=self._set_estado_voz)
        else:
            contenido = self.txt_voz.get("1.0", tk.END).strip()
            if contenido:
                self.voz.hablar(contenido[:300], on_error=self._set_estado_voz)


if __name__ == "__main__":
    app = AppGraficaSistemasExpertos()
    app.mainloop()
