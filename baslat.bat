@echo off
chcp 65001 >nul
echo ============================================
echo   PLAKA TANIMA SİSTEMİ - BAŞLATILIYOR
echo ============================================
echo.

REM Sanal ortam kontrolü
if not exist "venv" (
    echo [HATA] Sanal ortam bulunamadı!
    echo Lütfen önce 'kurulum.bat' dosyasını çalıştırın.
    pause
    exit /b 1
)

REM Model kontrolü
if not exist "backend\modeller\best.pt" (
    echo [UYARI] Model dosyası bulunamadı!
    echo YOLOv10 modelinizi 'backend\modeller\best.pt' olarak kaydedin.
    echo.
    echo Devam etmek istiyor musunuz? (Kamera başlatılamayabilir)
    pause
)

REM MongoDB kontrolü
echo [1/4] MongoDB bağlantısı kontrol ediliyor...
tasklist /FI "IMAGENAME eq mongod.exe" 2>NUL | find /I /N "mongod.exe">NUL
if errorlevel 1 (
    echo [UYARI] MongoDB çalışmıyor olabilir!
    echo MongoDB'yi başlatın veya docker ile çalıştırın.
    echo.
)

REM Sanal ortamı etkinleştir
echo [2/4] Sanal ortam etkinleştiriliyor...
call venv\Scripts\activate.bat

REM Backend'i başlat (arka planda)
echo [3/4] Backend başlatılıyor (Port: 8001)...
cd backend
start "Backend - Plaka Tanıma" cmd /k "uvicorn server:app --host 0.0.0.0 --port 8001 --reload"
cd ..

REM Biraz bekle
timeout /t 3 /nobreak >nul

REM Frontend'i başlat (arka planda)
echo [4/4] Frontend başlatılıyor (Port: 3000)...
cd frontend
start "Frontend - Plaka Tanıma" cmd /k "yarn start"
cd ..

echo.
echo ============================================
echo   SİSTEM BAŞLATILDI!
echo ============================================
echo.
echo Backend:  http://localhost:8001
echo Frontend: http://localhost:3000
echo.
echo Tarayıcınızda http://localhost:3000 adresini açın.
echo.
echo Sistemi durdurmak için açılan pencerelerı kapatın veya 'durdur.bat' dosyasını çalıştırın.
echo.
pause
