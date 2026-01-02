# YOLOv10 Model Dosyası

Bu klasöre YOLOv10 model dosyanızı koyun.

## Model Adı
`best.pt`

## Gereksinimler
- YOLOv10 formatında eğitilmiş model (.pt uzantılı)
- Plaka tespiti için eğitilmiş olmalı
- Ultralytics YOLO ile uyumlu

## Model Nereden Edinilir?

### 1. Kendi Modelinizi Eğitin
```bash
# Ultralytics ile YOLOv10 eğitimi
yolo task=detect mode=train model=yolov10n.pt data=plate_dataset.yaml epochs=100
```

### 2. Hazır Model Kullanın
- Roboflow'dan plaka veri seti indirebilirsiniz
- Kaggle'dan hazır eğitilmiş modeller bulabilirsiniz
- GitHub'da açık kaynak plaka tespit modelleri mevcuttur

## Model Yolu
Model dosyanızı bu dizine şu isimle kaydedin:
```
/app/backend/modeller/best.pt
```

## Test Etmek İçin
1. Model dosyasını buraya kopyalayın
2. `baslat.bat` dosyasını çalıştırın
3. Web arayüzünde "Kamerayı Başlat" butonuna tıklayın
4. Kameraya plaka gösterin

## Not
Model dosyası sisteme dahil değildir. Kendi modelinizi eklemeniz gerekmektedir.

Örnek model boyutu: 6-50 MB (model tipine göre değişir)
- YOLOv10n: ~6 MB (hızlı, düşük doğruluk)
- YOLOv10s: ~10 MB (dengeli)
- YOLOv10m: ~20 MB (yüksek doğruluk)
- YOLOv10l: ~30 MB (çok yüksek doğruluk)
- YOLOv10x: ~50 MB (en yüksek doğruluk, yavaş)
