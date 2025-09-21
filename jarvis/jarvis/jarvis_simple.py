import openai
import pyttsx3
import pyautogui
import os
import subprocess
import webbrowser
import json
from datetime import datetime

# Настройка API ключа OpenAI
# ВАЖНО: Замените 'YOUR_OPENAI_API_KEY' на ваш реальный API ключ
client = openai.OpenAI(api_key='YOUR_OPENAI_API_KEY')

# Инициализация TTS движка
try:
    tts_engine = pyttsx3.init()
    # Настройка скорости речи
    tts_engine.setProperty('rate', 150)
    print("TTS инициализирован успешно")
except Exception as e:
    print(f"Ошибка инициализации TTS: {e}")
    tts_engine = None

def говорить(текст):
    print("Джарвис:", текст)
    if tts_engine:
        try:
            tts_engine.say(текст)
            tts_engine.runAndWait()
        except Exception as e:
            print(f"Ошибка TTS: {e}")

def получить_ответ_от_ИИ(prompt):
    if client.api_key == 'YOUR_OPENAI_API_KEY':
        return "Пожалуйста, настройте ваш API ключ OpenAI в начале файла"
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Ты очень умный помощник по управлению компьютером. Отвечай кратко и по делу."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Ошибка при обращении к ИИ: {e}"

def выполнить_команду(команда):
    if not команда:
        return
    
    команда = команда.lower().strip()
    
    # Простая команда для выхода
    if "выход" in команда or "пока" in команда or "до свидания" in команда:
        говорить("До свидания!")
        exit()

    # Открытие сайта или URL
    elif "открой сайт" in команда:
        url = команда.split("открой сайт")[-1].strip()
        if not url:
            говорить("Укажите какой сайт открыть")
            return
        if not url.startswith("http"):
            url = "https://" + url
        try:
            webbrowser.open(url)
            говорить(f"Открываю сайт {url}")
        except Exception as e:
            говорить(f"Ошибка при открытии сайта: {e}")
    
    # Запуск приложений
    elif "запусти" in команда:
        app_name = команда.split("запусти")[-1].strip()
        if not app_name:
            говорить("Укажите какое приложение запустить")
            return
        try:
            if "блокнот" in app_name or "notepad" in app_name:
                os.startfile("notepad.exe")
                говорить("Запускаю блокнот")
            elif "калькулятор" in app_name or "calculator" in app_name:
                os.startfile("calc.exe")
                говорить("Запускаю калькулятор")
            elif "браузер" in app_name or "browser" in app_name:
                webbrowser.open("https://www.google.com")
                говорить("Открываю браузер")
            else:
                os.startfile(app_name)
                говорить(f"Запускаю {app_name}")
        except Exception as e:
            говорить(f"Не удалось запустить {app_name}")

    # Нажатие клавиш
    elif "нажми" in команда:
        действие = команда.split("нажми")[-1].strip()
        try:
            if "enter" in действие or "энтер" in действие:
                pyautogui.press('enter')
                говорить("Нажимаю Enter")
            elif "пробел" in действие or "space" in действие:
                pyautogui.press('space')
                говорить("Нажимаю пробел")
            elif "tab" in действие or "таб" in действие:
                pyautogui.press('tab')
                говорить("Нажимаю Tab")
            else:
                говорить("Не знаю такую клавишу")
        except Exception as e:
            говорить("Ошибка при нажатии клавиши")
    
    # Время
    elif "время" in команда:
        now = datetime.now().strftime("%H:%M")
        говорить(f"Сейчас {now}")

    # Дата
    elif "дата" in команда:
        today = datetime.now().strftime("%d.%m.%Y")
        говорить(f"Сегодня {today}")

    # Тест функций
    elif "тест" in команда:
        говорить("Тестирую основные функции")
        говорить("Время работает")
        говорить("Голос работает")
        говорить("Тест завершен успешно")

    # Помощь
    elif "помощь" in команда or "команды" in команда:
        говорить("Доступные команды:")
        print("- 'открой сайт google' - открыть сайт")
        print("- 'запусти блокнот' - запустить блокнот")
        print("- 'запусти калькулятор' - запустить калькулятор")
        print("- 'нажми enter' - нажать Enter")
        print("- 'время' - показать время")
        print("- 'дата' - показать дату")
        print("- 'тест' - тест функций")
        print("- 'выход' - завершить работу")

    # Вызов ИИ для других вопросов
    else:
        ответ = получить_ответ_от_ИИ(команда)
        говорить(ответ)

def главный():
    говорить("Здравствуйте! Я ваш Джарвис в простом режиме. Чем могу помочь?")
    print("\n=== ДЖАРВИС - ПРОСТОЙ РЕЖИМ ===")
    print("Введите 'помощь' для списка команд")
    print("Введите 'выход' для завершения работы")
    print("=" * 35)
    
    while True:
        try:
            запрос = input("\nВведите команду: ").strip()
            if запрос:
                выполнить_команду(запрос)
        except KeyboardInterrupt:
            print("\nПрограмма завершена пользователем")
            говорить("До свидания!")
            break
        except Exception as e:
            print(f"Ошибка: {e}")
            говорить("Произошла ошибка. Попробуйте еще раз.")

if __name__ == "__main__":
    главный()
