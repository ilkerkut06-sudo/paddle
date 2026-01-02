"""
Plaka Tespit ve Okuma Modülleri
"""
from .yolo_detector import YOLOv10Detector
from .ocr_reader import PaddleOCRReader

__all__ = ['YOLOv10Detector', 'PaddleOCRReader']
