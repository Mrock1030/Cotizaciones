# core/buscador_avanzado.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
import unicodedata
from typing import List, Dict, Any, Optional, Union
import json
from dataclasses import dataclass, asdict
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

class TipoBusqueda(Enum):
    CONTIENE = "contiene"
    EXACTA = "exacta"
    INICIA_CON = "inicia"
    TERMINA_CON = "termina"
    EXPRESION_REGULAR = "regex"

@dataclass
class ConfigBusqueda:
    """Configuración para búsqueda avanzada"""
    tipo: TipoBusqueda = TipoBusqueda.CONTIENE
    case_sensitive: bool = False
    columnas: Optional[List[str]] = None
    hojas: Optional[List[str]] = None
    fecha_inicio: Optional[str] = None
    fecha_fin: Optional[str] = None
    precio_min: Optional[float] = None
    precio_max: Optional[float] = None
    columna_fecha: str = "fecha"
    columna_precio: str = "precio"
    limite_resultados: int = 1000

class BuscadorAvanzado:
    """Motor de búsqueda avanzado para cotizaciones"""
    
    def __init__(self, archivo_excel: str):
        self.archivo_excel = archivo_excel
        self.dataframes = {}
        self.metadata = {}
        self.cache = {}
        self.columnas_detectadas = {}
        self.cargar_excel()
        
    def cargar_excel(self):
        """Carga y analiza el archivo Excel"""
        try:
            print(f"📂 Cargando archivo: {self.archivo_excel}")
            xls = pd.ExcelFile(self.archivo_excel, engine='openpyxl')
            
            for sheet_name in xls.sheet_names:
                # Leer con dtype object para preservar formatos
                df = pd.read_excel(
                    xls, 
                    sheet_name=sheet_name,
                    dtype=str,
                    na_filter=False
                )
                
                # Limpiar nombres de columnas
                df.columns = [self._normalizar_nombre_columna(col) for col in df.columns]
                
                # Detectar tipos de datos
                df = self._detectar_tipos_datos(df)
                
                self.dataframes[sheet_name] = df
                
                # Extraer metadatos
                self._extraer_metadata(sheet_name, df)
                
                # Detectar columnas comunes
                self._detectar_columnas_comunes(sheet_name, df)
            
            print(f"✅ Archivo cargado: {len(self.dataframes)} hojas")
            
        except Exception as e:
            print(f"❌ Error al cargar Excel: {e}")
            raise
    
    def _normalizar_nombre_columna(self, nombre: str) -> str:
        """Normaliza nombres de columnas"""
        if pd.isna(nombre):
            return f"columna_{len(self.dataframes)}"
        
        nombre = str(nombre).strip()
        nombre = re.sub(r'\s+', '_', nombre)
        nombre = re.sub(r'[^\w]', '', nombre)
        nombre = nombre.lower()
        
        if not nombre:
            return f"columna_{len(self.dataframes)}"
        
        return nombre
    
    def _detectar_tipos_datos(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detecta y convierte tipos de datos automáticamente"""
        for col in df.columns:
            # Intentar convertir a fecha
            try:
                df[col] = pd.to_datetime(df[col], errors='ignore')
            except:
                pass
            
            # Intentar convertir a numérico
            try:
                numeric_vals = pd.to_numeric(df[col], errors='coerce')
                if numeric_vals.notna().any():
                    df[col] = numeric_vals
            except:
                pass
        
        return df
    
    def _extraer_metadata(self, hoja: str, df: pd.DataFrame):
        """Extrae metadatos de la hoja"""
        self.metadata[hoja] = {
            'registros': len(df),
            'columnas': df.columns.tolist(),
            'tipos_datos': {col: str(df[col].dtype) for col in df.columns},
            'fechas': {
                'min': df.select_dtypes(include=['datetime']).min().to_dict(),
                'max': df.select_dtypes(include=['datetime']).max().to_dict()
            } if not df.select_dtypes(include=['datetime']).empty else {},
            'valores_numericos': {
                'min': df.select_dtypes(include=['number']).min().to_dict(),
                'max': df.select_dtypes(include=['number']).max().to_dict(),
                'promedio': df.select_dtypes(include=['number']).mean().to_dict()
            } if not df.select_dtypes(include=['number']).empty else {}
        }
    
    def _detectar_columnas_comunes(self, hoja: str, df: pd.DataFrame):
        """Detecta columnas comunes por nombre"""
        columnas_comunes = {
            'fecha': ['fecha', 'date', 'fecha_cotizacion', 'fecha_emision', 'created', 'creado', 'edicion', 'modificado'],
            'precio': ['precio', 'price', 'valor', 'monto', 'total'],
            'producto': ['producto', 'product', 'item', 'articulo', 'descripcion'],
            'cliente': ['cliente', 'client', 'nombre', 'empresa'],
            'producto': ['producto', 'product', 'item', 'articulo', 'descripcion', 'nombre', 'detalle'],
            'cliente': ['cliente', 'client', 'empresa'],
            'cantidad': ['cantidad', 'quantity', 'qty', 'unidades'],
            'codigo': ['codigo', 'code', 'sku', 'referencia'],
            'usuario': ['usuario', 'user', 'editor', 'autor', 'responsable', 'quien', 'modificado_por']
        }
        
        for tipo, posibles_nombres in columnas_comunes.items():
            for col in df.columns:
                if any(nombre in col.lower() for nombre in posibles_nombres):
                    self.columnas_detectadas[tipo] = self.columnas_detectadas.get(tipo, [])
                    if hoja not in self.columnas_detectadas[tipo]:
                        self.columnas_detectadas[tipo].append(hoja)
                    break

    def _obtener_columna_por_tipo(self, df: pd.DataFrame, tipo: str) -> Optional[str]:
        """Busca una columna en el DF que coincida con el tipo especificado"""
        mapa_nombres = {
            'fecha': ['edicion', 'modificado', 'modified', 'fecha', 'date', 'created', 'creado', 'time'],
            'producto': ['producto', 'product', 'item', 'articulo', 'descripcion', 'nombre', 'detalle'],
            'usuario': ['usuario', 'user', 'editor', 'autor', 'responsable', 'quien', 'modificado_por']
        }
        
        posibles = mapa_nombres.get(tipo, [])
        
        # 1. Búsqueda exacta
        for col in df.columns:
            if str(col).lower() in posibles:
                return col
                
        # 2. Búsqueda parcial
        for col in df.columns:
            col_lower = str(col).lower()
            if any(p in col_lower for p in posibles):
                return col
                
        return None
    
    def buscar_avanzada(self, terminos: str, config: Dict = None) -> Dict[str, pd.DataFrame]:
        """Búsqueda avanzada con múltiples criterios"""
        if not config:
            config = {}
        
        # Convertir config dict a ConfigBusqueda
        busqueda_config = ConfigBusqueda(**config)
        
        resultados = {}
        cache_key = self._generar_cache_key(terminos, busqueda_config)
        
        # Verificar cache
        if cache_key in self.cache:
            print("⚡ Resultados obtenidos de caché")
            return self.cache[cache_key]
        
        # Determinar hojas a buscar
        hojas_a_buscar = busqueda_config.hojas or list(self.dataframes.keys())
        
        for hoja in hojas_a_buscar:
            if hoja not in self.dataframes:
                continue
                
            df = self.dataframes[hoja].copy()
            
            # Aplicar filtros pre-búsqueda
            df = self._aplicar_filtros_pre(df, busqueda_config)
            
            # Realizar búsqueda de términos
            if terminos and terminos.strip():
                df = self._buscar_terminos(df, terminos, busqueda_config)
            
            if len(df) > 0:
                # Limitar resultados si es necesario
                if busqueda_config.limite_resultados and len(df) > busqueda_config.limite_resultados:
                    df = df.head(busqueda_config.limite_resultados)
                
                # Identificar columnas relevantes para mostrar al principio
                col_producto = self._obtener_columna_por_tipo(df, 'producto')
                col_fecha = self._obtener_columna_por_tipo(df, 'fecha')
                col_usuario = self._obtener_columna_por_tipo(df, 'usuario')
                
                # Agregar columna de Hoja para identificación
                df.insert(0, 'Hoja', hoja)
                
                # Reordenar columnas para mostrar primero: Hoja, Producto, Fecha, Usuario
                cols_prioritarias = ['Hoja']
                if col_producto: cols_prioritarias.append(col_producto)
                if col_fecha: cols_prioritarias.append(col_fecha)
                if col_usuario: cols_prioritarias.append(col_usuario)
                
                # Completar con el resto de columnas
                otras_cols = [c for c in df.columns if c not in cols_prioritarias]
                df = df[cols_prioritarias + otras_cols]
                
                resultados[hoja] = df
        
        # Guardar en caché
        self.cache[cache_key] = resultados
        
        return resultados
    
    def _generar_cache_key(self, terminos: str, config: ConfigBusqueda) -> str:
        """Genera clave única para caché"""
        key_data = {
            'terminos': terminos,
            'config': asdict(config)
        }
        return hash(json.dumps(key_data, default=str))
    
    def _aplicar_filtros_pre(self, df: pd.DataFrame, config: ConfigBusqueda) -> pd.DataFrame:
        """Aplica filtros antes de la búsqueda"""
        mask = pd.Series([True] * len(df))
        
        # Filtrar por fechas
        if config.fecha_inicio or config.fecha_fin:
            col_fecha = config.columna_fecha
            
            if col_fecha in df.columns and df[col_fecha].dtype == 'datetime64[ns]':
                if config.fecha_inicio:
                    mask = mask & (df[col_fecha] >= pd.to_datetime(config.fecha_inicio))
                if config.fecha_fin:
                    mask = mask & (df[col_fecha] <= pd.to_datetime(config.fecha_fin))
        
        # Filtrar por precios
        if config.precio_min is not None or config.precio_max is not None:
            col_precio = config.columna_precio
            
            if col_precio in df.columns and pd.api.types.is_numeric_dtype(df[col_precio]):
                if config.precio_min is not None:
                    mask = mask & (df[col_precio] >= config.precio_min)
                if config.precio_max is not None:
                    mask = mask & (df[col_precio] <= config.precio_max)
        
        return df[mask].copy() if mask.any() else pd.DataFrame(columns=df.columns)
    
    def _buscar_terminos(self, df: pd.DataFrame, terminos: str, config: ConfigBusqueda) -> pd.DataFrame:
        """Busca términos en el DataFrame"""
        if not terminos.strip():
            return df
        
        terminos_lista = self._preparar_terminos(terminos, config.case_sensitive)
        
        if not terminos_lista:
            return df
        
        mask = pd.Series([False] * len(df))
        columnas_a_buscar = config.columnas or df.columns.tolist()
        
        for col in columnas_a_buscar:
            if col not in df.columns:
                continue
            
            col_mask = self._buscar_en_columna(df[col], terminos_lista, config)
            mask = mask | col_mask
        
        return df[mask].copy() if mask.any() else pd.DataFrame(columns=df.columns)
    
    def _preparar_terminos(self, terminos: str, case_sensitive: bool) -> List[str]:
        """Prepara términos para búsqueda"""
        # Separar por múltiples delimitadores
        terminos = re.split(r'[,\s;|]+', terminos)
        terminos = [t.strip() for t in terminos if t.strip()]
        
        if not case_sensitive:
            terminos = [t.lower() for t in terminos]
        
        return terminos
    
    def _buscar_en_columna(self, serie: pd.Series, terminos: List[str], config: ConfigBusqueda) -> pd.Series:
        """Busca términos en una columna específica"""
        if serie.empty:
            return pd.Series([False])
        
        # Convertir a string para búsqueda
        serie_str = serie.astype(str)
        
        if not config.case_sensitive:
            serie_str = serie_str.str.lower()
        
        mask = pd.Series([False] * len(serie))
        
        for termino in terminos:
            if config.tipo == TipoBusqueda.CONTIENE:
                term_mask = serie_str.str.contains(termino, na=False, regex=False)
            elif config.tipo == TipoBusqueda.EXACTA:
                term_mask = serie_str == termino
            elif config.tipo == TipoBusqueda.INICIA_CON:
                term_mask = serie_str.str.startswith(termino)
            elif config.tipo == TipoBusqueda.TERMINA_CON:
                term_mask = serie_str.str.endswith(termino)
            elif config.tipo == TipoBusqueda.EXPRESION_REGULAR:
                try:
                    term_mask = serie_str.str.contains(termino, na=False, regex=True)
                except:
                    term_mask = pd.Series([False] * len(serie))
            else:
                term_mask = serie_str.str.contains(termino, na=False, regex=False)
            
            mask = mask | term_mask
        
        return mask
    
    def filtrar_resultados(self, resultados: Dict[str, pd.DataFrame], filtros: Dict) -> Dict[str, pd.DataFrame]:
        """
        Filtra los resultados actuales basado en Fecha de Edición o Creación.
        """
        resultados_filtrados = {}
        
        for hoja, df in resultados.items():
            if df.empty:
                continue
                
            df_filtrado = df.copy()
            mask = pd.Series([True] * len(df_filtrado))
            
            # 1. Filtro de Fecha (Busca columnas datetime)
            if filtros.get('fecha_inicio') or filtros.get('fecha_fin'):
                date_cols = df_filtrado.select_dtypes(include=['datetime']).columns
                # Si hay columnas de fecha, usamos la primera o todas
                if not date_cols.empty:
                    # Usamos una máscara combinada: si CUALQUIER columna de fecha cumple, pasa
                    date_mask = pd.Series([False] * len(df_filtrado))
                    for col in date_cols:
                        col_mask = pd.Series([True] * len(df_filtrado))
                        if filtros.get('fecha_inicio'):
                            col_mask &= (df_filtrado[col] >= pd.to_datetime(filtros['fecha_inicio']))
                        if filtros.get('fecha_fin'):
                            col_mask &= (df_filtrado[col] <= pd.to_datetime(filtros['fecha_fin']) + timedelta(days=1)) # Incluir fin del día
                        date_mask |= col_mask
                    mask &= date_mask

            if mask.any():
                resultados_filtrados[hoja] = df_filtrado[mask]
                
        return resultados_filtrados

    def aplicar_filtros(self, resultados: Dict[str, pd.DataFrame], filtros: Dict) -> Dict[str, pd.DataFrame]:
        """Aplica filtros adicionales a resultados existentes"""
        resultados_filtrados = {}
        
        for hoja, df in resultados.items():
            if df.empty:
                continue
            
            df_filtrado = df.copy()
            mask = pd.Series([True] * len(df_filtrado))
            
            # Aplicar filtros por columna
            for col, valor in filtros.items():
                if col not in df_filtrado.columns:
                    continue
                
                if isinstance(valor, dict):
                    # Filtro complejo (rango, múltiples valores, etc.)
                    if 'min' in valor and 'max' in valor:
                        mask = mask & (df_filtrado[col] >= valor['min']) & (df_filtrado[col] <= valor['max'])
                    elif 'valores' in valor:
                        mask = mask & df_filtrado[col].isin(valor['valores'])
  