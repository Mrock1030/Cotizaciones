# main.py
import sys
import os
from pathlib import Path

# Agregar directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def cargar_entorno_virtual():
    """Intenta cargar las librerías del venv local si no están activas"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(base_dir, 'venv')
    
    # Si existe venv y no estamos ejecutando desde él (sys.prefix básico)
    if os.path.exists(venv_dir) and sys.prefix != venv_dir:
        # Buscar site-packages en Linux/Mac (lib/pythonX.Y/site-packages)
        if sys.platform != 'win32':
            lib_path = os.path.join(venv_dir, 'lib')
            if os.path.exists(lib_path):
                # Buscar cualquier carpeta python3.x
                python_dirs = [d for d in os.listdir(lib_path) if d.startswith('python')]
                if python_dirs:
                    site_packages = os.path.join(lib_path, python_dirs[0], 'site-packages')
                    if os.path.exists(site_packages) and site_packages not in sys.path:
                        sys.path.insert(0, site_packages)
                        print(f"ℹ️  Cargando librerías desde: {site_packages}")

def main():
    """Función principal de la aplicación"""
    # Intentar cargar venv automáticamente
    cargar_entorno_virtual()

    try:
        from ui.ventana_principal import VentanaPrincipal
        from utils.logger import LoggerMCP
                
        # Configurar logging
        logger = LoggerMCP()
        logger.info("Iniciando MCP Cotizaciones Pro")
                
        # Crear y ejecutar ventana principal
        app = VentanaPrincipal()
        app.run()
                
        logger.info("Aplicación finalizada correctamente")
        sys.exit(0)
    
    except ImportError as e:
        print(f"\n❌ Error de Importación: {e}")
        print("\n🔍 Diagnóstico:")
        print(f"   Python usado: {sys.executable}")
        print(f"   Versión: {sys.version.split()[0]}")
        
if __name__ == "__main__":
    main()