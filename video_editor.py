"""
Módulo de procesamiento de video
Lógica principal para manipulación de videos usando FFmpeg
"""

import os
from typing import Optional
from moviepy import VideoFileClip, CompositeVideoClip, concatenate_videoclips


class VideoEditor:
    """Clase principal para edición de video"""
    
    def __init__(self):
        self.video_clip: Optional[VideoFileClip] = None
        self.current_file: Optional[str] = None
        self.duration: float = 0
        self.fps: float = 30
        self.resolution = (1920, 1080)
        self.aspect_ratio = "16:9"
        self.proxy_quality = "No generar Proxy"
        
    def load_video(self, file_path: str) -> bool:
        """Cargar un archivo de video"""
        try:
            if not os.path.exists(file_path):
                return False
                
            self.video_clip = VideoFileClip(file_path)
            self.current_file = file_path
            self.duration = self.video_clip.duration
            self.fps = self.video_clip.fps
            self.resolution = self.video_clip.size
            return True
            
        except Exception as e:
            print(f"Error al cargar video: {e}")
            return False
            
    def has_video(self) -> bool:
        """Verificar si hay un video cargado"""
        return self.video_clip is not None
        
    def get_duration(self) -> float:
        """Obtener duración del video en segundos"""
        return self.duration if self.video_clip else 0
        
    def get_resolution(self) -> tuple:
        """Obtener resolución del video"""
        return self.resolution if self.video_clip else (1920, 1080)
        
    def get_fps(self) -> float:
        """Obtener FPS del video"""
        return self.fps if self.video_clip else 30
        
    def set_aspect_ratio(self, aspect: str):
        """Establecer relación de aspecto"""
        self.aspect_ratio = aspect
        # Calcular resolución basada en el aspecto
        aspect_ratios = {
            "1:1": (1080, 1080),
            "4:5": (864, 1080),
            "9:16": (607, 1080),
            "16:9": (1920, 1080),
            "4:3": (1440, 1080),
            "2:1": (2160, 1080),
            "3:4": (810, 1080),
            "3:2": (1620, 1080),
            "2:3": (720, 1080),
            "1:2": (540, 1080),
            "5:4": (1350, 1080),
            "21:9": (2520, 1080)
        }
        if aspect in aspect_ratios:
            self.resolution = aspect_ratios[aspect]
            
    def set_proxy_quality(self, quality: str):
        """Establecer calidad del proxy"""
        self.proxy_quality = quality
        
    def trim_video(self, start_time: float, end_time: float) -> bool:
        """Recortar video entre start_time y end_time (segundos)"""
        if not self.video_clip:
            return False
            
        try:
            self.video_clip = self.video_clip.subclip(start_time, end_time)
            self.duration = self.video_clip.duration
            return True
            
        except Exception as e:
            print(f"Error al recortar video: {e}")
            return False
            
    def export_video(self, output_path: str, codec: str = 'libx264', 
                     bitrate: str = '5000k') -> bool:
        """Exportar video a archivo"""
        if not self.video_clip:
            return False
            
        try:
            self.video_clip.write_videofile(
                output_path,
                codec=codec,
                bitrate=bitrate,
                fps=self.fps,
                preset='medium',
                threads=4
            )
            return True
            
        except Exception as e:
            print(f"Error al exportar video: {e}")
            return False
            
    def get_frame_at_time(self, time: float):
        """Obtener frame en un tiempo específico"""
        if not self.video_clip:
            return None
            
        try:
            return self.video_clip.get_frame(time)
            
        except Exception as e:
            print(f"Error al obtener frame: {e}")
            return None
            
    def close(self):
        """Cerrar y liberar recursos"""
        if self.video_clip:
            self.video_clip.close()
            self.video_clip = None
        self.current_file = None
        self.duration = 0
