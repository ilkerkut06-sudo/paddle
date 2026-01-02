"""
YOLOv10 Plaka Tespit Modülü
Bu modül, kamera görüntülerinden plaka tespiti yapar.
"""
import cv2
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class YOLOv10Detector:
    """YOLOv10 tabanlı plaka tespit sınıfı"""
    
    def __init__(self, model_path: str, conf_threshold: float = 0.5):
        """
        Args:
            model_path: YOLOv10 model dosyasının yolu
            conf_threshold: Güven eşiği (0-1 arası)
        """
        self.model_path = Path(model_path)
        self.conf_threshold = conf_threshold
        self.model = None
        
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model dosyası bulunamadı: {model_path}")
        
        self._load_model()
    
    def _load_model(self):
        """Model yükleme işlemi"""
        try:
            from ultralytics import YOLO
            self.model = YOLO(str(self.model_path))
            logger.info(f"YOLOv10 modeli yüklendi: {self.model_path}")
        except Exception as e:
            logger.error(f"Model yükleme hatası: {e}")
            raise
    
    def detect(self, frame: np.ndarray):
        """
        Kare içinde plaka tespiti yapar
        
        Args:
            frame: OpenCV formatında görüntü (BGR)
        
        Returns:
            list: Tespit edilen plaka bölgeleri [(x1, y1, x2, y2, confidence), ...]
        """
        if self.model is None:
            logger.error("Model yüklenmemiş!")
            return []
        
        try:
            results = self.model(frame, conf=self.conf_threshold, verbose=False)
            detections = []
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = float(box.conf[0].cpu().numpy())
                    detections.append((int(x1), int(y1), int(x2), int(y2), conf))
            
            return detections
        except Exception as e:
            logger.error(f"Tespit hatası: {e}")
            return []
    
    def extract_plate_region(self, frame: np.ndarray, bbox: tuple) -> np.ndarray:
        """
        Tespit edilen bölgeden plaka görüntüsünü keser
        
        Args:
            frame: Orijinal görüntü
            bbox: (x1, y1, x2, y2, conf) formatında bbox
        
        Returns:
            Kesilmiş plaka görüntüsü
        """
        x1, y1, x2, y2 = bbox[:4]
        plate_img = frame[y1:y2, x1:x2]
        return plate_img
