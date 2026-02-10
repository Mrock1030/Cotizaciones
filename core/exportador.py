# core/exportador.py
import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

class Exportador:
    """Clase para exportar resultados a diferentes formatos"""
    
    def __init__(self, resultados: Dict[str, pd.DataFrame]):
        self.resultados = resultados
        self.formato_fecha = '%Y-%m-%d %H:%M:%S'
    
    def exportar_excel(self, ruta: str = None) -> str:
        """Exporta resultados a Excel"""
        if not ruta:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            ruta = f"resultados_cotizaciones_{timestamp}.xlsx"
        
        try:
            with pd.ExcelWriter(ruta, engine='openpyxl') as writer:
                for hoja, df in self.resultados.items():
                    # Limpiar nombre de hoja (máx 31 caracteres, sin caracteres inválidos)
                    nombre_hoja = self._limpiar_nombre_hoja(hoja)[:31]
                    
                    # Exportar DataFrame
                    df.to_excel(writer, sheet_name=nombre_hoja, index=False)
                    
                    # Ajustar anchos de columna
                    worksheet = writer.sheets[nombre_hoja]
                    for idx, col in enumerate(df.columns):
                        column_width = max(
                            len(str(col)) * 1.2,
                            df[col].astype(str).str.len().max() * 1.1
                        )
                        worksheet.column_dimensions[chr(65 + idx)].width = min(column_width, 50)
                
                writer.save()
            
            print(f"✅ Resultados exportados a: {ruta}")
            return ruta
            
        except Exception as e:
            print(f"❌ Error al exportar a Excel: {e}")
            raise
    
    def exportar_csv(self, ruta_base: str = None) -> str:
        """Exporta resultados a múltiples archivos CSV"""
        archivos_exportados = []
        
        try:
            for hoja, df in self.resultados.items():
                if ruta_base:
                    nombre_archivo = f"{ruta_base}_{self._limpiar_nombre_archivo(hoja)}.csv"
                else:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    nombre_archivo = f"resultados_{self._limpiar_nombre_archivo(hoja)}_{timestamp}.csv"
                
                # Exportar DataFrame
                df.to_csv(nombre_archivo, index=False, encoding='utf-8-sig')
                archivos_exportados.append(nombre_archivo)
                
                print(f"✅ Hoja '{hoja}' exportada a: {nombre_archivo}")
            
            return ", ".join(archivos_exportados)
            
        except Exception as e:
            print(f"❌ Error al exportar a CSV: {e}")
            raise
    
    def exportar_json(self, ruta: str = None) -> str:
        """Exporta resultados a JSON"""
        if not ruta:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            ruta = f"resultados_cotizaciones_{timestamp}.json"
        
        try:
            # Convertir DataFrames a diccionarios
            datos_json = {}
            
            for hoja, df in self.resultados.items():
                # Convertir fechas a strings
                df_export = df.copy()
                
                for col in df_export.columns:
                    if pd.api.types.is_datetime64_any_dtype(df_export[col]):
                        df_export[col] = df_export[col].dt.strftime(self.formato_fecha)
                
                # Convertir a lista de diccionarios
                datos_json[hoja] = df_export.to_dict('records')
            
            # Agregar metadatos
            resultado_completo = {
                'metadata': {
                    'fecha_exportacion': datetime.now().strftime(self.formato_fecha),
                    'total_hojas': len(self.resultados),
                    'total_registros': sum(len(df) for df in self.resultados.values())
                },
                'datos': datos_json
            }
            
            # Exportar a JSON
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump(resultado_completo, f, ensure_ascii=False, indent=2)
            
            print(f"✅ Resultados exportados a JSON: {ruta}")
            return ruta
            
        except Exception as e:
            print(f"❌ Error al exportar a JSON: {e}")
            raise
    
    def _limpiar_nombre_hoja(self, nombre: str) -> str:
        """Limpia nombres de hojas para Excel"""
        caracteres_invalidos = ['[', ']', ':', '*', '?', '/', '\\']
        for char in caracteres_invalidos:
            nombre = nombre.replace(char, '_')
        return nombre
    
    def _limpiar_nombre_archivo(self, nombre: str) -> str:
        """Limpia nombres de archivos"""
        caracteres_invalidos = ['<', '>', ':', '"', '|', '?', '*', '/', '\\']
        for char in caracteres_invalidos:
            nombre = nombre.replace(char, '_')
        return nombre.replace(' ', '_')