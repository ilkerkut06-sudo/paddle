@echo off
echo ============================================
echo   PLAKA TANIMA SISTEMI - BASLATILIYOR
echo ============================================
echo.

REM Sanal ortam kontrolu
if not exist "venv" (
    echo [HATA] Sanal ortam bulunamadi!
    echo Lutfen once 'kurulum.bat' veya 'setup.bat' dosyasini calistirin.
    pause
    exit /b 1
)

REM .env dosyasi kontrolu
if not exist "backend\.env" (
    echo [HATA] .env dosyasi bulunamadi!
    echo .env dosyasi olusturuluyor...
    (
        echo MONGO_URL=mongodb://localhost:27017
        echo DB_NAME=plaka_db
        echo CORS_ORIGINS=*
    ) > backend\.env
    echo .env dosyasi olusturuldu.
    echo.
)

REM Model kontrolu
if not exist "backend\modeller\best.pt" (
    echo [UYARI] Model dosyasi bulunamadi!
    echo YOLOv10 modelinizi 'backend\modeller\best.pt' olarak kaydedin.
    echo.
    echo Devam etmek istiyor musunuz? (Kamera baslatilamayabilir)
    pause
)

REM MongoDB kontrolu
echo [1/4] MongoDB baglantisi kontrol ediliyor...
tasklist /FI "IMAGENAME eq mongod.exe" 2>NUL | find /I /N "mongod.exe">NUL
if errorlevel 1 (
    echo [UYARI] MongoDB calisiyor olmayabilir!
    echo MongoDB'yi baslatin veya docker ile calistirin.
    echo.
)

REM Sanal ortami etkinlestir
echo [2/4] Sanal ortam etkinlestiriliyor...
call venv\Scripts\activate.bat

REM Backend'i baslat (arka planda)
echo [3/4] Backend baslatiliyor (Port: 8001)...
cd backend
start "Backend - Plaka Tanima" cmd /k "uvicorn server:app --host 0.0.0.0 --port 8001 --reload"
cd ..

REM Biraz bekle
timeout /t 3 /nobreak >nul

REM Frontend'i baslat (arka planda)
echo [4/4] Frontend baslatiliyor (Port: 3000)...
cd frontend
start "Frontend - Plaka Tanima" cmd /k "yarn start"
cd ..

echo.
echo ============================================
echo   SISTEM BASLATILDI!
echo ============================================
echo.
echo Backend:  http://localhost:8001
echo Frontend: http://localhost:3000
echo.
echo Tarayicinizda http://localhost:3000 adresini acin.
echo.
echo Sistemi durdurmak icin acilan pencereleri kapatin veya 'durdur.bat' dosyasini calistirin.
echo.
pause
