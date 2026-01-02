# PLAKA TANIMA SİSTEMİ

YOLOv10 ve PaddleOCR kullanarak gerçek zamanlı plaka tanıma sistemi.

## 🚀 Özellikler

- **YOLOv10** ile hızlı ve doğru plaka tespiti
- **PaddleOCR** ile Türk plaka okuma
- Gerçek zamanlı webcam desteği
- WebSocket üzerinden canlı görüntü akışı
- Zoom efekti ile plaka animasyonu
- MongoDB ile plaka geçmişi kaydetme
- Modüler ve genişletilebilir mimari
- Tamamen local çalışma (dış bağımlılık yok)
- RTSP kamera desteği (gelecek sürüm)

## 📋 Gereksinimler

### Yazılım Gereksinimleri
- **Python 3.11** - [İndir](https://www.python.org/downloads/)
- **Node.js 18+** ve **Yarn** - [İndir](https://nodejs.org/)
- **MongoDB** - [İndir](https://www.mongodb.com/try/download/community)

### Donanım Önerileri
- En az 8GB RAM
- Webcam veya RTSP kamera
- (Opsiyonel) NVIDIA GPU - CUDA desteği ile daha hızlı çalışır

## 🛠️ Kurulum

### 1. Model Dosyasını Ekleyin
YOLOv10 model dosyanızı şu dizine kopyalayın:
```
backend/modeller/best.pt
```

### 2. Kurulum Scriptini Çalıştırın
```bash
kurulum.bat
```

Bu script:
- Python sanal ortamı oluşturur
- Tüm backend bağımlılıklarını kurar (YOLOv10, PaddleOCR, FastAPI, vb.)
- Frontend bağımlılıklarını kurar (React, vb.)

### 3. MongoDB'yi Başlatın
```bash
# Docker ile (önerilen)
docker run -d -p 27017:27017 --name mongodb mongo:latest

# Veya Windows Service olarak başlatın
net start MongoDB
```

## 🚀 Kullanım

### Sistemi Başlatma
```bash
baslat.bat
```

Bu script:
- Backend'i başlatır (Port: 8001)
- Frontend'i başlatır (Port: 3000)
- Tarayıcıda otomatik olarak açılır

### Sistemi Durdurma
```bash
durdur.bat
```

## 📁 Proje Yapısı

```
plaka-tanima-sistemi/
├── backend/
│   ├── detection/              # Tespit modülleri
│   │   ├── yolo_detector.py    # YOLOv10 tespit
│   │   └── ocr_reader.py       # PaddleOCR okuma
│   ├── services/               # İş mantığı servisleri
│   │   ├── camera_service.py   # Kamera yönetimi
│   │   └── plate_service.py    # Plaka işleme
│   ├── modeller/               # Model dosyaları
│   │   └── best.pt             # YOLOv10 modeli (siz ekleyeceksiniz)
│   ├── server.py               # FastAPI sunucusu
│   ├── requirements.txt        # Python bağımlılıkları
│   └── .env                    # Ortam değişkenleri
├── frontend/
│   ├── src/
│   │   ├── App.js              # Ana React komponenti
│   │   └── index.css           # Stiller ve animasyonlar
│   └── package.json            # Node.js bağımlılıkları
├── venv/                       # Python sanal ortamı
├── kurulum.bat                 # Kurulum scripti
├── baslat.bat                  # Başlatma scripti
├── durdur.bat                  # Durdurma scripti
└── README.md                   # Bu dosya
```

## 📊 Kullanılan Teknolojiler

### Backend
- **FastAPI** - Modern, hızlı web framework
- **YOLOv10 (Ultralytics)** - Nesne tespiti
- **PaddleOCR** - Optik karakter tanıma
- **OpenCV** - Görüntü işleme
- **Motor** - Async MongoDB driver
- **WebSockets** - Gerçek zamanlı iletişim

### Frontend
- **React 19** - UI framework
- **Tailwind CSS** - Stil
- **Axios** - HTTP istekleri
- **WebSocket API** - Canlı stream

## 🐛 Sorun Giderme

Detaylı kurulum ve sorun giderme için `KURULUM_NOTLARI.txt` dosyasını okuyun.

## 📝 Notlar

- **Python Sürümü:** Python 3.11 önerilir (3.9-3.11 arası desteklenir)
- **Sanal Ortam:** Her zaman sanal ortam içinde çalışın
- **Model Dosyası:** YOLOv10 .pt formatında olmalıdır
- **Türk Plaka Formatı:** XX ABC 1234 formatında okunur
