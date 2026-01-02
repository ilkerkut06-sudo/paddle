# PLAKA TANIMA SİSTEMİ - HIZLI BAŞLANGIÇ

## 🎯 Sistem Özeti

YOLOv10 ve PaddleOCR kullanarak **gerçek zamanlı Türk plaka tanıma sistemi**.

- ✅ Modüler Python mimarisi (temiz, profesyonel kod)
- ✅ Web tabanlı arayüz (React)
- ✅ Canlı webcam desteği
- ✅ Zoom animasyonlu plaka gösterimi
- ✅ MongoDB ile kayıt sistemi
- ✅ Tamamen local çalışma (internet gerekmez)
- ✅ RTSP kamera hazırlığı (sonraki aşama)

---

## 📦 Kurulum (3 Adım)

### 1. Gereksinimleri Yükleyin
- Python 3.11: https://www.python.org/downloads/
- Node.js 18+: https://nodejs.org/
- MongoDB: https://www.mongodb.com/try/download/community

### 2. Kurulum Scriptini Çalıştırın
```bash
kurulum.bat
```

Bu script:
- Sanal ortam oluşturur (`venv/`)
- Tüm Python paketlerini kurar (YOLOv10, PaddleOCR, FastAPI, vb.)
- React bağımlılıklarını kurar

### 3. Model Dosyanızı Ekleyin
YOLOv10 modelinizi buraya kopyalayın:
```
backend/modeller/best.pt
```

---

## 🚀 Çalıştırma

### Sistemi Başlatın
```bash
baslat.bat
```

- Backend: http://localhost:8001
- Frontend: http://localhost:3000

### Tarayıcıda Açın
```
http://localhost:3000
```

1. "Kamerayı Başlat" butonuna tıklayın
2. Kameraya plaka gösterin
3. Plaka otomatik okunacak ve zoom efekti ile görünecek
4. Sağ panelde geçmiş kayıtlar listelenecek

### Durdurmak İçin
```bash
durdur.bat
```

---

## 📁 Proje Yapısı

```
plaka-tanima-sistemi/
│
├── backend/                      # Python Backend
│   ├── detection/                # Tespit modülleri
│   │   ├── yolo_detector.py      # YOLOv10 plaka tespiti
│   │   └── ocr_reader.py         # PaddleOCR metin okuma
│   │
│   ├── services/                 # İş mantığı
│   │   ├── camera_service.py     # Kamera akışı (threading)
│   │   └── plate_service.py      # Plaka işleme pipeline
│   │
│   ├── modeller/                 # Model dosyaları
│   │   └── best.pt               # YOLOv10 modeli (SİZ EKLEYIN)
│   │
│   ├── server.py                 # FastAPI sunucu + WebSocket
│   └── requirements.txt          # Python bağımlılıkları
│
├── frontend/                     # React Frontend
│   └── src/
│       ├── App.js                # Ana uygulama + WebSocket
│       └── index.css             # Stiller + animasyonlar
│
├── venv/                         # Python sanal ortamı
│
├── kurulum.bat                   # Kurulum scripti
├── baslat.bat                    # Başlatma scripti
├── durdur.bat                    # Durdurma scripti
│
├── README.md                     # Genel bilgi
├── KURULUM_NOTLARI.txt          # Detaylı kurulum
└── TEKNIK_DOKUMANTASYON.md      # Teknik mimari
```

---

## 🔧 Kullanılan Teknolojiler

### Backend (Python 3.11)
| Teknoloji | Amaç |
|-----------|------|
| **FastAPI** | Modern web framework |
| **Ultralytics YOLOv10** | Plaka tespiti |
| **PaddleOCR** | Metin okuma |
| **OpenCV** | Görüntü işleme |
| **Motor** | Async MongoDB driver |
| **WebSockets** | Gerçek zamanlı iletişim |

### Frontend (React 19)
| Teknoloji | Amaç |
|-----------|------|
| **React** | UI framework |
| **Tailwind CSS** | Modern stil |
| **Axios** | HTTP istekleri |
| **WebSocket API** | Canlı stream |

### Database
| Teknoloji | Amaç |
|-----------|------|
| **MongoDB** | NoSQL veritabanı |

---

## 📊 API Özeti

### REST Endpoints
- `GET /api/` - Sistem durumu
- `POST /api/camera/start` - Kamera başlat
- `POST /api/camera/stop` - Kamera durdur
- `GET /api/plates` - Plaka geçmişi
- `DELETE /api/plates/{id}` - Plaka sil

### WebSocket
- `WS /api/ws/camera` - Canlı kamera + plaka tespiti

---

## 🎨 Özellikler

### ✅ Gerçekleştirildi
- [x] YOLOv10 ile plaka tespiti
- [x] PaddleOCR ile Türk plaka okuma
- [x] Webcam desteği
- [x] WebSocket ile canlı görüntü
- [x] Zoom animasyonlu plaka gösterimi
- [x] MongoDB ile kayıt
- [x] Plaka geçmişi listesi
- [x] Modüler Python mimarisi
- [x] Tamamen local çalışma
- [x] BAT dosyaları ile kolay kurulum

### 🔮 Sonraki Aşama
- [ ] RTSP kamera desteği
- [ ] Çoklu kamera
- [ ] İstatistik ve raporlar
- [ ] Export (CSV, PDF)
- [ ] E-posta/SMS bildirimleri

---

## 🐛 Sorun Giderme

### Model Bulunamadı
```
Çözüm: YOLOv10 modelinizi backend/modeller/best.pt olarak kaydedin
```

### Kamera Açılamıyor
```
Çözüm 1: Başka bir uygulama kamerayı kullanıyor olabilir (Skype, Teams, vb.)
Çözüm 2: Windows Gizlilik ayarlarından kamera izni verin
Çözüm 3: Kamera bağlantısını kontrol edin
```

### MongoDB Hatası
```
Çözüm 1: MongoDB'yi başlatın: net start MongoDB
Çözüm 2: Docker ile: docker run -d -p 27017:27017 mongo:latest
```

### PaddleOCR Kurulum Hatası (Windows)
```
Çözüm: Visual C++ Redistributable kurun
Link: https://aka.ms/vs/17/release/vc_redist.x64.exe
```

---

## 📝 Python Modül Bilgileri

### Kullanılan Python Sürümü
**Python 3.11** (önerilen)

### Ana Paketler ve Sürümleri
```
ultralytics>=8.0.0      # YOLOv10
opencv-python>=4.8.0     # Görüntü işleme
paddleocr>=2.7.0         # OCR
paddlepaddle>=2.5.0      # PaddleOCR backend
fastapi==0.110.1         # Web framework
uvicorn==0.25.0          # ASGI server
motor==3.3.1             # Async MongoDB
websockets>=12.0         # WebSocket
numpy>=1.26.0            # Sayısal işlemler
```

### Desteklenen Python Sürümleri
- ✅ Python 3.9: Uyumlu
- ✅ Python 3.10: Uyumlu
- ⭐ Python 3.11: Önerilen (en stabil)
- ⚠️ Python 3.12: Bazı paketler henüz tam desteklemiyor

---

## 🎯 Test Senaryosu

### 1. İlk Test (Model Olmadan)
```bash
# Backend başladığında:
curl http://localhost:8001/api/
# Çıktı: {"message":"Plaka Tanıma Sistemi API"}
```

### 2. Model ile Test
1. YOLOv10 modelini `backend/modeller/best.pt` olarak kaydedin
2. `baslat.bat` çalıştırın
3. Tarayıcıda `http://localhost:3000` açın
4. "Kamerayı Başlat" butonuna tıklayın
5. Kameraya plaka gösterin (basılı plaka resmi de olabilir)
6. Plaka tespit edildiğinde:
   - Yeşil çerçeve ile işaretlenir
   - Zoom animasyonu ile ekrana gelir
   - 3 saniye sonra kaybolur
   - Sağ panelde kayıt görünür

---

## 📖 Dokümantasyon Dosyaları

| Dosya | İçerik |
|-------|--------|
| **README.md** | Genel bilgi ve hızlı başlangıç |
| **KURULUM_NOTLARI.txt** | Detaylı kurulum adımları |
| **TEKNIK_DOKUMANTASYON.md** | Mimari, API, kod detayları |
| **HIZLI_BASLANGIC.md** | Bu dosya - özet rehber |

---

## ⚙️ Konfigürasyon

### Backend (.env)
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=plaka_db
CORS_ORIGINS=*
```

### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## 🔐 Güvenlik Notları

- ⚠️ Sistem **local network** için tasarlanmıştır
- Production için:
  - CORS_ORIGINS'i düzenleyin
  - MongoDB authentication ekleyin
  - HTTPS kullanın
  - Nginx reverse proxy kurun

---

## 📞 Destek

- **GitHub Issues**: Sorun bildirimi
- **Dokümantasyon**: `TEKNIK_DOKUMANTASYON.md`
- **API Docs**: http://localhost:8001/docs

---

## 🎓 Öğrenme Kaynakları

### YOLOv10
- Ultralytics: https://docs.ultralytics.com/
- Model eğitimi: https://docs.ultralytics.com/modes/train/

### PaddleOCR
- Dokümantasyon: https://github.com/PaddlePaddle/PaddleOCR
- Dil desteği: https://paddleocr.readthedocs.io/

### FastAPI
- Tutorial: https://fastapi.tiangolo.com/tutorial/

---

## ✨ Sonuç

Modüler, temiz kodlanmış, sahada çalışmaya hazır bir plaka tanıma sistemi! 🎉

**Sonraki aşama:** RTSP kamera entegrasyonu için hazır altyapı mevcut.

**Başlamak için:** `kurulum.bat` → Model ekle → `baslat.bat` → Test et!
