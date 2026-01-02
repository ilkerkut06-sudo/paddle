"""
Demo/Test Modülü - Model olmadan test için
Bu modül, gerçek model olmadan sistemi test etmek için kullanılabilir.
"""
import numpy as np
import cv2
import random


class MockYOLODetector:
    """Model olmadan test için mock YOLO detector"""
    
    def __init__(self):
        self.plates = [
            "34 ABC 1234",
            "06 XYZ 5678",
            "35 DEF 9012",
            "16 GHI 3456",
            "41 JKL 7890"
        ]
    
    def detect(self, frame):
        """Rastgele plaka tespiti simülasyonu"""
        if random.random() > 0.7:  # %30 tespit şansı
            h, w = frame.shape[:2]
            # Rastgele bir bölge
            x1 = random.randint(int(w * 0.2), int(w * 0.5))
            y1 = random.randint(int(h * 0.3), int(h * 0.5))
            x2 = x1 + random.randint(150, 250)
            y2 = y1 + random.randint(60, 100)
            
            conf = random.uniform(0.6, 0.95)
            return [(x1, y1, x2, y2, conf)]
        return []
    
    def extract_plate_region(self, frame, bbox):
        """Plaka bölgesini kes"""
        x1, y1, x2, y2 = bbox[:4]
        return frame[y1:y2, x1:x2]


class MockOCRReader:
    """Model olmadan test için mock OCR reader"""
    
    def __init__(self):
        self.plates = [
            "34 ABC 1234",
            "06 XYZ 5678", 
            "35 DEF 9012",
            "16 GHI 3456",
            "41 JKL 7890"
        ]
    
    def read_plate(self, plate_img):
        """Rastgele plaka numarası döndür"""
        if plate_img.size > 0:
            return random.choice(self.plates)
        return ""


def create_test_service(use_mock=False):
    """
    Test servisi oluştur
    
    Args:
        use_mock: True ise mock modüller kullan, False ise gerçek modüller
    
    Returns:
        (detector, ocr_reader) tuple
    """
    if use_mock:
        return MockYOLODetector(), MockOCRReader()
    else:
        from detection import YOLOv10Detector, PaddleOCRReader
        model_path = "/app/backend/modeller/best.pt"
        detector = YOLOv10Detector(model_path)
        ocr_reader = PaddleOCRReader()
        return detector, ocr_reader
