"""
Kamera Servisi
Webcam ve RTSP kamera akışlarını yönetir
"""
import cv2
import numpy as np
import logging
from typing import Optional
import threading
import time

logger = logging.getLogger(__name__)


class CameraService:
    """Kamera akışı yönetim servisi"""
    
    def __init__(self, camera_source: int = 0):
        """
        Args:
            camera_source: Kamera kaynağı (0: webcam, veya RTSP URL)
        """
        self.camera_source = camera_source
        self.cap = None
        self.is_running = False
        self.current_frame = None
        self.lock = threading.Lock()
        self._thread = None
    
    def start(self) -> bool:
        """Kamera akışını başlatır"""
        try:
            self.cap = cv2.VideoCapture(self.camera_source)
            
            if not self.cap.isOpened():
                logger.error(f"Kamera açılamadı: {self.camera_source}")
                return False
            
            # Kamera ayarları
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()
            
            logger.info(f"Kamera başlatıldı: {self.camera_source}")
            return True
            
        except Exception as e:
            logger.error(f"Kamera başlatma hatası: {e}")
            return False
    
    def _capture_loop(self):
        """Kamera görüntülerini sürekli okur"""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                if ret:
                    with self.lock:
                        self.current_frame = frame.copy()
                else:
                    logger.warning("Kamera frame okunamadı")
                    time.sleep(0.1)
            except Exception as e:
                logger.error(f"Frame okuma hatası: {e}")
                time.sleep(0.1)
    
    def get_frame(self) -> Optional[np.ndarray]:
        """
        Güncel frame'i döndürür
        
        Returns:
            OpenCV formatında görüntü veya None
        """
        with self.lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None
    
    def stop(self):
        """Kamera akışını durdurur"""
        self.is_running = False
        
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        
        if self.cap is not None:
            self.cap.release()
        
        logger.info("Kamera durduruldu")
    
    def __del__(self):
        """Destructor - kaynakları temizler"""
        self.stop()
