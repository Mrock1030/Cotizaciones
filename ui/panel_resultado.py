# ui/panel_resultados.py
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import scrolledtext, messagebox
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
import numpy as np

class PanelResultados:
    def __init__(self, parent):
        self.parent = parent
        self.resultados_actuales = {}
        self.figuras_graficos = []
        
        # Variables de paginación
        self.pagina_actual = 1
        self.registros_por_pagina = 50
        self.df_resultados = None
        self.tree = None
        self.lbl_paginacion = None
        self.btn_prev = None
        self.btn_next = None
        
        self.crear_widgets()
    
    def crear_widgets(self):
        """Crea los widgets del panel de resultados"""
        # Frame principal con notebook
        self.frame = ttk.Frame(self.parent)
        
        # Notebook para múltiples pestañas
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Bind para cambiar entre pestañas
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
        
        # Frame para mensaje inicial
        self.frame_inicial = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_inicial, text="Resultados")
        
        lbl_inicial = ttk.Label(
            self.frame_inicial,
            text="🎯 Realiza una búsqueda para ver resultados aquí",
            font=('Segoe UI', 12),
            bootstyle="secondary"
        )
        lbl_inicial.pack(expand=True, pady=100)
        
        # Barra de herramientas
        self.crear_barra_herramientas()
    
    def crear_barra_herramientas(self):
        """Crea la barra de herramientas"""
        self.toolbar = ttk.Frame(self.frame, style='TFrame')
        self.toolbar = ttk.Frame(self.frame)
        self.toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        # Botones
        self.btn_exportar = ttk.Button(
            self.toolbar,
            text="📤 Exportar",
            command=self.exportar_resultados,
            state='disabled',
            bootstyle="success-outline"
        )
        self.btn_exportar.pack(side=tk.LEFT, padx=2)
        
        self.btn_grafico = ttk.Button(
            self.toolbar,
            text="📊 Gráfico",
            command=self.mostrar_grafico,
            state='disabled',
            bootstyle="info-outline"
        )
        self.btn_grafico.pack(side=tk.LEFT, padx=2)
        
        self.btn_estadisticas = ttk.Button(
            self.toolbar,
            text="📈 Estadísticas",
            command=self.mostrar_estadisticas,
            state='disabled',
            bootstyle="info-outline"
        )
        self.btn_estadisticas.pack(side=tk.LEFT, padx=2)
        
        self.btn_limpiar = ttk.Button(
            self.toolbar,
            text="🗑️ Limpiar",
            command=self.limpiar_resultados,
            bootstyle="danger-outline"
        )
        self.btn_limpiar.pack(side=tk.LEFT, padx=2)
        
        # Contador de resultados
        self.lbl_contador = ttk.Label(
            self.toolbar,
            text="0 resultados",
            bootstyle="secondary"
        )
        self.lbl_contador.pack(side=tk.RIGHT, padx=10, pady=5)
    
    def mostrar_resultados(self, resultados: dict):
        """Muestra los resultados en el notebook"""
        # Limpiar resultados anteriores
        self.limpiar_resultados()
        
        if not resultados:
            self.mostrar_sin_resultados()
            return
        
        self.resultados_actuales = resultados
        
        # Combinar todos los resultados en un único DataFrame
        dfs = []
        for hoja, df in resultados.items():
            if len(df) > 0:
                # Asegurar que la columna Hoja existe
                df_temp = df.copy()
                if 'Hoja' not in df_temp.columns:
                    df_temp.insert(0, 'Hoja', hoja)
                dfs.append(df_temp)
        
        if not dfs:
            self.mostrar_sin_resultados()
            return
            
        # Concatenar todos los dataframes
        df_unificado = pd.concat(dfs, ignore_index=True)
        
        # Reordenar columnas para priorizar: Palabra encontrada (Producto), Hoja, Autor, Fecha
        cols = list(df_unificado.columns)
        cols_prioritarias = []
        
        # 1. Producto/Descripción (Palabra encontrada)
        col_producto = next((c for c in cols if any(x in c.lower() for x in ['producto', 'descripcion', 'item', 'detalle', 'nombre'])), None)
        if col_producto:
            cols_prioritarias.append(col_producto)
            
        # 2. Hoja
        if 'Hoja' in cols:
            cols_prioritarias.append('Hoja')
            
        # 3. Autor y Fecha
        col_autor = next((c for c in cols if any(x in c.lower() for x in ['usuario', 'user', 'autor', 'editor'])), None)
        if col_autor and col_autor not in cols_prioritarias:
            cols_prioritarias.append(col_autor)
            
        col_fecha = next((c for c in cols if any(x in c.lower() for x in ['fecha', 'date', 'time', 'creado', 'modificado'])), None)
        if col_fecha and col_fecha not in cols_prioritarias:
            cols_prioritarias.append(col_fecha)
            
        # Resto de columnas
        otras_cols = [c for c in cols if c not in cols_prioritarias]
        df_final = df_unificado[cols_prioritarias + otras_cols]
        
        # Guardar DataFrame completo para paginación
        self.df_resultados = df_final
        self.pagina_actual = 1
        
        # Mostrar en una única pestaña
        self.crear_tab_resultados("Resultados", df_final)
        
        # Actualizar contador
        self.lbl_contador.config(
            text=f"📊 {len(df_final)} resultados encontrados",
            bootstyle="success"
        )
        
        # Habilitar botones
        self.btn_exportar.config(state='normal')
        self.btn_grafico.config(state='normal')
        self.btn_estadisticas.config(state='normal')
    
    def crear_tab_resultados(self, nombre_hoja: str, dataframe: pd.DataFrame):
        """Crea una pestaña con resultados de una hoja"""
        # Frame para la pestaña (usar estilo por defecto que es background)
        tab_frame = ttk.Frame(self.notebook)
        
        # Frame con scrollbars
        container = ttk.Frame(tab_frame)
        container.pack(fill=tk.BOTH, expand=True)
        
        # Treeview para mostrar datos
        tree = ttk.Treeview(container, show='headings', selectmode='extended')
        
        # Configurar scrollbars
        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(tab_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Pack widgets
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree = tree  # Guardar referencia
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Configurar columnas
        columnas = list(dataframe.columns)
        tree["columns"] = columnas
        
        # Configurar encabezados y anchos
        for col in columnas:
            # Nombre corto para encabezado
            nombre_corto = col[:20] + "..." if len(col) > 20 else col
            
            tree.heading(col, text=nombre_corto,
                        command=lambda c=col: self.ordenar_columna(tree, c))
            
            # Ancho basado en contenido
            ancho_col = max(
                min(len(col) * 10, 200),
                dataframe[col].astype(str).str.len().max() * 8 if not dataframe.empty else 100
            )
            tree.column(col, width=int(ancho_col), minwidth=50)
        
        # Agregar tooltip para filas
        tree.bind("<Motion>", lambda e: self.mostrar_tooltip(tree, e))
        
        # Agregar pestaña al notebook
        self.notebook.add(tab_frame, text=f"{nombre_hoja} ({len(dataframe)})")
        
        # Guardar referencia al árbol
        setattr(tab_frame, "treeview", tree)
        
        # Frame de paginación
        self.crear_controles_paginacion(tab_frame)
        
        # Cargar primera página
        self.actualizar_tabla()

    def crear_controles_paginacion(self, parent):
        """Crea los controles de paginación"""
        frame_pag = ttk.Frame(parent)
        frame_pag.pack(fill=tk.X, padx=5, pady=5)
        
        # Contenedor centrado
        container = ttk.Frame(frame_pag)
        container.pack(anchor=tk.CENTER)
        
        self.btn_prev = ttk.Button(container, text="◀ Anterior", 
                                 command=lambda: self.cambiar_pagina(-1),
                                 bootstyle="outline")
        self.btn_prev.pack(side=tk.LEFT, padx=5)
        
        self.lbl_paginacion = ttk.Label(container, text="Página 1", font=('Segoe UI', 10))
        self.lbl_paginacion.pack(side=tk.LEFT, padx=15)
        
        self.btn_next = ttk.Button(container, text="Siguiente ▶", 
                                 command=lambda: self.cambiar_pagina(1),
                                 bootstyle="outline")
        self.btn_next.pack(side=tk.LEFT, padx=5)

    def cambiar_pagina(self, delta):
        """Cambia la página actual"""
        self.pagina_actual += delta
        self.actualizar_tabla()

    def actualizar_tabla(self):
        """Actualiza la tabla con los datos de la página actual"""
        if self.df_resultados is None or self.tree is None:
            return
            
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Calcular slice
        total_registros = len(self.df_resultados)
        total_paginas = max(1, (total_registros + self.registros_por_pagina - 1) // self.registros_por_pagina)
        
        # Asegurar límites de página
        self.pagina_actual = max(1, min(self.pagina_actual, total_paginas))
        
        inicio = (self.pagina_actual - 1) * self.registros_por_pagina
        fin = min(inicio + self.registros_por_pagina, total_registros)
        
        subset = self.df_resultados.iloc[inicio:fin]
        
        # Insertar datos
        for i, row in subset.iterrows():
            valores = []
            for val in row:
                if pd.isna(val):
                    valores.append("")
                elif isinstance(val, pd.Timestamp):
                    valores.append(val.strftime('%Y-%m-%d %H:%M'))
                else:
                    valores.append(str(val)[:100])
            self.tree.insert("", "end", values=valores)
            
        # Actualizar controles
        self.lbl_paginacion.config(text=f"Página {self.pagina_actual} de {total_paginas} ({total_registros} registros)")
        
        self.btn_prev.config(state='normal' if self.pagina_actual > 1 else 'disabled')
        self.btn_next.config(state='normal' if self.pagina_actual < total_paginas else 'disabled')
    
    def ordenar_columna(self, tree, columna):
        """Ordena el treeview por columna"""
        # Obtener datos actuales
        items = [(tree.set(child, columna), child) for child in tree.get_children('')]
        
        # Determinar orden actual y alternar
        reverse = tree.heading(columna, "option", "direction") == "ascending"
        tree.heading(columna, option="direction", value="descending" if reverse else "ascending")
        
        # Ordenar
        items.sort(reverse=reverse)
        
        # Reorganizar items
        for index, (_, child) in enumerate(items):
            tree.move(child, '', index)
    
    def mostrar_tooltip(self, tree, event):
        """Muestra tooltip con información completa de la celda"""
        # Limpiar tooltips anteriores
        for item in tree.get_children():
            tree.item(item, tags=())
        
        # Obtener ítem bajo el cursor
        item = tree.identify_row(event.y)
        col = tree.identify_column(event.x)
        
        if item and col:
            # Resaltar fila
            tree.item(item, tags=('selected',))
            tree.tag_configure('selected', background='#e8f4f8')
        # Esta función originalmente resaltaba la fila bajo el cursor.
        # Los temas de ttkbootstrap a menudo manejan el resaltado (hover),
        # y el color de fondo codificado ('#e8f4f8') no funciona bien en temas oscuros.
        # Se deja el método por si se quiere implementar un tooltip real en el futuro,
        # pero la funcionalidad de resaltado se ha eliminado para mantener la consistencia
        # visual del tema.
        pass
    
    def mostrar_sin_resultados(self):
        """Muestra mensaje cuando no hay resultados"""
        self.lbl_contador.config(text="0 resultados", bootstyle="danger")
        
        # Limpiar pestañas existentes
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        
        # Crear pestaña de "sin resultados"
        frame_vacio = ttk.Frame(self.notebook)
        self.notebook.add(frame_vacio, text="Sin resultados")
        
        ttk.Label(
            frame_vacio,
            text="❌ No se encontraron resultados para la búsqueda",
            font=('Segoe UI', 11),
            bootstyle="danger"
        ).pack(expand=True, pady=100)
    
    def exportar_resultados(self):
        """Exporta los resultados actuales"""
        if not self.resultados_actuales:
            messagebox.showwarning("Exportar", "No hay resultados para exportar")
            return
        
        # Esta funcionalidad se implementará en la ventana principal
        # Aquí solo mostramos un mensaje
        messagebox.showinfo(
            "Exportar",
            f"Listo para exportar {sum(len(df) for df in self.resultados_actuales.values())} registros\n"
            "Use el menú Archivo → Exportar para continuar"
        )
    
    def mostrar_grafico(self):
        """Muestra ventana de gráficos"""
        if not self.resultados_actuales:
            return
        
        # Obtener hoja activa
        tab_index = self.notebook.index(self.notebook.select())
        if tab_index < 0:
            return
        
        tab = self.notebook.nametowidget(self.notebook.tabs()[tab_index])
        if not hasattr(tab, 'treeview'):
            return
        
        # Crear ventana de gráficos
        self.crear_ventana_graficos(tab)
    
    def crear_ventana_graficos(self, tab):
        """Crea ventana para seleccionar tipo de gráfico"""
        ventana = tk.Toplevel(self.parent)
        ventana.title("Crear Gráfico")
        ventana.geometry("400x300")
        ventana.transient(self.parent)
        
        # Frame principal
        frame = ttk.Frame(ventana, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="📊 Seleccionar Tipo de Gráfico",
                 font=('Segoe UI', 12, 'bold')).pack(pady=(0, 20))
        
        # Opciones de gráfico
        opciones = [
            ("Barras", "bar"),
            ("Líneas", "line"),
            ("Dispersión", "scatter"),
            ("Pastel", "pie"),
            ("Histograma", "hist")
        ]
        
        self.tipo_grafico = tk.StringVar(value="bar")
        
        for texto, valor in opciones:
            rb = ttk.Radiobutton(frame, text=texto, variable=self.tipo_grafico, value=valor)
            rb.pack(anchor='w', pady=5)
        
        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame, text="Crear Gráfico",
                  command=lambda: self.generar_grafico(ventana, tab)).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Cancelar",
                  command=ventana.destroy).pack(side=tk.RIGHT)
    
    def generar_grafico(self, ventana, tab):
        """Genera el gráfico seleccionado"""
        ventana.destroy()
        
        # Aquí implementarías la generación del gráfico
        # Por ahora mostramos un mensaje
        messagebox.showinfo(
            "Gráfico",
            f"Generando gráfico tipo: {self.tipo_grafico.get()}\n"
            "Esta funcionalidad está en desarrollo"
        )
    
    def mostrar_estadisticas(self):
        """Muestra estadísticas de los resultados actuales"""
        if not self.resultados_actuales:
            return
        
        # Crear ventana de estadísticas
        ventana = tk.Toplevel(self.parent)
        ventana.title("Estadísticas")
        ventana.geometry("600x500")
        
        # Notebook para estadísticas
        notebook = ttk.Notebook(ventana)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for hoja, df in self.resultados_actuales.items():
            if len(df) > 0:
                self.crear_tab_estadisticas(notebook, hoja, df)
    
    def crear_tab_estadisticas(self, notebook, hoja, df):
        """Crea pestaña con estadísticas"""
        frame = ttk.Frame(notebook)
        
        # Text widget con scroll
        text = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=25)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Insertar estadísticas
        estadisticas = self.calcular_estadisticas(df)
        text.insert(tk.END, estadisticas)
        text.config(state='disabled')
        
        notebook.add(frame, text=hoja)
    
    def calcular_estadisticas(self, df):
        """Calcula estadísticas del DataFrame"""
        stats = []
        stats.append("=" * 60)
        stats.append(f"ESTADÍSTICAS DEL DATA FRAME")
        stats.append("=" * 60)
        stats.append(f"\n📊 Resumen General:")
        stats.append(f"   • Total de registros: {len(df):,}")
        stats.append(f"   • Total de columnas: {len(df.columns)}")
        stats.append(f"   • Celdas vacías: {df.isna().sum().sum():,}")
        
        stats.append(f"\n📈 Columnas Numéricas:")
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            stats.append(f"\n   {col}:")
            stats.append(f"     • Mínimo: {df[col].min():.2f}")
            stats.append(f"     • Máximo: {df[col].max():.2f}")
            stats.append(f"     • Promedio: {df[col].mean():.2f}")
            stats.append(f"     • Mediana: {df[col].median():.2f}")
        
        stats.append(f"\n📅 Columnas de Fecha:")
        date_cols = df.select_dtypes(include=['datetime']).columns
        for col in date_cols:
            if df[col].notna().any():
                stats.append(f"\n   {col}:")
                stats.append(f"     • Más antigua: {df[col].min().strftime('%Y-%m-%d')}")
                stats.append(f"     • Más reciente: {df[col].max().strftime('%Y-%m-%d')}")
                stats.append(f"     • Rango: {(df[col].max() - df[col].min()).days} días")
        
        return "\n".join(stats)
    
    def on_tab_change(self, event):
        """Evento al cambiar de pestaña"""
        pass
    
    def limpiar_resultados(self):
        """Limpia todos los resultados"""
        self.resultados_actuales = {}
        self.df_resultados = None
        
        # Eliminar todas las pestañas
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
            
        # Resetear contador
        self.lbl_contador.config(text="0 resultados", bootstyle="secondary")
        
        # Deshabilitar botones
        self.btn_exportar.config(state='disabled')
        self.btn_grafico.config(state='disabled')
        self.btn_estadisticas.config(state='disabled')

    def pack(self, **kwargs):
        """Permite empaquetar el frame principal desde fuera"""
        self.frame.pack(**kwargs)