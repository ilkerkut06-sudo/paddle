@echo off
REM ==============================================
REM   PLAKA TANIMA SISTEMI - BASLATMA
REM   UTF-8 Encoding Version
REM ==============================================

echo.
echo ============================================
echo   PLAKA TANIMA SISTEMI - BASLATILIYOR
echo ============================================
echo.

REM Sanal ortam kontrolu
if not exist "venv" (
    echo [HATA] Sanal ortam bulunamadi!
    echo.
    echo Lutfen once 'kurulum.bat' veya 'setup.bat' dosyasini calistirin.
    echo.
    pause
    exit /b 1
)

REM .env dosyasi kontrolu ve olusturma
if not exist "backend\.env" (
    echo [UYARI] .env dosyasi bulunamadi!
    echo .env dosyasi olusturuluyor...
    (
        echo MONGO_URL=mongodb://localhost:27017
        echo DB_NAME=plaka_db
        echo CORS_ORIGINS=*
    ) > backend\.env
    echo OK: .env dosyasi olusturuldu.
    echo.
)

REM Model kontrolu
if not exist "backend\modeller\best.pt" (
    echo [UYARI] Model dosyasi bulunamadi!
    echo.
    echo YOLOv10 model dosyanizi asagidaki konuma kopyalayin:
    echo %CD%\backend\modeller\best.pt
    echo.
    echo NOT: Model olmadan sistem baslatilabilir ama kamera calismaz.
    echo.
    echo Devam etmek istiyor musunuz?
    pause
)

REM MongoDB kontrolu
echo [1/4] MongoDB baglantisi kontrol ediliyor...
tasklist /FI "IMAGENAME eq mongod.exe" 2>NUL | find /I /N "mongod.exe">NUL
if errorlevel 1 (
    echo [UYARI] MongoDB calisiyor gibi gorunmuyor!
    echo.
    echo MongoDB'yi baslatin:
    echo - Docker: docker run -d -p 27017:27017 mongo
    echo - Windows: net start MongoDB
    echo.
)

REM Sanal ortami etkinlestir
echo [2/4] Sanal ortam etkinlestiriliyor...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo HATA: Sanal ortam etkinlestirilemedi!
    pause
    exit /b 1
)

REM Backend baslat
echo [3/4] Backend baslatiliyor (Port: 8001)...
cd backend
start "Plaka Tanima - Backend" cmd /k "uvicorn server:app --host 0.0.0.0 --port 8001 --reload"
cd ..

REM Bekle
timeout /t 4 /nobreak >nul

REM Frontend baslat
echo [4/4] Frontend baslatiliyor (Port: 3000)...
cd frontend
start "Plaka Tanima - Frontend" cmd /k "yarn start"
cd ..

echo.
echo ============================================
echo   SISTEM BASLATILDI!
echo ============================================
echo.
echo Backend API:   http://localhost:8001
echo API Docs:      http://localhost:8001/docs
echo Frontend UI:   http://localhost:3000
echo.
echo KULLANIM:
echo 1. Tarayicinizda http://localhost:3000 adresini acin
echo 2. "Kamerayi Baslat" butonuna tiklayin
echo 3. Kameraya plaka gosterin
echo 4. Plaka otomatik okunacak ve ekranda gorunecek
echo.
echo DURDURMA:
echo - Acilan pencereleri kapatin
echo - veya 'durdur.bat' / 'stop.bat' dosyasini calistirin
echo.
pause
