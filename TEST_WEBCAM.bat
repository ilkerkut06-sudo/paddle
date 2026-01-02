@echo off
echo ============================================
echo   WEBCAM TEST
echo ============================================
echo.

echo Webcam test ediliyor...
echo.

cd backend
call ..\venv\Scripts\activate.bat

python -c "import cv2; cap = cv2.VideoCapture(0); ret = cap.read()[0]; cap.release(); print('WEBCAM OK!' if ret else 'WEBCAM BULUNAMADI!'); exit(0 if ret else 1)"

if errorlevel 1 (
    echo.
    echo [HATA] Webcam acilamadi!
    echo.
    echo Cozumler:
    echo 1. Baska program kamerayi kullaniyor olabilir (Skype, Teams, Zoom)
    echo 2. Windows Gizlilik ayarlarindan kamera izni verin
    echo 3. Kamera fiziksel olarak baglanmis mi kontrol edin
    echo 4. Harici kamera kullaniyorsaniz USB baglantisini kontrol edin
    echo.
) else (
    echo.
    echo [OK] Webcam calisir durumda!
    echo.
)

cd ..
pause
