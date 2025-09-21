import openai
import speech_recognition as sr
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
    # Настройка голоса для русского языка
    voices = tts_engine.getProperty('voices')
    for voice in voices:
        if 'russian' in voice.name.lower() or 'ru' in voice.id.lower():
            tts_engine.setProperty('voice', voice.id)
            break
    # Настройка скорости речи
    tts_engine.setProperty('rate', 150)
except Exception as e:
    print(f"Ошибка инициализации TTS: {e}")
    tts_engine = None

# Загрузка настроек или предпочтений пользователя
try:
    with open('preferences.json', 'r', encoding='utf-8') as f:
        preferences = json.load(f)
except FileNotFoundError:
    preferences = {}

def говорить(текст):
    print("Джарвис:", текст)
    if tts_engine:
        try:
            tts_engine.say(текст)
            tts_engine.runAndWait()
        except Exception as e:
            print(f"Ошибка TTS: {e}")
    else:
        print("TTS недоступен")

def слушать():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Говорите...")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        try:
            запрос = recognizer.recognize_google(audio, language='ru-RU')
            print("Вы сказали:", запрос)
            return запрос.lower()
        except sr.UnknownValueError:
            говорить("Извините, я не расслышал. Повторите пожалуйста.")
            return ""
        except sr.RequestError:
            говорить("Ошибка сервиса распознавания речи.")
            return ""
    except Exception as e:
        print(f"Ошибка микрофона: {e}")
        return ""

def получить_ответ_от_ИИ(prompt):
    if client.api_key == 'YOUR_OPENAI_API_KEY':
        return "Пожалуйста, настройте ваш API ключ OpenAI в начале файла"
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Используем более доступную модель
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
    
    # Простая команда для выхода
    if "выход" in команда or "пока" in команда or "до свидания" in команда:
        говорить("До свидания!")
        exit()

    # Открытие сайта или URL
    elif "открой сайт" in команда:
        url = команда.split("открой сайт")[-1].strip()
        if not url.startswith("http"):
            url = "http://" + url
        try:
            webbrowser.open(url)
            говорить(f"Открываю сайт {url}")
        except Exception as e:
            говорить(f"Ошибка при открытии сайта: {e}")
    
    # Запуск приложений или файлов
    elif "запусти" in команда:
        app_name = команда.split("запусти")[-1].strip()
        try:
            os.startfile(app_name)
            говорить(f"Запускаю {app_name}")
        except Exception:
            try:
                subprocess.Popen(app_name)
                говорить(f"Запускаю {app_name}")
            except Exception as e:
                говорить(f"Не удалось запустить {app_name}: {e}")

    # Управление мышью/клавиатурой через pyautogui
    elif "нажми" in команда:
        действие = команда.split("нажми")[-1].strip()
        if действие.lower() == "enter":
            pyautogui.press('enter')
            говорить("Нажимаю Enter")
        elif действие.lower() == "пробел":
            pyautogui.press('space')
            говорить("Нажимаю пробел")
        elif действие.lower() == "tab":
            pyautogui.press('tab')
            говорить("Нажимаю Tab")
    
    # Время сейчас
    elif "сколько сейчас времени" in команда or "сколько время" in команда or "время" in команда:
        now = datetime.now().strftime("%H:%M")
        говорить(f"Сейчас {now}")

    # Дата
    elif "какая сегодня дата" in команда or "дата" in команда:
        today = datetime.now().strftime("%d.%m.%Y")
        говорить(f"Сегодня {today}")

    # Вызов ИИ для сложных задач или диалога
    else:
        ответ = получить_ответ_от_ИИ(команда)
        говорить(ответ)

def главный():
    говорить("Здравствуйте! Я ваш Джарвис. Чем могу помочь?")
    print("\nДоступные команды:")
    print("- 'открой сайт [название]' - открыть веб-сайт")
    print("- 'запусти [приложение]' - запустить приложение")
    print("- 'нажми [клавиша]' - нажать клавишу")
    print("- 'время' - показать текущее время")
    print("- 'дата' - показать текущую дату")
    print("- 'выход' - завершить работу")
    print()
    
    while True:
        try:
            запрос = слушать()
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