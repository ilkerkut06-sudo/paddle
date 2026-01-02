"""
PaddleOCR Plaka Okuma Modülü
Bu modül, tespit edilen plaka görüntüsünden metin okur.
"""
import cv2
import numpy as np
import re
import logging

logger = logging.getLogger(__name__)


class PaddleOCRReader:
    """PaddleOCR tabanlı plaka okuma sınıfı"""
    
    def __init__(self, lang: str = 'en'):
        """
        Args:
            lang: Dil kodu (tr Türkçe için 'en' kullanılabilir)
        """
        self.lang = lang
        self.ocr = None
        self._load_ocr()
    
    def _load_ocr(self):
        """OCR motorunu yükler"""
        try:
            from paddleocr import PaddleOCR
            self.ocr = PaddleOCR(
                use_angle_cls=True,
                lang=self.lang,
                show_log=False,
                use_gpu=False
            )
            logger.info("PaddleOCR yüklendi")
        except Exception as e:
            logger.error(f"OCR yükleme hatası: {e}")
            raise
    
    def read_plate(self, plate_img: np.ndarray) -> str:
        """
        Plaka görüntüsünden metin okur
        
        Args:
            plate_img: Plaka görüntüsü (BGR formatında)
        
        Returns:
            Okunan plaka metni (temizlenmiş)
        """
        if self.ocr is None:
            logger.error("OCR yüklenmemiş!")
            return ""
        
        try:
            # Görüntü ön işleme
            processed_img = self._preprocess(plate_img)
            
            # OCR ile okuma
            result = self.ocr.ocr(processed_img, cls=True)
            
            if not result or not result[0]:
                return ""
            
            # Tüm metinleri birleştir
            texts = []
            for line in result[0]:
                text = line[1][0]
                confidence = line[1][1]
                if confidence > 0.5:  # Güven eşiği
                    texts.append(text)
            
            plate_text = " ".join(texts)
            
            # Türk plaka formatına uyarla
            cleaned_plate = self._clean_plate_text(plate_text)
            
            return cleaned_plate
            
        except Exception as e:
            logger.error(f"OCR okuma hatası: {e}")
            return ""
    
    def _preprocess(self, img: np.ndarray) -> np.ndarray:
        """
        Görüntü ön işleme (kontrast artırma, gürültü azaltma)
        
        Args:
            img: Orijinal görüntü
        
        Returns:
            İşlenmiş görüntü
        """
        # Gri tonlamaya çevir
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Kontrast artırma (CLAHE)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Gürültü azaltma
        denoised = cv2.fastNlMeansDenoising(enhanced)
        
        # Threshold uygula
        _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return thresh
    
    def _clean_plate_text(self, text: str) -> str:
        """
        Plaka metnini temizler ve Türk plaka formatına uyarlar
        
        Türk plaka formatı: XX ABC 1234 (İl kodu + 1-3 harf + 2-4 rakam)
        
        Args:
            text: Ham plaka metni
        
        Returns:
            Temizlenmiş plaka metni
        """
        # Boşlukları kaldır ve büyük harfe çevir
        text = text.replace(" ", "").upper()
        
        # Karışabilecek karakterleri düzelt
        replacements = {
            'O': '0', 'I': '1', 'Z': '2', 'S': '5',
            'B': '8', 'G': '6', 'Q': '0'
        }
        
        # Sadece rakamlar ve harfler
        text = re.sub(r'[^A-Z0-9]', '', text)
        
        # Türk plaka formatı regex: İl kodu (01-81) + Harfler + Rakamlar
        # Örnek: 34ABC1234, 06XYZ999
        match = re.match(r'^(\d{1,2})([A-Z]{1,3})(\d{2,5})$', text)
        
        if match:
            il_kodu = match.group(1).zfill(2)  # İl kodu 2 haneli
            harfler = match.group(2)
            rakamlar = match.group(3)
            
            # Format: XX ABC 1234
            return f"{il_kodu} {harfler} {rakamlar}"
        
        # Format uymazsa olduğu gibi döndür
        return text if len(text) > 5 else ""
