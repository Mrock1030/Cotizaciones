# utils/config_manager.py
import json
import os
from pathlib import Path
from typing import Dict, Any
from dataclasses import dataclass, asdict

@dataclass
class Configuracion:
    """Configuración de la aplicación"""
    # Búsqueda
    busqueda_case_sensitive: bool = False
    busqueda_tipo_default: str = "contiene"
    limite_resultados: int = 1000
    cache_habilitado: bool = True
    cache_ttl_minutos: int = 60
    
    # Interfaz
    tema: str = "claro"
    fuente_tamano: int = 10
    mostrar_tooltips: bool = True
    maximizar_al_iniciar: bool = False
    
    # Exportación
    formato_exportacion_default: str = "excel"
    incluir_filtros_exportacion: bool = True
    ruta_exportacion_default: str = ""
    
    # Historial
    mantener_historial: bool = True
    max_historial_busquedas: int = 50
    max_archivos_recientes: int = 10

class ConfigManager:
    """Manejador de configuración"""
    
    def __init__(self, config_file: str = "config_mcp.json"):
        self.config_file = Path(config_file)
        self.config = Configuracion()
        self.cargar_config()
    
    def cargar_config(self):
        """Carga la configuración desde archivo"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    # Actualizar configuración con datos cargados
                    for key, value in datos.items():
                        if hasattr(self.config, key):
                            setattr(self.config, key, value)
            except Exception as e:
                print(f"Error al cargar configuración: {e}")
    
    def guardar_config(self):
        """Guarda la configuración en archivo"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.config), f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error al guardar configuración: {e}")
    
    def obtener(self, clave: str, default: Any = None) -> Any:
        """Obtiene un valor de configuración"""
        return getattr(self.config, clave, default)
    
    def establecer(self, clave: str, valor: Any):
        """Establece un valor de configuración"""
        if hasattr(self.config, clave):
            setattr(self.config, clave, valor)
            self.guardar_config()
    
    def resetear_a_default(self):
        """Resetea la configuración a valores por defecto"""
        self.config = Configuracion()
        self.guardar_config()