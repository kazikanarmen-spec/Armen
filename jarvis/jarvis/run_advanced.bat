@echo off
chcp 65001 >nul
title Джарвис - Умный голосовой помощник

echo.
echo ========================================
echo    🤖 ДЖАРВИС - УМНЫЙ ПОМОЩНИК
echo ========================================
echo.

:: Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Ошибка: Python не найден!
    echo Установите Python 3.7+ с сайта python.org
    pause
    exit /b 1
)

:: Проверка и установка зависимостей
echo 📦 Проверка зависимостей...
pip show openai >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Устанавливаю зависимости...
    pip install -r requirements_advanced.txt
    if errorlevel 1 (
        echo ❌ Ошибка установки зависимостей!
        pause
        exit /b 1
    )
)

:: Проверка API ключа
if not exist "openai_api_key.txt" (
    echo ⚠️  ВНИМАНИЕ: Файл openai_api_key.txt не найден!
    echo.
    echo Для полной функциональности:
    echo 1. Получите API ключ на https://platform.openai.com/
    echo 2. Создайте файл openai_api_key.txt
    echo 3. Вставьте ваш API ключ в файл
    echo.
    echo Продолжить без API ключа? (y/n)
    set /p choice=
    if /i "%choice%" neq "y" exit /b 1
)

:: Проверка микрофона
echo 🎤 Проверка микрофона...
python -c "import speech_recognition as sr; print('✅ Микрофон готов')" 2>nul
if errorlevel 1 (
    echo ⚠️  Предупреждение: Проблемы с микрофоном
    echo Убедитесь, что микрофон подключен и работает
)

echo.
echo 🚀 Запуск Джарвиса...
echo.
echo 💡 Подсказки:
echo    - Скажите "помощь" для списка команд
echo    - Скажите "выход" для завершения
echo    - Используйте "джарвис" как ключевое слово
echo.

:: Запуск программы
python jarvis_advanced.py

echo.
echo 👋 Джарвис завершил работу
pause
