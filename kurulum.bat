@echo off
chcp 65001 >nul
echo ============================================
echo   PLAKA TANIMA SİSTEMİ - KURULUM
echo ============================================
echo.

REM Python kontrolü
python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python 3.11 kurulu değil!
    echo Lütfen Python 3.11'i https://www.python.org/downloads/ adresinden indirin.
    pause
    exit /b 1
)

echo [1/5] Python sürümü kontrol ediliyor...
python --version

REM Sanal ortam oluştur
echo.
echo [2/5] Sanal ortam oluşturuluyor...
if not exist "venv" (
    python -m venv venv
    echo Sanal ortam oluşturuldu.
) else (
    echo Sanal ortam zaten mevcut.
)

REM Sanal ortamı etkinleştir
echo.
echo [3/5] Sanal ortam etkinleştiriliyor...
call venv\Scripts\activate.bat

REM Gerekli paketleri kur
echo.
echo [4/5] Backend bağımlılıkları kuruluyor...
echo Bu işlem birkaç dakika sürebilir...
cd backend
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo [HATA] Backend bağımlılıkları kurulamadı!
    pause
    exit /b 1
)

echo.
echo [5/5] Frontend bağımlılıkları kontrol ediliyor...
cd ..\frontend
if not exist "node_modules" (
    echo Node modülleri kuruluyor... (Bu ilk seferde uzun sürebilir)
    call yarn install
    if errorlevel 1 (
        echo [HATA] Frontend bağımlılıkları kurulamadı!
        echo Lütfen Node.js ve Yarn'ın kurulu olduğundan emin olun.
        pause
        exit /b 1
    )
) else (
    echo Frontend bağımlılıkları zaten mevcut.
)

cd ..

echo.
echo ============================================
echo   KURULUM TAMAMLANDI!
echo ============================================
echo.
echo ÖNEMLİ NOTLAR:
echo 1. YOLOv10 model dosyanızı 'backend\modeller\best.pt' klasörüne kopyalayın
echo 2. MongoDB'nin çalıştığından emin olun (varsayılan: localhost:27017)
echo 3. Sistemi başlatmak için 'baslat.bat' dosyasını çalıştırın
echo.
echo Model dosyası yolu: %CD%\backend\modeller\best.pt
echo.
pause
