@echo off
echo Запуск Джарвиса...
echo.
echo Выберите режим:
echo 1. Голосовой режим (jarvis.py)
echo 2. Текстовый режим (jarvis_test.py)
echo.
set /p choice="Введите номер (1 или 2): "

if "%choice%"=="1" (
    echo Запуск голосового режима...
    python jarvis.py
) else if "%choice%"=="2" (
    echo Запуск текстового режима...
    python jarvis_test.py
) else (
    echo Неверный выбор. Запуск голосового режима по умолчанию...
    python jarvis.py
)

pause
