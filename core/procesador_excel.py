# core/procesador_excel.py
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

class ProcesadorExcel:
    """Procesador avanzado para archivos Excel"""
    
    def __init__(self):
        self.supported_formats = ['.xlsx', '.xls', '.xlsm', '.xlsb']
        self.engines = {
            '.xlsx': 'openpyxl',
            '.xls': 'xlrd',
            '.xlsm': 'openpyxl',
            '.xlsb': 'pyxlsb'
        }
    
    def leer_excel(self, ruta: str, hojas: List[str] = None) -> Dict[str, pd.DataFrame]:
        """
        Lee un archivo Excel y retorna un diccionario de DataFrames
        """
        try:
            # Determinar el motor a usar
            extension = ruta[ruta.rfind('.'):].lower()
            
            if extension not in self.supported_formats:
                raise ValueError(f"Formato no soportado: {extension}")
            
            engine = self.engines.get(extension, 'openpyxl')
            
            # Leer todas las hojas o las especificadas
            if hojas:
                xls = pd.ExcelFile(ruta, engine=engine)
                sheets_to_read = [s for s in hojas if s in xls.sheet_names]
                
                if not sheets_to_read:
                    raise ValueError(f"Ninguna hoja especificada existe en el archivo")
            else:
                sheets_to_read = None
            
            # Leer con dtype object para preservar todo
            dataframes = pd.read_excel(
                ruta,
                sheet_name=sheets_to_read,
                dtype=object,  # Leer todo como object inicialmente
                engine=engine,
                na_filter=False
            )
            
            # Si es una sola hoja, convertirlo a diccionario
            if isinstance(dataframes, pd.DataFrame):
                dataframes = {'Sheet1': dataframes}
            
            return dataframes
            
        except ImportError as e:
            raise ImportError(f"Falta el motor necesario: {e}")
        except Exception as e:
            raise Exception(f"Error al leer Excel: {e}")
    
    def detectar_tipos_columnas(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detecta los tipos de datos de cada columna"""
        tipos = {}
        
        for col in df.columns:
            # Intentar convertir a diferentes tipos
            col_data = df[col].dropna()
            
            if col_data.empty:
                tipos[col] = 'vacio'
                continue
            
            # Probar si es numérico
            try:
                numeric_test = pd.to_numeric(col_data, errors='coerce')
                if numeric_test.notna().all():
                    tipos[col] = 'numerico'
                    continue
            except:
                pass
            
            # Probar si es fecha
            try:
                date_test = pd.to_datetime(col_data, errors='coerce', dayfirst=True)
                if date_test.notna().any():
                    tipos[col] = 'fecha'
                    continue
            except:
                pass
            
            # Por defecto, texto
            tipos[col] = 'texto'
        
        return tipos
    
    def limpiar_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpia y normaliza un DataFrame"""
        df_clean = df.copy()
        
        # 1. Limpiar nombres de columnas
        df_clean.columns = [self._limpiar_nombre_columna(col) for col in df_clean.columns]
        
        # 2. Detectar y convertir tipos
        tipos = self.detectar_tipos_columnas(df_clean)
        
        for col, tipo in tipos.items():
            if tipo == 'numerico':
                df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
            elif tipo == 'fecha':
                df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce', dayfirst=True)
            elif tipo == 'texto':
                df_clean[col] = df_clean[col].astype(str).str.strip()
        
        # 3. Eliminar filas completamente vacías
        df_clean = df_clean.dropna(how='all')
        
        # 4. Resetear índice
        df_clean = df_clean.reset_index(drop=True)
        
        return df_clean
    
    def _limpiar_nombre_columna(self, nombre: str) -> str:
        """Limpia nombres de columnas"""
        if pd.isna(nombre):
            return 'columna_sin_nombre'
        
        nombre = str(nombre)
        
        # Reemplazar caracteres especiales
        nombre = nombre.strip()
        nombre = nombre.replace(' ', '_')
        nombre = nombre.replace('.', '_')
        nombre = nombre.replace('(', '_')
        nombre = nombre.replace(')', '_')
        nombre = nombre.replace('/', '_')
        nombre = nombre.replace('\\', '_')
        nombre = nombre.lower()
        
        # Eliminar múltiples underscores
        while '__' in nombre:
            nombre = nombre.replace('__', '_')
        
        # Si está vacío, asignar nombre genérico
        if not nombre or nombre == '_':
            return 'columna'
        
        return nombre
    
    def extraer_metadatos(self, dataframes: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Extrae metadatos de todos los DataFrames"""
        metadatos = {
            'total_hojas': len(dataframes),
            'hojas': {},
            'resumen': {}
        }
        
        total_registros = 0
        
        for hoja, df in dataframes.items():
            registros = len(df)
            columnas = len(df.columns)
            total_registros += registros
            
            # Información por columna
            columnas_info = {}
            for col in df.columns:
                col_info = {
                    'tipo': str(df[col].dtype),
                    'no_nulos': df[col].notna().sum(),
                    'unicos': df[col].nunique(),
                    'ejemplo': df[col].iloc[0] if not df.empty and not pd.isna(df[col].iloc[0]) else None
                }
                columnas_info[col] = col_info
            
            metadatos['hojas'][hoja] = {
                'registros': registros,
                'columnas': columnas,
                'columnas_info': columnas_info,
                'memoria_mb': df.memory_usage(deep=True).sum() / 1024 / 1024
            }
        
        metadatos['resumen'] = {
            'total_registros': total_registros,
            'promedio_registros_por_hoja': total_registros / len(dataframes) if dataframes else 0,
            'hojas_mas_grandes': sorted(
                [(h, len(d)) for h, d in dataframes.items()],
                key=lambda x: x[1],
                reverse=True
            )[:3]
        }
        
        return metadatos
    
    def buscar_valores_unicos(self, df: pd.DataFrame, columna: str, limite: int = 50) -> List:
        """Busca valores únicos en una columna"""
        if columna not in df.columns:
            return []
        
        valores = df[columna].dropna().unique()
        if len(valores) > limite:
            return list(valores[:limite]) + ['...']
        
        return list(valores)
    
    def crear_resumen_estadistico(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Crea un resumen estadístico del DataFrame"""
        resumen = {
            'general': {
                'filas': len(df),
                'columnas': len(df.columns),
                'celdas_vacias': df.isna().sum().sum(),
                'porcentaje_vacios': (df.isna().sum().sum() / (len(df) * len(df.columns)) * 100) if len(df) > 0 else 0
            },
            'columnas_numericas': {},
            'columnas_fecha': {}
        }
        
        # Estadísticas para columnas numéricas
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            resumen['columnas_numericas'][col] = {
                'min': float(df[col].min()),
                'max': float(df[col].max()),
                'promedio': float(df[col].mean()),
                'mediana': float(df[col].median()),
                'desviacion': float(df[col].std()),
                'rango': float(df[col].max() - df[col].min())
            }
        
        # Estadísticas para columnas de fecha
        date_cols = df.select_dtypes(include=['datetime']).columns
        for col in date_cols:
            if df[col].notna().any():
                resumen['columnas_fecha'][col] = {
                    'min': df[col].min().strftime('%Y-%m-%d'),
                    'max': df[col].max().strftime('%Y-%m-%d'),
                    'rango_dias': (df[col].max() - df[col].min()).days
                }
        
        return resumen