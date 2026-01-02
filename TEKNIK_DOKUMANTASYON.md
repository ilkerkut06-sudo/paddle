# Plaka Tanıma Sistemi - Teknik Dokümantasyon

## Mimari Genel Bakış

### Katmanlı Mimari
```
┌─────────────────────────────────────────────┐
│           Frontend (React)                   │
│  - Canlı kamera görüntüsü                   │
│  - Plaka animasyonları                      │
│  - Geçmiş kayıtlar                          │
└─────────────────────────────────────────────┘
                    ↕ WebSocket
┌─────────────────────────────────────────────┐
│         Backend (FastAPI)                    │
│  ┌─────────────────────────────────────┐   │
│  │     API Layer (server.py)            │   │
│  └─────────────────────────────────────┘   │
│                    ↓                         │
│  ┌─────────────────────────────────────┐   │
│  │   Service Layer (services/)          │   │
│  │  - CameraService                     │   │
│  │  - PlateRecognitionService           │   │
│  └─────────────────────────────────────┘   │
│                    ↓                         │
│  ┌─────────────────────────────────────┐   │
│  │  Detection Layer (detection/)        │   │
│  │  - YOLOv10Detector                   │   │
│  │  - PaddleOCRReader                   │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────────┐
│           MongoDB                            │
│  - plates collection                         │
└─────────────────────────────────────────────┘
```

## Modül Detayları

### 1. Detection Layer (detection/)

#### YOLOv10Detector (`yolo_detector.py`)
**Sorumluluk:** Kamera görüntülerinden plaka tespiti

**Özellikler:**
- YOLOv10 model yükleme
- Frame'lerde plaka tespiti
- Bounding box koordinatları döndürme
- Plaka bölgesi kesme

**Kullanım:**
```python
from detection import YOLOv10Detector

detector = YOLOv10Detector(
    model_path="modeller/best.pt",
    conf_threshold=0.5
)

detections = detector.detect(frame)
for x1, y1, x2, y2, conf in detections:
    plate_img = detector.extract_plate_region(frame, (x1, y1, x2, y2, conf))
```

**Parametreler:**
- `conf_threshold`: Minimum güven değeri (0.0-1.0)
  - Düşük değer: Daha fazla tespit, daha fazla yanlış pozitif
  - Yüksek değer: Daha az tespit, daha yüksek doğruluk

#### PaddleOCRReader (`ocr_reader.py`)
**Sorumluluk:** Plaka görüntüsünden metin okuma

**Özellikler:**
- Görüntü ön işleme (CLAHE, denoising, threshold)
- PaddleOCR ile metin okuma
- Türk plaka formatına uyarlama
- Karakter düzeltme (O→0, I→1, vb.)

**Kullanım:**
```python
from detection import PaddleOCRReader

ocr = PaddleOCRReader(lang='en')
plate_text = ocr.read_plate(plate_img)
# Çıktı: "34 ABC 1234"
```

**Plaka Format Temizleme:**
- Boşlukları kaldırma
- Büyük harfe çevirme
- Özel karakterleri temizleme
- Türk plaka regex: `^(\d{1,2})([A-Z]{1,3})(\d{2,5})$`
- Format: `XX ABC 1234`

### 2. Service Layer (services/)

#### CameraService (`camera_service.py`)
**Sorumluluk:** Kamera akışı yönetimi

**Özellikler:**
- Webcam veya RTSP stream desteği
- Threading ile arka plan frame okuma
- Thread-safe frame erişimi (lock mekanizması)
- Otomatik yeniden bağlanma

**Kullanım:**
```python
from services import CameraService

camera = CameraService(camera_source=0)  # 0 = webcam
camera.start()

while True:
    frame = camera.get_frame()
    if frame is not None:
        # Frame işle
        pass

camera.stop()
```

**Kamera Kaynakları:**
- `0`: Varsayılan webcam
- `1, 2, ...`: Ek USB kameralar
- `"rtsp://..."`: RTSP stream (gelecek versiyon)

#### PlateRecognitionService (`plate_service.py`)
**Sorumluluk:** Plaka tespit ve okuma iş mantığı

**Özellikler:**
- Frame işleme pipeline'ı
- Cooldown mekanizması (aynı plakayı tekrar okumayı önler)
- Base64 görüntü encoding
- Tespit sonuçlarını birleştirme

**Kullanım:**
```python
from services import PlateRecognitionService

service = PlateRecognitionService(yolo_model_path="modeller/best.pt")

result = service.process_frame(frame)
# result = {
#     'detections': [...],
#     'plates_read': [...],
#     'frame_with_boxes': 'data:image/jpeg;base64,...',
#     'timestamp': '2024-...'
# }
```

**Cooldown Mekanizması:**
- Varsayılan: 3 saniye
- Amaç: Aynı plakayı tekrar tekrar kaydetmemek
- Son okunan plakaları ve zamanlarını tutar

### 3. API Layer (server.py)

#### REST Endpoints

**GET /api/**
- Sistem durumu kontrolü
- Dönüş: `{"message": "Plaka Tanıma Sistemi API"}`

**POST /api/camera/start**
- Kamerayı başlatır
- Body: `{"source": 0}`
- Model kontrolü yapar
- Servisleri başlatır

**POST /api/camera/stop**
- Kamerayı durdurur
- Kaynakları temizler

**GET /api/plates**
- Kayıtlı plakaları listeler
- Query param: `limit` (varsayılan: 50)
- Sıralama: En yeni → En eski

**DELETE /api/plates/{plate_id}**
- Belirli plaka kaydını siler
- Path param: `plate_id` (UUID)

#### WebSocket Endpoint

**WS /api/ws/camera**
- Canlı kamera akışı
- Gerçek zamanlı plaka tespiti
- ~20 FPS (50ms interval)

**Mesaj Formatı:**
```json
{
  "type": "frame",
  "data": {
    "image": "data:image/jpeg;base64,...",
    "detections": [
      {
        "bbox": {"x1": 100, "y1": 200, "x2": 300, "y2": 280},
        "confidence": 0.92,
        "plate_text": "34 ABC 1234"
      }
    ],
    "plates_read": [
      {
        "plate_number": "34 ABC 1234",
        "confidence": 0.92,
        "bbox": {...}
      }
    ]
  }
}
```

**Hata Mesajı:**
```json
{
  "type": "error",
  "message": "Kamera servisi başlatılmamış"
}
```

## Veri Modelleri

### MongoDB Schema

**plates Collection:**
```javascript
{
  _id: ObjectId("..."),
  id: "uuid-string",
  plate_number: "34 ABC 1234",
  confidence: 0.92,
  timestamp: ISODate("2024-01-15T10:30:00.000Z"),
  image_data: "data:image/jpeg;base64,..." // Opsiyonel
}
```

**İndeksler:**
```javascript
db.plates.createIndex({ timestamp: -1 })
db.plates.createIndex({ plate_number: 1 })
```

## Frontend Mimarisi

### Komponent Yapısı

**App.js:**
- Ana uygulama komponenti
- State yönetimi (hooks)
- WebSocket bağlantısı
- API çağrıları

**TurkishPlate Komponenti:**
- Türk plakası gösterimi
- Zoom animasyonu
- Glow efekti
- Otomatik kaybolma

### State Management

```javascript
const [cameraActive, setCameraActive] = useState(false)
const [cameraImage, setCameraImage] = useState(null)
const [detections, setDetections] = useState([])
const [plateHistory, setPlateHistory] = useState([])
const [currentPlate, setCurrentPlate] = useState(null)
const [plateAnimation, setPlateAnimation] = useState(null)
```

### WebSocket İletişimi

```javascript
// Bağlantı
const wsUrl = BACKEND_URL.replace('http', 'ws')
const ws = new WebSocket(`${wsUrl}/api/ws/camera`)

// Mesaj işleme
ws.onmessage = (event) => {
  const data = JSON.parse(event.data)
  // Frame veya hata işle
}
```

### Animasyonlar

**Plaka Zoom Animasyonu:**
1. **Zoom In** (0.5s): `scale(0.3) → scale(1.1) → scale(1)`
2. **Glow** (2s): Parlama efekti (loop)
3. **Zoom Out** (0.3s): `scale(1) → scale(0.8)` + opacity fade

**CSS:**
```css
@keyframes plateZoomIn {
  0% { transform: scale(0.3) translateY(-50px); opacity: 0; }
  50% { transform: scale(1.1); opacity: 1; }
  100% { transform: scale(1); opacity: 1; }
}
```

## Performans Optimizasyonu

### Backend

**1. Frame İşleme:**
- Threading ile kamera okuma (ayrı thread)
- Async MongoDB işlemleri (Motor)
- Frame buffer (tek frame tutma)

**2. Model İnferrans:**
- Model bir kez yüklenir (singleton)
- Batch processing yerine single frame (gerçek zamanlı için)
- GPU otomatik algılanır

**3. OCR:**
- Görüntü ön işleme (kontrast, gürültü azaltma)
- Sadece tespit edilen bölgeye OCR
- Confidence threshold filtresi

### Frontend

**1. WebSocket:**
- 50ms interval (~20 FPS)
- Binary yerine base64 (daha kolay)
- Otomatik yeniden bağlanma

**2. Render:**
- React hooks (functional components)
- Conditional rendering
- CSS animations (GPU accelerated)

## Güvenlik

### Backend

**1. CORS:**
- Ortam değişkeninden alınır (`CORS_ORIGINS`)
- Production için kısıtlayın: `CORS_ORIGINS=https://yourdomain.com`

**2. MongoDB:**
- Local bağlantı varsayılan
- Production için authentication ekleyin
- Network izolasyonu

**3. File Upload:**
- Model dosyası local (kullanıcı upload yok)
- Path traversal koruması

### Frontend

**1. WebSocket:**
- Same-origin policy
- Automatic reconnection limit

**2. API Calls:**
- Environment variables (.env)
- Axios timeout (varsayılan)

## Deployment

### Production Checklist

**Backend:**
- [ ] CORS_ORIGINS'i düzenle
- [ ] MongoDB authentication ekle
- [ ] Gunicorn kullan (uvicorn yerine)
- [ ] Nginx reverse proxy
- [ ] SSL sertifikası
- [ ] Logging seviyesi ayarla
- [ ] Health check endpoint

**Frontend:**
- [ ] Build: `yarn build`
- [ ] Static file serving
- [ ] Environment variables
- [ ] CDN (opsiyonel)

**Database:**
- [ ] MongoDB authentication
- [ ] Backup stratejisi
- [ ] İndeksleme
- [ ] Connection pooling

### Docker (Gelecek)

```dockerfile
# Backend
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8001"]

# Frontend
FROM node:18-alpine
WORKDIR /app
COPY package.json yarn.lock .
RUN yarn install
COPY . .
RUN yarn build
CMD ["yarn", "start"]
```

## Test

### Unit Tests

```bash
# Backend
cd backend
pytest tests/

# Frontend
cd frontend
yarn test
```

### Integration Tests

```bash
# API tests
pytest tests/integration/

# E2E tests (Playwright)
playwright test
```

## Sorun Giderme

### Sık Karşılaşılan Hatalar

**1. Model Bulunamadı:**
- Çözüm: `backend/modeller/best.pt` dosyasını ekleyin
- Kontrol: Dosya adı tam olarak `best.pt` olmalı

**2. Kamera Açılamıyor:**
- Çözüm 1: Başka uygulamayı kapatın
- Çözüm 2: Kamera izinlerini kontrol edin
- Çözüm 3: Kamera source değiştirin (0, 1, 2)

**3. OCR Okuyamıyor:**
- Çözüm 1: Görüntü kalitesini artırın
- Çözüm 2: conf_threshold değerini düşürün
- Çözüm 3: Işık koşullarını iyileştirin

**4. MongoDB Bağlantı Hatası:**
- Çözüm 1: MongoDB'nin çalıştığını kontrol edin
- Çözüm 2: Port 27017'nin açık olduğunu kontrol edin
- Çözüm 3: .env dosyasındaki MONGO_URL'i kontrol edin

## Gelecek Geliştirmeler

### v1.1.0 (RTSP Kamera)
- RTSP stream desteği
- Çoklu kamera desteği
- Kamera kaynak seçimi UI

### v1.2.0 (İstatistikler)
- Plaka istatistikleri
- Günlük/haftalık raporlar
- Grafik ve chartlar
- Export (CSV, PDF)

### v1.3.0 (Bildirimler)
- E-posta bildirimleri
- SMS/Telegram entegrasyonu
- Webhook desteği
- Kara liste/beyaz liste

### v1.4.0 (Gelişmiş Özellikler)
- Plaka sorgulama API
- Kamera planlaması (zaman bazlı)
- Multi-user desteği
- Role-based access control

## Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen pull request gönderin.

## Lisans

MIT License - Eğitim ve araştırma amaçlıdır.

## İletişim

Sorularınız için GitHub Issues kullanın.
