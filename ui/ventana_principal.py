# ui/ventana_principal.py
import tkinter as tk
from tkinter import ttk, Menu, messagebox, filedialog, simpledialog
import tkinter.font as tkFont
import os
import sys
from datetime import datetime
from pathlib import Path

# Importar componentes propios
from ui.panel_busqueda import PanelBusqueda
from ui.panel_filtros import PanelFiltros
from ui.panel_resultado import PanelResultados
from core.buscador_avanzado import BuscadorAvanzado
from core.exportador import Exportador
from core.procesador_excel import ProcesadorExcel
from utils.config_manager import ConfigManager
from utils.logger import LoggerMCP

class VentanaPrincipal:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MCP Cotizaciones Pro v1.0 - Sistema de Búsqueda Inteligente")
        self.root.geometry("1400x900")
        
        # Configuración
        self.config = ConfigManager()
        self.logger = LoggerMCP()
        
        # Variables de estado
        self.archivo_actual = None
        self.buscador = None
        self.resultados_actuales = {}
        self.historial_busquedas = []
        
        # Configurar ícono
        self.configurar_icono()
        
        # Configurar estilos
        self.configurar_estilos()
        
        # Crear interfaz
        self.crear_menu()
        self.crear_widgets_principales()
        self.crear_barra_estado()
        
        # Configurar atajos de teclado
        self.configurar_atajos()
        
        # Centrar ventana
        self.centrar_ventana()
        
        # Configurar cierre seguro
        self.root.protocol("WM_DELETE_WINDOW", self.salir)
        
        self.logger.info("Ventana principal inicializada")
    
    def run(self):
        """Inicia el bucle principal de la aplicación"""
        self.root.mainloop()
    
    def configurar_icono(self):
        """Configura el ícono de la aplicación"""
        try:
            # Intentar cargar ícono desde diferentes ubicaciones
            icon_paths = [
                "assets/icon.ico",
                "assets/icons/app_icon.ico",
                "icon.ico"
            ]
            
            for path in icon_paths:
                if os.path.exists(path):
                    self.root.iconbitmap(path)
                    self.logger.info(f"Ícono cargado desde: {path}")
                    break
        except:
            pass  # Si no hay ícono, usar el por defecto
    
    def configurar_estilos(self):
        """Configura estilos personalizados para la aplicación"""
        # Crear estilo ttk
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Paleta de colores moderna
        self.colores = {
            'primary': '#2c3e50',      # Azul oscuro
            'secondary': '#3498db',     # Azul brillante
            'success': '#27ae60',       # Verde
            'danger': '#e74c3c',        # Rojo
            'warning': '#f39c12',       # Naranja
            'info': '#3498db',          # Azul
            'light': '#ecf0f1',         # Gris claro
            'dark': '#2c3e50',          # Gris oscuro
            'background': '#f8f9fa',    # Fondo claro
            'surface': '#ffffff',       # Superficie blanca
            'border': '#dee2e6'         # Borde gris
        }
        
        # Configurar estilos base
        self.root.configure(bg=self.colores['background'])
        
        # Configurar estilos ttk
        self.style.configure('TButton', 
                           padding=8, 
                           font=('Segoe UI', 10),
                           background=self.colores['secondary'],
                           foreground='white')
        
        self.style.configure('Primary.TButton',
                           background=self.colores['secondary'],
                           foreground='white',
                           borderwidth=0,
                           focuscolor='none')
        
        self.style.configure('Secondary.TButton',
                           background=self.colores['light'],
                           foreground=self.colores['dark'],
                           borderwidth=0)
        
        self.style.configure('Title.TLabel',
                           font=('Segoe UI', 16, 'bold'),
                           foreground=self.colores['primary'])
        
        self.style.configure('Subtitle.TLabel',
                           font=('Segoe UI', 12),
                           foreground=self.colores['dark'])
        
        self.style.map('Primary.TButton',
                      background=[('active', self.colores['primary']),
                                ('disabled', self.colores['light'])])
    
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        ancho = self.root.winfo_width()
        alto = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto // 2)
        self.root.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def crear_menu(self):
        """Crea la barra de menú principal"""
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        menu_archivo = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        
        menu_archivo.add_command(label="📂 Abrir Excel...", 
                               command=self.abrir_excel,
                               accelerator="Ctrl+O")
        
        menu_archivo.add_command(label="📤 Exportar Resultados...", 
                               command=self.exportar_resultados,
                               accelerator="Ctrl+E",
                               state='disabled')
        
        # Submenú Exportar como
        submenu_exportar = Menu(menu_archivo, tearoff=0)
        menu_archivo.add_cascade(label="Exportar como", menu=submenu_exportar)
        submenu_exportar.add_command(label="Excel (.xlsx)", 
                                   command=lambda: self.exportar_formato('excel'))
        submenu_exportar.add_command(label="CSV (.csv)", 
                                   command=lambda: self.exportar_formato('csv'))
        submenu_exportar.add_command(label="JSON (.json)", 
                                   command=lambda: self.exportar_formato('json'))
        
        menu_archivo.add_separator()
        
        # Archivos recientes
        self.submenu_recientes = Menu(menu_archivo, tearoff=0)
        menu_archivo.add_cascade(label="Archivos recientes", menu=self.submenu_recientes)
        self.actualizar_menu_recientes()
        
        menu_archivo.add_separator()
        menu_archivo.add_command(label="🚪 Salir", 
                               command=self.salir,
                               accelerator="Ctrl+Q")
        
        # Menú Búsqueda
        menu_busqueda = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Búsqueda", menu=menu_busqueda)
        
        menu_busqueda.add_command(label="🔍 Nueva Búsqueda", 
                                command=self.focus_busqueda,
                                accelerator="Ctrl+F")
        
        menu_busqueda.add_command(label="🎯 Búsqueda Avanzada", 
                                command=self.mostrar_filtros_avanzados)
        
        menu_busqueda.add_command(label="📋 Historial de Búsquedas", 
                                command=self.mostrar_historial)
        
        menu_busqueda.add_separator()
        
        menu_busqueda.add_command(label="🗑️ Limpiar Resultados", 
                                command=self.limpiar_resultados,
                                accelerator="Ctrl+L")
        
        # Menú Herramientas
        menu_herramientas = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Herramientas", menu=menu_herramientas)
        
        menu_herramientas.add_command(label="📊 Estadísticas del Archivo", 
                                    command=self.mostrar_estadisticas)
        
        menu_herramientas.add_command(label="📈 Analizar Datos", 
                                    command=self.analizar_datos)
        
        menu_herramientas.add_separator()
        
        menu_herramientas.add_command(label="⚙ Configuración", 
                                    command=self.mostrar_configuracion)
        
        menu_herramientas.add_command(label="🔄 Recargar Archivo", 
                                    command=self.recargar_archivo,
                                    accelerator="Ctrl+R")
        
        # Menú Ayuda
        menu_ayuda = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=menu_ayuda)
        
        menu_ayuda.add_command(label="📖 Documentación", 
                             command=self.mostrar_documentacion)
        
        menu_ayuda.add_command(label="❓ Tutorial Rápido", 
                             command=self.mostrar_tutorial)
        
        menu_ayuda.add_separator()
        
        menu_ayuda.add_command(label="ℹ️ Acerca de...", 
                             command=self.mostrar_acerca)
        
        menu_ayuda.add_command(label="🐛 Reportar Problema", 
                             command=self.reportar_problema)
    
    def actualizar_menu_recientes(self):
        """Actualiza el menú de archivos recientes"""
        # Limpiar menú actual
        self.submenu_recientes.delete(0, 'end')
        
        # Obtener archivos recientes de la configuración
        archivos_recientes = self.config.obtener('archivos_recientes', [])
        
        if archivos_recientes:
            for archivo in archivos_recientes[:10]:  # Máximo 10 archivos
                nombre_corto = os.path.basename(archivo)
                self.submenu_recientes.add_command(
                    label=f"📄 {nombre_corto}",
                    command=lambda f=archivo: self.cargar_excel(f)
                )
            self.submenu_recientes.add_separator()
            self.submenu_recientes.add_command(
                label="🗑️ Limpiar historial",
                command=self.limpiar_historial_recientes
            )
        else:
            self.submenu_recientes.add_command(label="No hay archivos recientes", state='disabled')
    
    def agregar_a_recientes(self, archivo):
        """Agrega un archivo a la lista de recientes"""
        archivos_recientes = self.config.obtener('archivos_recientes', [])
        
        # Remover si ya existe
        if archivo in archivos_recientes:
            archivos_recientes.remove(archivo)
        
        # Agregar al inicio
        archivos_recientes.insert(0, archivo)
        
        # Limitar a 10 archivos
        archivos_recientes = archivos_recientes[:10]
        
        # Guardar configuración
        self.config.establecer('archivos_recientes', archivos_recientes)
        self.actualizar_menu_recientes()
    
    def limpiar_historial_recientes(self):
        """Limpia el historial de archivos recientes"""
        self.config.establecer('archivos_recientes', [])
        self.actualizar_menu_recientes()
        messagebox.showinfo("Historial", "Historial de archivos recientes limpiado.")
    
    def crear_widgets_principales(self):
        """Crea los widgets principales de la interfaz"""
        # Frame principal con padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel superior (Título y archivo)
        self.crear_panel_superior(main_frame)
        
        # Separador
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Panel de búsqueda
        self.panel_busqueda = PanelBusqueda(main_frame, self.realizar_busqueda)
        self.panel_busqueda.pack(fill=tk.X, pady=(0, 10))
        
        # Panel de contenido principal
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel de filtros (izquierda)
        self.panel_filtros = PanelFiltros(content_frame, self.aplicar_filtros)
        self.panel_filtros.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Panel de resultados (derecha)
        self.panel_resultados = PanelResultados(content_frame)
        self.panel_resultados.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    def crear_panel_superior(self, parent):
        """Crea el panel superior con información del archivo"""
        top_frame = ttk.Frame(parent)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Información a la izquierda
        info_frame = ttk.Frame(top_frame)
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Título de la aplicación
        title_frame = ttk.Frame(info_frame)
        title_frame.pack(fill=tk.X)
        
        ttk.Label(title_frame, 
                 text="📊 MCP Cotizaciones Pro",
                 style='Title.TLabel').pack(side=tk.LEFT)
        
        # Versión
        ttk.Label(title_frame,
                 text="v1.0",
                 font=('Segoe UI', 10),
                 foreground=self.colores['secondary']).pack(side=tk.LEFT, padx=(10, 0))
        
        # Información del archivo
        self.info_archivo_frame = ttk.Frame(info_frame)
        self.info_archivo_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.lbl_archivo = ttk.Label(self.info_archivo_frame,
                                    text="📁 Ningún archivo cargado",
                                    font=('Segoe UI', 10),
                                    foreground=self.colores['dark'])
        self.lbl_archivo.pack(side=tk.LEFT)
        
        self.lbl_estadisticas = ttk.Label(self.info_archivo_frame,
                                         text="",
                                         font=('Segoe UI', 9),
                                         foreground=self.colores['secondary'])
        self.lbl_estadisticas.pack(side=tk.LEFT, padx=(10, 0))
        
        # Botones a la derecha
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        self.btn_cargar = ttk.Button(btn_frame,
                                    text="📂 Cargar Excel",
                                    command=self.abrir_excel,
                                    style='Primary.TButton')
        self.btn_cargar.pack(side=tk.LEFT, padx=(0, 5))
        
        self.btn_recargar = ttk.Button(btn_frame,
                                      text="🔄 Recargar",
                                      command=self.recargar_archivo,
                                      style='Secondary.TButton',
                                      state='disabled')
        self.btn_recargar.pack(side=tk.LEFT)
    
    def crear_barra_estado(self):
        """Crea la barra de estado inferior"""
        self.status_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Mensaje de estado
        self.lbl_estado = ttk.Label(self.status_frame, 
                                   text="Listo", 
                                   font=('Segoe UI', 9))
        self.lbl_estado.pack(side=tk.LEFT, padx=5)

    def configurar_atajos(self):
        """Configura atajos de teclado"""
        self.root.bind('<Control-o>', lambda e: self.abrir_excel())
        self.root.bind('<Control-q>', lambda e: self.salir())
        self.root.bind('<Control-f>', lambda e: self.focus_busqueda())
        self.root.bind('<Control-r>', lambda e: self.recargar_archivo())

    def abrir_excel(self, ruta=None):
        """Abre un archivo Excel"""
        if not ruta:
            ruta = filedialog.askopenfilename(
                title="Abrir archivo Excel",
                filetypes=[("Archivos Excel", "*.xlsx *.xls *.xlsm *.xlsb")]
            )
        
        if not ruta:
            return
            
        try:
            self.lbl_archivo.config(text=f"⏳ Cargando {os.path.basename(ruta)}...")
            self.root.update()
            
            procesador = ProcesadorExcel()
            self.datos_excel = procesador.leer_excel(ruta)
            self.archivo_actual = ruta
            
            # Inicializar buscador
            self.buscador = BuscadorAvanzado(self.datos_excel)
            
            # Actualizar UI
            self.lbl_archivo.config(text=f"📁 {os.path.basename(ruta)}")
            self.agregar_a_recientes(ruta)
            self.panel_busqueda.habilitar_busqueda(True)
            self.btn_recargar.config(state='normal')
            
            # Estadísticas
            total = sum(len(df) for df in self.datos_excel.values())
            self.lbl_estadisticas.config(text=f"({total} registros)")
            self.lbl_estado.config(text=f"Archivo cargado: {ruta}")
            
        except Exception as e:
            self.logger.error(f"Error al cargar archivo: {e}")
            messagebox.showerror("Error", f"No se pudo cargar el archivo:\n{e}")
            self.lbl_archivo.config(text="❌ Error")
            self.lbl_estado.config(text="Error de carga")

    def realizar_busqueda(self, terminos, config):
        """Ejecuta la búsqueda"""
        if not self.buscador:
            return
            
        try:
            self.lbl_estado.config(text="Buscando...")
            self.root.update()
            
            resultados = self.buscador.buscar(terminos, **config)
            self.panel_resultados.mostrar_resultados(resultados)
            self.resultados_actuales = resultados
            
            self.lbl_estado.config(text=f"Búsqueda completada: {sum(len(df) for df in resultados.values())} resultados")
            
        except Exception as e:
            self.logger.error(f"Error en búsqueda: {e}")
            messagebox.showerror("Error", f"Error al buscar:\n{e}")
            self.lbl_estado.config(text="Error en búsqueda")

    def salir(self):
        """Cierra la aplicación"""
        if messagebox.askokcancel("Salir", "¿Desea cerrar la aplicación?"):
            self.root.destroy()
            sys.exit(0)

    # Métodos auxiliares para evitar errores de atributo en el menú
    def exportar_resultados(self):
        messagebox.showinfo("Info", "Funcionalidad de exportar en desarrollo")

    def exportar_formato(self, formato):
        messagebox.showinfo("Info", f"Exportar a {formato} en desarrollo")

    def focus_busqueda(self):
        self.panel_busqueda.focus()

    def mostrar_filtros_avanzados(self):
        self.panel_busqueda.toggle_avanzado()

    def mostrar_historial(self):
        pass

    def limpiar_resultados(self):
        self.panel_resultados.limpiar_resultados()

    def mostrar_estadisticas(self):
        self.panel_resultados.mostrar_estadisticas()

    def analizar_datos(self):
        pass

    def mostrar_configuracion(self):
        pass

    def recargar_archivo(self):
        if self.archivo_actual:
            self.abrir_excel(self.archivo_actual)

    def mostrar_documentacion(self): pass
    def mostrar_tutorial(self): pass
    def mostrar_acerca(self): pass
    def reportar_problema(self): pass
    def aplicar_filtros(self, filtros): pass