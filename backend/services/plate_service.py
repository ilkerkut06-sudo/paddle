"""
Plaka Tespit ve Okuma Servisi
Ana iş mantığını yönetir
"""
import cv2
import numpy as np
import base64
import logging
from typing import Dict, List, Optional
from datetime import datetime, timezone
from ..detection import YOLOv10Detector, PaddleOCRReader

logger = logging.getLogger(__name__)


class PlateRecognitionService:
    """Plaka tespit ve okuma servisinin ana sınıfı"""
    
    def __init__(self, yolo_model_path: str):
        """
        Args:
            yolo_model_path: YOLOv10 model dosyasının yolu
        """
        self.detector = YOLOv10Detector(yolo_model_path, conf_threshold=0.5)
        self.ocr_reader = PaddleOCRReader(lang='en')
        self.last_plates = {}  # Son okunan plakalar (tekrar önleme için)
        self.plate_cooldown = 3  # Saniye (aynı plakayı tekrar okuma süresi)
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Bir frame'i işler, plaka tespiti ve okuma yapar
        
        Args:
            frame: OpenCV formatında görüntü
        
        Returns:
            İşleme sonuçları (plakalar, koordinatlar, vs.)
        """
        result = {
            'detections': [],
            'plates_read': [],
            'frame_with_boxes': None,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        
        try:
            # 1. Plaka tespiti
            detections = self.detector.detect(frame)
            
            if not detections:
                return result
            
            # Çizim için frame kopyası
            frame_copy = frame.copy()
            
            # 2. Her tespit için OCR
            for detection in detections:
                x1, y1, x2, y2, conf = detection
                
                # Plaka bölgesini kes
                plate_img = self.detector.extract_plate_region(frame, detection)
                
                if plate_img.size == 0:
                    continue
                
                # OCR ile oku
                plate_text = self.ocr_reader.read_plate(plate_img)
                
                if plate_text and len(plate_text) > 5:
                    # Tekrar kontrolü
                    if not self._is_cooldown(plate_text):
                        result['plates_read'].append({
                            'plate_number': plate_text,
                            'confidence': round(conf, 2),
                            'bbox': {'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2}
                        })
                        
                        # Cooldown kaydet
                        self.last_plates[plate_text] = datetime.now(timezone.utc)
                    
                    # Çerçeve çiz (yeşil = okunan, mavi = tespit)
                    color = (0, 255, 0) if plate_text else (255, 0, 0)
                    cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, 2)
                    
                    # Plaka numarasını yaz
                    cv2.putText(
                        frame_copy, plate_text, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2
                    )
                
                result['detections'].append({
                    'bbox': {'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2},
                    'confidence': round(conf, 2),
                    'plate_text': plate_text
                })
            
            # Frame'i base64'e çevir
            result['frame_with_boxes'] = self._frame_to_base64(frame_copy)
            
        except Exception as e:
            logger.error(f"Frame işleme hatası: {e}")
        
        return result
    
    def _is_cooldown(self, plate_text: str) -> bool:
        """
        Plaka cooldown kontrolü yapar
        
        Args:
            plate_text: Plaka numarası
        
        Returns:
            True ise cooldown aktif (tekrar okuma)
        """
        if plate_text not in self.last_plates:
            return False
        
        last_time = self.last_plates[plate_text]
        elapsed = (datetime.now(timezone.utc) - last_time).total_seconds()
        
        if elapsed > self.plate_cooldown:
            return False
        
        return True
    
    def _frame_to_base64(self, frame: np.ndarray) -> str:
        """
        Frame'i base64 string'e çevirir
        
        Args:
            frame: OpenCV frame
        
        Returns:
            Base64 encoded JPEG string
        """
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        jpg_as_text = base64.b64encode(buffer).decode('utf-8')
        return f"data:image/jpeg;base64,{jpg_as_text}"
