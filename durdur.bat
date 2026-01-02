@echo off
chcp 65001 >nul
echo ============================================
echo   PLAKA TANIMA SİSTEMİ - DURDURULUYOR
echo ============================================
echo.

echo Backend servisleri durduruluyor...
taskkill /FI "WINDOWTITLE eq Backend*" /F >nul 2>&1

echo Frontend servisleri durduruluyor...
taskkill /FI "WINDOWTITLE eq Frontend*" /F >nul 2>&1

REM Node ve Python işlemlerini durdur
taskkill /IM node.exe /F >nul 2>&1
taskkill /IM python.exe /F >nul 2>&1

echo.
echo Sistem durduruldu.
timeout /t 2 >nul
