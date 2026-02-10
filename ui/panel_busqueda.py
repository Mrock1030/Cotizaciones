# ui/panel_busqueda.py
import tkinter as tk
from tkinter import ttk, StringVar, IntVar, BooleanVar
import tkinter.font as tkFont

class PanelBusqueda:
    def __init__(self, parent, callback_busqueda):
        self.parent = parent
        self.callback_busqueda = callback_busqueda
        self.habilitado = False
        
        self.crear_widgets()
        
    def crear_widgets(self):
        """Crea los widgets del panel de búsqueda"""
        # Frame principal
        self.frame = ttk.Frame(self.parent)
        
        # Barra de búsqueda con efectos modernos
        search_frame = ttk.Frame(self.frame)
        search_frame.pack(fill=tk.X, expand=True)
        
        # Icono de búsqueda
        ttk.Label(search_frame, text="🔍", font=('Segoe UI', 14)).pack(side=tk.LEFT, padx=(0, 10))
        
        # Campo de búsqueda principal
        self.var_terminos = StringVar()
        self.entry_busqueda = ttk.Entry(
            search_frame,
            textvariable=self.var_terminos,
            font=('Segoe UI', 12),
            width=50
        )
        self.entry_busqueda.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar())
        
        # Placeholder
        self.entry_busqueda.insert(0, "Buscar cotizaciones...")
        self.entry_busqueda.config(foreground='grey')
        
        def on_focus_in(event):
            if self.entry_busqueda.get() == "Buscar cotizaciones...":
                self.entry_busqueda.delete(0, tk.END)
                self.entry_busqueda.config(foreground='black')
        
        def on_focus_out(event):
            if not self.entry_busqueda.get():
                self.entry_busqueda.insert(0, "Buscar cotizaciones...")
                self.entry_busqueda.config(foreground='grey')
        
        self.entry_busqueda.bind('<FocusIn>', on_focus_in)
        self.entry_busqueda.bind('<FocusOut>', on_focus_out)
        
        # Botón de búsqueda
        self.btn_buscar = ttk.Button(
            search_frame,
            text="Buscar",
            command=self.buscar,
            style='Primary.TButton',
            state='disabled'
        )
        self.btn_buscar.pack(side=tk.LEFT)
        
        # Botón de opciones avanzadas
        self.btn_avanzado = ttk.Button(
            search_frame,
            text="⚙ Avanzado",
            command=self.toggle_avanzado
        )
        self.btn_avanzado.pack(side=tk.LEFT, padx=(10, 0))
        
        # Panel de opciones avanzadas (inicialmente oculto)
        self.frame_avanzado = ttk.Frame(self.frame)
        
        # Opciones de búsqueda
        opts_frame = ttk.Frame(self.frame_avanzado)
        opts_frame.pack(fill=tk.X, pady=5)
        
        # Tipo de búsqueda
        ttk.Label(opts_frame, text="Tipo:").pack(side=tk.LEFT, padx=(0, 5))
        self.var_tipo = StringVar(value="contiene")
        tipos = [("Contiene", "contiene"), ("Exacta", "exacta"), 
                ("Comienza con", "inicia"), ("Termina con", "termina")]
        
        for text, value in tipos:
            rb = ttk.Radiobutton(opts_frame, text=text, 
                                variable=self.var_tipo, value=value)
            rb.pack(side=tk.LEFT, padx=5)
        
        # Case sensitive
        self.var_case = BooleanVar(value=False)
        cb_case = ttk.Checkbutton(opts_frame, text="Case Sensitive",
                                 variable=self.var_case)
        cb_case.pack(side=tk.LEFT, padx=(20, 0))
        
        # Columnas específicas
        cols_frame = ttk.Frame(self.frame_avanzado)
        cols_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(cols_frame, text="Columnas:").pack(side=tk.LEFT)
        self.var_columnas = StringVar()
        self.entry_columnas = ttk.Entry(cols_frame, 
                                       textvariable=self.var_columnas,
                                       width=40)
        self.entry_columnas.pack(side=tk.LEFT, padx=(5, 0))
        self.entry_columnas.insert(0, "Todas las columnas")
        
        # Hojas específicas
        sheets_frame = ttk.Frame(self.frame_avanzado)
        sheets_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(sheets_frame, text="Hojas:").pack(side=tk.LEFT)
        self.var_hojas = StringVar()
        self.entry_hojas = ttk.Entry(sheets_frame, 
                                    textvariable=self.var_hojas,
                                    width=40)
        self.entry_hojas.pack(side=tk.LEFT, padx=(5, 0))
        self.entry_hojas.insert(0, "Todas las hojas")
        
        # Botones en panel avanzado
        btn_frame = ttk.Frame(self.frame_avanzado)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="Aplicar Filtros",
                  command=self.buscar).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Limpiar",
                  command=self.limpiar).pack(side=tk.LEFT, padx=(10, 0))
        
    def buscar(self):
        """Ejecuta la búsqueda"""
        if not self.habilitado:
            return
            
        terminos = self.var_terminos.get()
        
        if terminos == "Buscar cotizaciones..." or not terminos.strip():
            return
            
        # Preparar configuración
        config = {
            'tipo': self.var_tipo.get(),
            'case_sensitive': self.var_case.get(),
            'columnas': self.var_columnas.get() if self.var_columnas.get() != "Todas las columnas" else None,
            'hojas': self.var_hojas.get() if self.var_hojas.get() != "Todas las hojas" else None
        }
        
        # Llamar callback
        self.callback_busqueda(terminos, config)
    
    def toggle_avanzado(self):
        """Muestra/oculta opciones avanzadas"""
        if self.frame_avanzado.winfo_ismapped():
            self.frame_avanzado.pack_forget()
            self.btn_avanzado.config(text="⚙ Avanzado")
        else:
            self.frame_avanzado.pack(fill=tk.X, pady=(10, 0))
            self.btn_avanzado.config(text="▲ Simple")
    
    def limpiar(self):
        """Limpia los campos de búsqueda"""
        self.var_terminos.set("")
        self.var_columnas.set("")
        self.var_hojas.set("")
        self.var_tipo.set("contiene")
        self.var_case.set(False)
        
        # Restaurar placeholders
        self.entry_columnas.insert(0, "Todas las columnas")
        self.entry_hojas.insert(0, "Todas las hojas")
    
    def habilitar_busqueda(self, habilitar=True):
        """Habilita o deshabilita la búsqueda"""
        self.habilitado = habilitar
        if habilitar:
            self.btn_buscar.config(state='normal')
            self.entry_busqueda.config(state='normal')
        else:
            self.btn_buscar.config(state='disabled')
            self.entry_busqueda.config(state='disabled')
    
    def focus(self):
        """Pone el foco en el campo de búsqueda"""
        self.entry_busqueda.focus_set()
        if self.entry_busqueda.get() == "Buscar cotizaciones...":
            self.entry_busqueda.delete(0, tk.END)
            self.entry_busqueda.config(foreground='black')
    
    def pack(self, **kwargs):
        """Pack del frame principal"""
        self.frame.pack(**kwargs)