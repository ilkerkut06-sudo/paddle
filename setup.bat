@echo off
REM ==============================================
REM   PLAKA TANIMA SISTEMI - KURULUM
REM   UTF-8 Encoding Version
REM ==============================================

echo.
echo ============================================
echo   PLAKA TANIMA SISTEMI - KURULUM
echo ============================================
echo.

REM Python kontrolu
python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python 3.11 bulunamadi!
    echo.
    echo Python 3.11 yukleyin:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/5] Python surumu kontrol ediliyor...
python --version
echo.

REM Sanal ortam olustur
echo [2/5] Sanal ortam olusturuluyor...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        echo HATA: Sanal ortam olusturulamadi!
        pause
        exit /b 1
    )
    echo OK: Sanal ortam olusturuldu.
) else (
    echo OK: Sanal ortam zaten mevcut.
)
echo.

REM Sanal ortami etkinlestir
echo [3/5] Sanal ortam etkinlestiriliyor...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo HATA: Sanal ortam etkinlestirilemedi!
    pause
    exit /b 1
)
echo OK: Sanal ortam etkinlestirildi.
echo.

REM Backend paketleri
echo [4/5] Backend bagimliliklar kuruluyor...
echo Bu islem 2-3 dakika surebilir, lutfen bekleyin...
cd backend
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo HATA: Backend paketleri kurulamadi!
    echo.
    echo Cozum:
    echo 1. Internet baglantinizi kontrol edin
    echo 2. Visual C++ Redistributable yukleyin (PaddleOCR icin)
    echo 3. Python 3.11 oldugunu dogrulayin
    echo.
    pause
    exit /b 1
)
echo OK: Backend paketleri kuruldu.
cd ..
echo.

REM Frontend paketleri
echo [5/5] Frontend bagimliliklar kontrol ediliyor...
cd frontend
if not exist "node_modules" (
    echo Node modulleri kuruluyor... (Ilk seferde 2-3 dakika surebilir)
    call yarn install
    if errorlevel 1 (
        echo.
        echo HATA: Frontend paketleri kurulamadi!
        echo.
        echo Cozum:
        echo 1. Node.js 18+ yuklu oldugunu dogrulayin
        echo 2. Yarn yuklu oldugunu dogrulayin (npm install -g yarn)
        echo.
        pause
        exit /b 1
    )
    echo OK: Frontend paketleri kuruldu.
) else (
    echo OK: Frontend paketleri zaten mevcut.
)
cd ..
echo.

echo ============================================
echo   KURULUM BASARIYLA TAMAMLANDI!
echo ============================================
echo.
echo SONRAKI ADIMLAR:
echo.
echo 1. MODEL DOSYASI:
echo    YOLOv10 model dosyanizi asagidaki konuma kopyalayin:
echo    %CD%\backend\modeller\best.pt
echo.
echo 2. MONGODB:
echo    MongoDB'nin calistigini dogrulayin:
echo    - Docker: docker run -d -p 27017:27017 mongo
echo    - Windows Service: net start MongoDB
echo.
echo 3. SISTEMI BASLAT:
echo    'baslat.bat' dosyasini calistirin
echo.
echo ============================================
pause
