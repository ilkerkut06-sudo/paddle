@echo off
echo ============================================
echo   PLAKA TANIMA SISTEMI - KURULUM
echo ============================================
echo.

REM Python kontrolu
python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python 3.11 kurulu degil!
    echo Lutfen Python 3.11'i https://www.python.org/downloads/ adresinden indirin.
    pause
    exit /b 1
)

echo [1/5] Python surumu kontrol ediliyor...
python --version

REM Sanal ortam olustur
echo.
echo [2/5] Sanal ortam olusturuluyor...
if not exist "venv" (
    python -m venv venv
    echo Sanal ortam olusturuldu.
) else (
    echo Sanal ortam zaten mevcut.
)

REM Sanal ortami etkinlestir
echo.
echo [3/5] Sanal ortam etkinlestiriliyor...
call venv\Scripts\activate.bat

REM Gerekli paketleri kur
echo.
echo [4/5] Backend bagimliliklar kuruluyor...
echo Bu islem birkac dakika surebilir...
cd backend
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo [HATA] Backend bagimliliklar kurulamadi!
    pause
    exit /b 1
)

echo.
echo [5/5] Frontend bagimliliklar kontrol ediliyor...
cd ..\frontend
if not exist "node_modules" (
    echo Node modulleri kuruluyor... (Bu ilk seferde uzun surebilir)
    call yarn install
    if errorlevel 1 (
        echo [HATA] Frontend bagimliliklar kurulamadi!
        echo Lutfen Node.js ve Yarn'in kurulu oldugundan emin olun.
        pause
        exit /b 1
    )
) else (
    echo Frontend bagimliliklar zaten mevcut.
)

cd ..

echo.
echo ============================================
echo   KURULUM TAMAMLANDI!
echo ============================================
echo.
echo ONEMLI NOTLAR:
echo 1. YOLOv10 model dosyanizi 'backend\modeller\best.pt' klasorune kopyalayin
echo 2. MongoDB'nin calistigindan emin olun (varsayilan: localhost:27017)
echo 3. Sistemi baslatmak icin 'baslat.bat' dosyasini calistirin
echo.
echo Model dosyasi yolu: %CD%\backend\modeller\best.pt
echo.
pause
