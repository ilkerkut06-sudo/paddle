@echo off
REM ==============================================
REM   PLAKA TANIMA SISTEMI - DURDURMA
REM   UTF-8 Encoding Version
REM ==============================================

echo.
echo ============================================
echo   PLAKA TANIMA SISTEMI - DURDURULUYOR
echo ============================================
echo.

echo Backend servisleri durduruluyor...
taskkill /FI "WINDOWTITLE eq *Backend*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq *Plaka Tanima*" /F >nul 2>&1

echo Frontend servisleri durduruluyor...
taskkill /FI "WINDOWTITLE eq *Frontend*" /F >nul 2>&1

REM Port bazli durdurma (alternatif)
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8001" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -aon ^| find ":3000" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo ============================================
echo   SISTEM DURDURULDU
echo ============================================
echo.
timeout /t 2 >nul
