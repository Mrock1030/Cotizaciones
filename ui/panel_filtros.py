# ui/panel_filtros.py
import tkinter as tk
from tkinter import ttk, StringVar, DoubleVar, BooleanVar
from datetime import datetime, timedelta
import pandas as pd

class PanelFiltros:
    def __init__(self, parent, callback_aplicar):
        self.parent = parent
        self.callback_aplicar = callback_aplicar
        self.buscador = None
        self.columnas_disponibles = []
        
        self.crear_widgets()
    
    def crear_widgets(self):
        """Crea los widgets del panel de filtros"""
        # Frame principal con scroll
        self.frame = ttk.Frame(self.parent)
        
        # Canvas con scrollbar
        self.canvas = tk.Canvas(self.frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empacar widgets
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título del panel
        ttk.Label(self.scrollable_frame, 
                 text="⚙ FILTROS AVANZADOS",
                 font=('Segoe UI', 11, 'bold')).pack(pady=(0, 15), anchor='w')
        
        # Sección: Filtros por Fecha
        self.crear_seccion_fechas()
        
        # Separador
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=15)
        
        # Sección: Filtros por Precio
        self.crear_seccion_precios()
        
        # Separador
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=15)
        
        # Sección: Filtros por Columnas Específicas
        self.crear_seccion_columnas()
        
        # Botones de acción
        self.crear_botones_accion()
    
    def crear_seccion_fechas(self):
        """Crea la sección de filtros por fecha"""
        frame = ttk.LabelFrame(self.scrollable_frame, text="📅 Filtros por Fecha", padding=10)
        frame.pack(fill=tk.X, pady=(0, 10))
        
        # Fecha inicio
        ttk.Label(frame, text="Desde:").grid(row=0, column=0, sticky='w', pady=5)
        self.var_fecha_inicio = StringVar()
        entry_inicio = ttk.Entry(frame, textvariable=self.var_fecha_inicio, width=15)
        entry_inicio.grid(row=0, column=1, padx=(5, 0), pady=5)
        ttk.Button(frame, text="Hoy", 
                  command=lambda: self.var_fecha_inicio.set(datetime.now().strftime('%Y-%m-%d')),
                  width=6).grid(row=0, column=2, padx=(5, 0))
        
        # Fecha fin
        ttk.Label(frame, text="Hasta:").grid(row=1, column=0, sticky='w', pady=5)
        self.var_fecha_fin = StringVar()
        entry_fin = ttk.Entry(frame, textvariable=self.var_fecha_fin, width=15)
        entry_fin.grid(row=1, column=1, padx=(5, 0), pady=5)
        ttk.Button(frame, text="Hoy", 
                  command=lambda: self.var_fecha_fin.set(datetime.now().strftime('%Y-%m-%d')),
                  width=6).grid(row=1, column=2, padx=(5, 0))
        
        # Opciones rápidas
        ttk.Label(frame, text="Rápido:").grid(row=2, column=0, sticky='w', pady=5)
        combo_rapido = ttk.Combobox(frame, values=["Última semana", "Último mes", "Último año"], width=13)
        combo_rapido.grid(row=2, column=1, columnspan=2, padx=(5, 0), sticky='w')
        combo_rapido.bind('<<ComboboxSelected>>', self.aplicar_fecha_rapida)

    def aplicar_fecha_rapida(self, event):
        """Aplica un rango de fechas predefinido"""
        seleccion = event.widget.get()
        hoy = datetime.now()
        inicio = hoy
        
        if seleccion == "Última semana":
            inicio = hoy - timedelta(days=7)
        elif seleccion == "Último mes":
            inicio = hoy - timedelta(days=30)
        elif seleccion == "Último año":
            inicio = hoy - timedelta(days=365)
            
        self.var_fecha_inicio.set(inicio.strftime('%Y-%m-%d'))
        self.var_fecha_fin.set(hoy.strftime('%Y-%m-%d'))

    def crear_seccion_precios(self):
        """Crea la sección de filtros por precio/valor"""
        frame = ttk.LabelFrame(self.scrollable_frame, text="💰 Filtros por Valor", padding=10)
        frame.pack(fill=tk.X, pady=(0, 10))
        
        # Mínimo
        ttk.Label(frame, text="Mínimo:").grid(row=0, column=0, sticky='w', pady=5)
        self.var_precio_min = DoubleVar(value=0.0)
        ttk.Entry(frame, textvariable=self.var_precio_min, width=15).grid(row=0, column=1, padx=5)
        
        # Máximo
        ttk.Label(frame, text="Máximo:").grid(row=1, column=0, sticky='w', pady=5)
        self.var_precio_max = DoubleVar(value=0.0)
        ttk.Entry(frame, textvariable=self.var_precio_max, width=15).grid(row=1, column=1, padx=5)

    def crear_seccion_columnas(self):
        """Crea la sección para seleccionar columnas"""
        frame = ttk.LabelFrame(self.scrollable_frame, text="📊 Columnas Visibles", padding=10)
        frame.pack(fill=tk.X, pady=(0, 10))
        
        self.listbox_columnas = tk.Listbox(frame, selectmode=tk.MULTIPLE, height=5)
        self.listbox_columnas.pack(fill=tk.X, expand=True, pady=5)
        
        # Nota
        ttk.Label(frame, text="* Seleccione para ocultar", 
                 font=('Segoe UI', 8), foreground='gray').pack(anchor='w')

    def crear_botones_accion(self):
        """Crea los botones de aplicar y limpiar"""
        frame = ttk.Frame(self.scrollable_frame)
        frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(frame, text="Aplicar Filtros", 
                  command=self.aplicar_filtros,
                  style='Primary.TButton').pack(fill=tk.X, pady=2)
                  
        ttk.Button(frame, text="Limpiar Todo", 
                  command=self.limpiar_filtros).pack(fill=tk.X, pady=2)

    def aplicar_filtros(self):
        """Recopila los filtros y llama al callback"""
        filtros = {
            'fecha_inicio': self.var_fecha_inicio.get(),
            'fecha_fin': self.var_fecha_fin.get(),
            'precio_min': self.var_precio_min.get(),
            'precio_max': self.var_precio_max.get()
        }
        if self.callback_aplicar:
            self.callback_aplicar(filtros)

    def limpiar_filtros(self):
        """Resetea los filtros"""
        self.var_fecha_inicio.set("")
        self.var_fecha_fin.set("")
        self.var_precio_min.set(0.0)
        self.var_precio_max.set(0.0)

    def pack(self, **kwargs):
        """Pack del frame principal"""
        self.frame.pack(**kwargs)