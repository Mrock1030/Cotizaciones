# utils/logger.py
import logging
import sys
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler

class LoggerMCP:
    """Sistema de logging para MCP"""
    
    def __init__(self, nombre: str = "MCP-Cotizaciones"):
        self.nombre = nombre
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger(nombre)
        self.logger.setLevel(logging.DEBUG)
        
        # Evitar handlers duplicados
        if not self.logger.handlers:
            self.configurar_handlers()
    
    def configurar_handlers(self):
        """Configura los handlers de logging"""
        # Formato
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para archivo (rotativo)
        log_file = self.log_dir / f"mcp_{datetime.now().strftime('%Y%m')}.log"
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Handler para consola
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Agregar handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, mensaje: str):
        """Log nivel debug"""
        self.logger.debug(mensaje)
    
    def info(self, mensaje: str):
        """Log nivel info"""
        self.logger.info(mensaje)
    
    def warning(self, mensaje: str):
        """Log nivel warning"""
        self.logger.warning(mensaje)
    
    def error(self, mensaje: str, exc_info=None):
        """Log nivel error"""
        self.logger.error(mensaje, exc_info=exc_info)
    
    def critical(self, mensaje: str):
        """Log nivel critical"""
        self.logger.critical(mensaje)
    
    def registrar_busqueda(self, terminos: str, resultados: int, tiempo_ms: float):
        """Registra una búsqueda específica"""
        self.info(f"BUSQUEDA: '{terminos}' - {resultados} resultados en {tiempo_ms:.2f}ms")
    
    def registrar_error_carga(self, archivo: str, error: str):
        """Registra error al cargar archivo"""
        self.error(f"ERROR_CARGA: {archivo} - {error}")