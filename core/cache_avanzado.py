# core/cache_avanzado.py
import pickle
import hashlib
import os
import json
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class CacheEntry:
    """Entrada de caché con metadatos"""
    data: Any
    timestamp: datetime
    hits: int = 0
    size: int = 0

class CacheAvanzado:
    """Sistema de caché avanzado con persistencia"""
    
    def __init__(self, cache_dir: str = ".cache_mcp", ttl_minutes: int = 60, max_size_mb: int = 100):
        self.cache_dir = Path(cache_dir)
        self.ttl = timedelta(minutes=ttl_minutes)
        self.max_size = max_size_mb * 1024 * 1024  # Convertir a bytes
        
        # Crear directorio de caché si no existe
        self.cache_dir.mkdir(exist_ok=True)
        
        # Cargar índice de caché
        self.cache_index = self._cargar_indice()
        
        # Limpiar caché expirada al inicio
        self.limpiar_expirados()
    
    def _cargar_indice(self) -> Dict[str, Dict]:
        """Carga el índice de caché desde disco"""
        index_file = self.cache_dir / "index.json"
        
        if index_file.exists():
            try:
                with open(index_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _guardar_indice(self):
        """Guarda el índice de caché en disco"""
        index_file = self.cache_dir / "index.json"
        
        with open(index_file, 'w') as f:
            json.dump(self.cache_index, f, default=str)
    
    def generar_clave(self, *args, **kwargs) -> str:
        """Genera una clave única para los parámetros"""
        # Crear string única basada en parámetros
        param_str = json.dumps({
            'args': args,
            'kwargs': kwargs
        }, sort_keys=True, default=str)
        
        return hashlib.sha256(param_str.encode()).hexdigest()[:32]
    
    def obtener(self, clave: str) -> Optional[Any]:
        """Obtiene datos del caché si existen y son válidos"""
        if clave not in self.cache_index:
            return None
        
        entrada_info = self.cache_index[clave]
        
        # Verificar si ha expirado
        fecha_creacion = datetime.fromisoformat(entrada_info['timestamp'])
        if datetime.now() - fecha_creacion > self.ttl:
            self.eliminar(clave)
            return None
        
        try:
            # Cargar datos desde archivo
            cache_file = self.cache_dir / f"{clave}.pkl"
            
            if not cache_file.exists():
                self.eliminar(clave)
                return None
            
            with open(cache_file, 'rb') as f:
                datos = pickle.load(f)
            
            # Actualizar hits
            entrada_info['hits'] += 1
            entrada_info['last_access'] = datetime.now().isoformat()
            self._guardar_indice()
            
            return datos
            
        except Exception as e:
            print(f"⚠️  Error al cargar caché: {e}")
            self.eliminar(clave)
            return None
    
    def guardar(self, clave: str, datos: Any):
        """Guarda datos en caché"""
        try:
            # Verificar tamaño máximo
            self._verificar_espacio()
            
            # Guardar datos en archivo
            cache_file = self.cache_dir / f"{clave}.pkl"
            
            with open(cache_file, 'wb') as f:
                pickle.dump(datos, f, protocol=pickle.HIGHEST_PROTOCOL)
            
            # Actualizar índice
            entrada_info = {
                'timestamp': datetime.now().isoformat(),
                'last_access': datetime.now().isoformat(),
                'hits': 0,
                'size': cache_file.stat().st_size,
                'file': str(cache_file)
            }
            
            self.cache_index[clave] = entrada_info
            self._guardar_indice()
            
        except Exception as e:
            print(f"⚠️  Error al guardar en caché: {e}")
    
    def eliminar(self, clave: str):
        """Elimina una entrada de caché"""
        if clave in self.cache_index:
            try:
                # Eliminar archivo
                cache_file = Path(self.cache_index[clave]['file'])
                if cache_file.exists():
                    cache_file.unlink()
                
                # Eliminar del índice
                del self.cache_index[clave]
                self._guardar_indice()
                
            except Exception as e:
                print(f"⚠️  Error al eliminar caché: {e}")
    
    def limpiar_expirados(self):
        """Limpia todas las entradas expiradas"""
        claves_a_eliminar = []
        
        for clave, entrada_info in self.cache_index.items():
            fecha_creacion = datetime.fromisoformat(entrada_info['timestamp'])
            if datetime.now() - fecha_creacion > self.ttl:
                claves_a_eliminar.append(clave)
        
        for clave in claves_a_eliminar:
            self.eliminar(clave)
    
    def limpiar_todo(self):
        """Limpia todo el caché"""
        try:
            # Eliminar todos los archivos .pkl
            for file in self.cache_dir.glob("*.pkl"):
                file.unlink()
            
            # Reiniciar índice
            self.cache_index = {}
            self._guardar_indice()
            
        except Exception as e:
            print(f"⚠️  Error al limpiar caché: {e}")
    
    def estadisticas(self) -> Dict[str, Any]:
        """Obtiene estadísticas del caché"""
        total_entradas = len(self.cache_index)
        total_hits = sum(entrada.get('hits', 0) for entrada in self.cache_index.values())
        total_size = sum(entrada.get('size', 0) for entrada in self.cache_index.values())
        
        entradas_activas = 0
        ahora = datetime.now()
        
        for entrada_info in self.cache_index.values():
            fecha_creacion = datetime.fromisoformat(entrada_info['timestamp'])
            if ahora - fecha_creacion <= self.ttl:
                entradas_activas += 1
        
        return {
            'total_entradas': total_entradas,
            'entradas_activas': entradas_activas,
            'total_hits': total_hits,
            'tamaño_total_mb': total_size / (1024 * 1024),
            'tamaño_max_mb': self.max_size / (1024 * 1024)
        }
    
    def _verificar_espacio(self):
        """Verifica y limpia espacio si es necesario"""
        tamaño_actual = sum(entrada.get('size', 0) for entrada in self.cache_index.values())
        
        if tamaño_actual >= self.max_size:
            # Ordenar por fecha de acceso (más antiguos primero)
            claves_ordenadas = sorted(
                self.cache_index.items(),
                key=lambda x: datetime.fromisoformat(x[1].get('last_access', x[1]['timestamp']))
            )
            
            # Eliminar entradas más antiguas hasta liberar espacio
            espacio_a_liberar = tamaño_actual - (self.max_size * 0.8)  # Liberar hasta 80%
            espacio_liberado = 0
            
            for clave, entrada_info in claves_ordenadas:
                if espacio_liberado >= espacio_a_liberar:
                    break
                
                self.eliminar(clave)
                espacio_liberado += entrada_info.get('size', 0)