import openai
import speech_recognition as sr
import pyttsx3
import pyautogui
import os
import subprocess
import webbrowser
import json
import requests
import psutil
import platform
import time
import threading
import queue
import cv2
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import hashlib
import pickle
import logging
from typing import Dict, List, Optional, Tuple
import urllib.parse
import re

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jarvis.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class JarvisAssistant:
    def __init__(self):
        self.setup_openai()
        self.setup_tts()
        self.setup_database()
        self.load_preferences()
        self.command_history = []
        self.conversation_context = []
        self.system_info = self.get_system_info()
        self.voice_queue = queue.Queue()
        self.is_listening = False
        self.wake_word = "джарвис"
        self.setup_voice_thread()
        
    def setup_openai(self):
        """Настройка OpenAI API"""
        try:
            # Попытка загрузить API ключ из файла
            api_key_file = Path("openai_api_key.txt")
            if api_key_file.exists():
                with open(api_key_file, 'r') as f:
                    api_key = f.read().strip()
            else:
                api_key = 'YOUR_OPENAI_API_KEY'
            
            self.client = openai.OpenAI(api_key=api_key)
            if api_key == 'YOUR_OPENAI_API_KEY':
                logging.warning("Используется тестовый API ключ. Установите реальный ключ в файле openai_api_key.txt")
        except Exception as e:
            logging.error(f"Ошибка настройки OpenAI: {e}")
            self.client = None

    def setup_tts(self):
        """Настройка синтезатора речи"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            
            # Поиск русского голоса
            russian_voice = None
            for voice in voices:
                if 'russian' in voice.name.lower() or 'ru' in voice.id.lower():
                    russian_voice = voice.id
                    break
            
            if russian_voice:
                self.tts_engine.setProperty('voice', russian_voice)
            
            # Настройка параметров голоса
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 0.9)
            
            logging.info("TTS движок успешно инициализирован")
        except Exception as e:
            logging.error(f"Ошибка инициализации TTS: {e}")
            self.tts_engine = None

    def setup_database(self):
        """Настройка базы данных для хранения истории и настроек"""
        try:
            self.db_path = "jarvis_data.db"
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            
            # Создание таблиц
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS command_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    response TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS learned_commands (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern TEXT NOT NULL,
                    action TEXT NOT NULL,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.conn.commit()
            logging.info("База данных инициализирована")
        except Exception as e:
            logging.error(f"Ошибка настройки базы данных: {e}")

    def load_preferences(self):
        """Загрузка пользовательских настроек"""
        try:
            self.cursor.execute("SELECT key, value FROM user_preferences")
            preferences = dict(self.cursor.fetchall())
            
            self.preferences = {
                'wake_word': preferences.get('wake_word', 'джарвис'),
                'voice_speed': int(preferences.get('voice_speed', 150)),
                'voice_volume': float(preferences.get('voice_volume', 0.9)),
                'ai_model': preferences.get('ai_model', 'gpt-3.5-turbo'),
                'auto_save_history': preferences.get('auto_save_history', 'true') == 'true',
                'weather_city': preferences.get('weather_city', 'Москва'),
                'language': preferences.get('language', 'ru-RU')
            }
            
            # Применение настроек к TTS
            if self.tts_engine:
                self.tts_engine.setProperty('rate', self.preferences['voice_speed'])
                self.tts_engine.setProperty('volume', self.preferences['voice_volume'])
                
        except Exception as e:
            logging.error(f"Ошибка загрузки настроек: {e}")
            self.preferences = {}

    def get_system_info(self):
        """Получение информации о системе"""
        try:
            return {
                'platform': platform.system(),
                'platform_version': platform.version(),
                'processor': platform.processor(),
                'memory': psutil.virtual_memory().total // (1024**3),  # GB
                'cpu_count': psutil.cpu_count(),
                'disk_usage': psutil.disk_usage('/').percent,
                'username': os.getenv('USERNAME', 'Unknown')
            }
        except Exception as e:
            logging.error(f"Ошибка получения информации о системе: {e}")
            return {}

    def setup_voice_thread(self):
        """Настройка потока для озвучивания"""
        def voice_worker():
            while True:
                try:
                    text = self.voice_queue.get()
                    if text == "STOP":
                        break
                    self.speak_text(text)
                    self.voice_queue.task_done()
                except Exception as e:
                    logging.error(f"Ошибка в потоке озвучивания: {e}")
        
        self.voice_thread = threading.Thread(target=voice_worker, daemon=True)
        self.voice_thread.start()

    def speak_text(self, text: str):
        """Озвучивание текста"""
        print(f"🤖 Джарвис: {text}")
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                logging.error(f"Ошибка TTS: {e}")
        else:
            print("TTS недоступен")

    def speak(self, text: str):
        """Добавление текста в очередь для озвучивания"""
        self.voice_queue.put(text)

    def listen(self) -> str:
        """Прослушивание микрофона с улучшенным распознаванием"""
        recognizer = sr.Recognizer()
        
        try:
            with sr.Microphone() as source:
                # Настройка для лучшего распознавания
                recognizer.adjust_for_ambient_noise(source, duration=1)
                recognizer.energy_threshold = 4000
                recognizer.dynamic_energy_threshold = True
                
                print("🎤 Говорите...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
                
            try:
                # Попытка распознавания через Google
                text = recognizer.recognize_google(audio, language=self.preferences.get('language', 'ru-RU'))
                print(f"👤 Вы сказали: {text}")
                return text.lower()
                
            except sr.UnknownValueError:
                self.speak("Извините, я не расслышал. Повторите пожалуйста.")
                return ""
                
            except sr.RequestError as e:
                logging.error(f"Ошибка сервиса распознавания: {e}")
                self.speak("Ошибка сервиса распознавания речи.")
                return ""
                
        except Exception as e:
            logging.error(f"Ошибка микрофона: {e}")
            return ""

    def get_ai_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Получение ответа от ИИ с контекстом"""
        if not self.client or self.client.api_key == 'YOUR_OPENAI_API_KEY':
            return "Пожалуйста, настройте ваш API ключ OpenAI в файле openai_api_key.txt"
        
        try:
            messages = [
                {
                    "role": "system", 
                    "content": f"""Ты Джарвис - умный голосовой помощник. Твои возможности:
                    - Управление компьютером (запуск программ, открытие сайтов)
                    - Поиск информации в интернете
                    - Анализ системы (CPU, память, диск)
                    - Создание заметок и напоминаний
                    - Управление файлами
                    - Погода и новости
                    - Математические вычисления
                    - Конвертация валют
                    
                    Системная информация: {self.system_info}
                    
                    Отвечай кратко, дружелюбно и по делу. Если нужно выполнить действие, скажи об этом."""
                }
            ]
            
            # Добавление контекста разговора
            if context:
                messages.extend(context[-5:])  # Последние 5 сообщений
            
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.preferences.get('ai_model', 'gpt-3.5-turbo'),
                messages=messages,
                max_tokens=500,
                temperature=0.7,
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logging.error(f"Ошибка при обращении к ИИ: {e}")
            return f"Ошибка при обращении к ИИ: {e}"

    def save_command_history(self, command: str, response: str, success: bool = True):
        """Сохранение истории команд"""
        try:
            self.cursor.execute(
                "INSERT INTO command_history (command, response, success) VALUES (?, ?, ?)",
                (command, response, success)
            )
            self.conn.commit()
        except Exception as e:
            logging.error(f"Ошибка сохранения истории: {e}")

    def execute_command(self, command: str) -> str:
        """Выполнение команды с расширенными возможностями"""
        if not command:
            return ""
        
        # Сохранение в историю
        self.command_history.append(command)
        
        # Проверка ключевых слов для выхода
        if any(word in command for word in ["выход", "пока", "до свидания", "заверши работу"]):
            self.speak("До свидания! Приятного дня!")
            self.save_command_history(command, "Завершение работы", True)
            exit()
        
        # Системная информация
        elif any(word in command for word in ["система", "компьютер", "процессор", "память"]):
            return self.get_system_status()
        
        # Открытие сайтов
        elif "открой сайт" in command or "открой" in command and ("сайт" in command or "http" in command):
            return self.open_website(command)
        
        # Запуск приложений
        elif "запусти" in command or "открой программу" in command:
            return self.launch_application(command)
        
        # Управление мышью и клавиатурой
        elif any(word in command for word in ["нажми", "кликни", "щелкни"]):
            return self.control_mouse_keyboard(command)
        
        # Время и дата
        elif any(word in command for word in ["время", "дата", "день недели"]):
            return self.get_time_date(command)
        
        # Погода
        elif "погода" in command:
            return self.get_weather(command)
        
        # Поиск в интернете
        elif "найди" in command or "поиск" in command:
            return self.search_web(command)
        
        # Математические вычисления
        elif any(word in command for word in ["посчитай", "вычисли", "сколько будет"]):
            return self.calculate(command)
        
        # Создание заметок
        elif "заметка" in command or "запиши" in command:
            return self.create_note(command)
        
        # Управление файлами
        elif any(word in command for word in ["файл", "папка", "создай", "удали"]):
            return self.file_operations(command)
        
        # Музыка и медиа
        elif any(word in command for word in ["музыка", "песня", "видео", "фильм"]):
            return self.media_control(command)
        
        # Настройки
        elif "настройки" in command or "настрой" in command:
            return self.change_settings(command)
        
        # Помощь
        elif "помощь" in command or "что умеешь" in command:
            return self.show_help()
        
        # Обращение к ИИ для сложных задач
        else:
            response = self.get_ai_response(command, self.conversation_context)
            self.conversation_context.append({"role": "user", "content": command})
            self.conversation_context.append({"role": "assistant", "content": response})
            
            # Ограничение контекста
            if len(self.conversation_context) > 10:
                self.conversation_context = self.conversation_context[-10:]
            
            return response

    def get_system_status(self) -> str:
        """Получение статуса системы"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            status = f"""
            💻 Статус системы:
            • Процессор: {cpu_percent}% загружен
            • Память: {memory.percent}% использовано ({memory.used // (1024**3)}GB из {memory.total // (1024**3)}GB)
            • Диск: {disk.percent}% заполнен
            • Пользователь: {self.system_info.get('username', 'Unknown')}
            • Платформа: {self.system_info.get('platform', 'Unknown')}
            """
            
            return status.strip()
        except Exception as e:
            return f"Ошибка получения статуса системы: {e}"

    def open_website(self, command: str) -> str:
        """Открытие веб-сайтов"""
        try:
            # Извлечение URL из команды
            if "открой сайт" in command:
                url = command.split("открой сайт")[-1].strip()
            else:
                url = command.split("открой")[-1].strip()
            
            # Обработка популярных сайтов
            site_mapping = {
                "вконтакте": "vk.com",
                "вк": "vk.com",
                "ютуб": "youtube.com",
                "youtube": "youtube.com",
                "гугл": "google.com",
                "google": "google.com",
                "яндекс": "yandex.ru",
                "почта": "mail.ru",
                "gmail": "gmail.com",
                "новости": "news.google.com",
                "википедия": "wikipedia.org"
            }
            
            if url in site_mapping:
                url = site_mapping[url]
            
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            webbrowser.open(url)
            return f"Открываю сайт {url}"
            
        except Exception as e:
            return f"Ошибка при открытии сайта: {e}"

    def launch_application(self, command: str) -> str:
        """Запуск приложений"""
        try:
            if "запусти" in command:
                app_name = command.split("запусти")[-1].strip()
            else:
                app_name = command.split("открой программу")[-1].strip()
            
            # Популярные приложения
            app_mapping = {
                "калькулятор": "calc.exe",
                "блокнот": "notepad.exe",
                "проводник": "explorer.exe",
                "пайнт": "mspaint.exe",
                "word": "winword.exe",
                "excel": "excel.exe",
                "браузер": "chrome.exe",
                "chrome": "chrome.exe",
                "firefox": "firefox.exe",
                "edge": "msedge.exe"
            }
            
            if app_name in app_mapping:
                app_name = app_mapping[app_name]
            
            try:
                subprocess.Popen(app_name)
                return f"Запускаю {app_name}"
            except:
                # Попытка найти в PATH
                subprocess.Popen([app_name])
                return f"Запускаю {app_name}"
                
        except Exception as e:
            return f"Не удалось запустить приложение: {e}"

    def control_mouse_keyboard(self, command: str) -> str:
        """Управление мышью и клавиатурой"""
        try:
            if "нажми" in command:
                key = command.split("нажми")[-1].strip()
                key_mapping = {
                    "enter": "enter",
                    "пробел": "space",
                    "tab": "tab",
                    "escape": "escape",
                    "esc": "escape",
                    "backspace": "backspace",
                    "delete": "delete",
                    "home": "home",
                    "end": "end",
                    "page up": "pageup",
                    "page down": "pagedown"
                }
                
                if key in key_mapping:
                    pyautogui.press(key_mapping[key])
                    return f"Нажимаю {key}"
            
            elif "кликни" in command or "щелкни" in command:
                pyautogui.click()
                return "Выполняю клик мышью"
            
            return "Команда управления выполнена"
            
        except Exception as e:
            return f"Ошибка управления: {e}"

    def get_time_date(self, command: str) -> str:
        """Получение времени и даты"""
        now = datetime.now()
        
        if "время" in command:
            time_str = now.strftime("%H:%M")
            return f"Сейчас {time_str}"
        elif "дата" in command:
            date_str = now.strftime("%d.%m.%Y")
            return f"Сегодня {date_str}"
        elif "день недели" in command:
            weekday = now.strftime("%A")
            weekday_ru = {
                "Monday": "понедельник",
                "Tuesday": "вторник", 
                "Wednesday": "среда",
                "Thursday": "четверг",
                "Friday": "пятница",
                "Saturday": "суббота",
                "Sunday": "воскресенье"
            }
            return f"Сегодня {weekday_ru.get(weekday, weekday)}"
        
        return f"Сейчас {now.strftime('%H:%M, %d.%m.%Y')}"

    def get_weather(self, command: str) -> str:
        """Получение погоды (заглушка)"""
        city = self.preferences.get('weather_city', 'Москва')
        return f"К сожалению, функция погоды пока не реализована. Настроен город: {city}"

    def search_web(self, command: str) -> str:
        """Поиск в интернете"""
        try:
            if "найди" in command:
                query = command.split("найди")[-1].strip()
            else:
                query = command.split("поиск")[-1].strip()
            
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            webbrowser.open(search_url)
            return f"Выполняю поиск: {query}"
            
        except Exception as e:
            return f"Ошибка поиска: {e}"

    def calculate(self, command: str) -> str:
        """Математические вычисления"""
        try:
            # Извлечение математического выражения
            if "посчитай" in command:
                expr = command.split("посчитай")[-1].strip()
            elif "вычисли" in command:
                expr = command.split("вычисли")[-1].strip()
            elif "сколько будет" in command:
                expr = command.split("сколько будет")[-1].strip()
            else:
                return "Не удалось понять математическое выражение"
            
            # Безопасное вычисление
            allowed_chars = set('0123456789+-*/(). ')
            if not all(c in allowed_chars for c in expr):
                return "Выражение содержит недопустимые символы"
            
            result = eval(expr)
            return f"Результат: {result}"
            
        except Exception as e:
            return f"Ошибка вычисления: {e}"

    def create_note(self, command: str) -> str:
        """Создание заметок"""
        try:
            if "заметка" in command:
                content = command.split("заметка")[-1].strip()
            elif "запиши" in command:
                content = command.split("запиши")[-1].strip()
            else:
                return "Не удалось понять содержимое заметки"
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"заметка_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Заметка от {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                f.write(f"{content}\n")
            
            return f"Заметка сохранена в файл {filename}"
            
        except Exception as e:
            return f"Ошибка создания заметки: {e}"

    def file_operations(self, command: str) -> str:
        """Операции с файлами"""
        try:
            if "создай папку" in command:
                folder_name = command.split("создай папку")[-1].strip()
                os.makedirs(folder_name, exist_ok=True)
                return f"Папка {folder_name} создана"
            
            elif "создай файл" in command:
                file_name = command.split("создай файл")[-1].strip()
                with open(file_name, 'w', encoding='utf-8') as f:
                    f.write("")
                return f"Файл {file_name} создан"
            
            elif "удали файл" in command:
                file_name = command.split("удали файл")[-1].strip()
                os.remove(file_name)
                return f"Файл {file_name} удален"
            
            return "Команда работы с файлами выполнена"
            
        except Exception as e:
            return f"Ошибка работы с файлами: {e}"

    def media_control(self, command: str) -> str:
        """Управление медиа"""
        try:
            if "музыка" in command or "песня" in command:
                # Открытие YouTube Music или Spotify
                webbrowser.open("https://music.youtube.com")
                return "Открываю музыкальный сервис"
            
            elif "видео" in command or "фильм" in command:
                # Открытие YouTube
                webbrowser.open("https://youtube.com")
                return "Открываю YouTube"
            
            return "Медиа команда выполнена"
            
        except Exception as e:
            return f"Ошибка медиа управления: {e}"

    def change_settings(self, command: str) -> str:
        """Изменение настроек"""
        try:
            if "скорость голоса" in command:
                # Извлечение числа из команды
                import re
                numbers = re.findall(r'\d+', command)
                if numbers:
                    speed = int(numbers[0])
                    self.preferences['voice_speed'] = speed
                    if self.tts_engine:
                        self.tts_engine.setProperty('rate', speed)
                    
                    # Сохранение в БД
                    self.cursor.execute(
                        "INSERT OR REPLACE INTO user_preferences (key, value) VALUES (?, ?)",
                        ('voice_speed', str(speed))
                    )
                    self.conn.commit()
                    
                    return f"Скорость голоса изменена на {speed}"
            
            return "Настройки изменены"
            
        except Exception as e:
            return f"Ошибка изменения настроек: {e}"

    def show_help(self) -> str:
        """Показать справку"""
        help_text = """
        🤖 Джарвис - Ваш умный помощник!
        
        📋 Доступные команды:
        
        💻 Система:
        • "статус системы" - информация о компьютере
        • "сколько памяти" - использование памяти
        
        🌐 Интернет:
        • "открой сайт [название]" - открыть веб-сайт
        • "найди [запрос]" - поиск в интернете
        
        📱 Приложения:
        • "запусти [приложение]" - запустить программу
        • "открой калькулятор" - открыть калькулятор
        
        🎮 Управление:
        • "нажми [клавиша]" - нажать клавишу
        • "кликни" - клик мышью
        
        📅 Время:
        • "время" - текущее время
        • "дата" - текущая дата
        • "день недели" - день недели
        
        🧮 Вычисления:
        • "посчитай [выражение]" - математические вычисления
        
        📝 Заметки:
        • "заметка [текст]" - создать заметку
        • "запиши [текст]" - записать текст
        
        🎵 Медиа:
        • "музыка" - открыть музыкальный сервис
        • "видео" - открыть YouTube
        
        ⚙️ Настройки:
        • "настройки" - изменить настройки
        • "скорость голоса [число]" - изменить скорость речи
        
        💬 Общение:
        • Задавайте любые вопросы - я постараюсь помочь!
        
        🚪 Выход:
        • "выход" или "пока" - завершить работу
        """
        return help_text.strip()

    def run(self):
        """Основной цикл работы помощника"""
        self.speak("Здравствуйте! Я Джарвис, ваш умный голосовой помощник. Готов к работе!")
        
        print("\n" + "="*50)
        print("🤖 ДЖАРВИС ЗАПУЩЕН")
        print("="*50)
        print("Скажите 'помощь' для списка команд")
        print("Скажите 'выход' для завершения работы")
        print("="*50 + "\n")
        
        while True:
            try:
                command = self.listen()
                if command:
                    # Проверка ключевого слова
                    if self.wake_word in command:
                        command = command.replace(self.wake_word, "").strip()
                        if command:
                            response = self.execute_command(command)
                            self.speak(response)
                            self.save_command_history(command, response, True)
                    elif any(word in command for word in ["джарвис", "джарвис", "jarvis"]):
                        # Прямое обращение без ключевого слова
                        response = self.execute_command(command)
                        self.speak(response)
                        self.save_command_history(command, response, True)
                    else:
                        # Обработка команд без ключевого слова
                        response = self.execute_command(command)
                        self.speak(response)
                        self.save_command_history(command, response, True)
                        
            except KeyboardInterrupt:
                print("\nПрограмма завершена пользователем")
                self.speak("До свидания! Приятного дня!")
                break
            except Exception as e:
                logging.error(f"Ошибка в основном цикле: {e}")
                self.speak("Произошла ошибка. Попробуйте еще раз.")

    def __del__(self):
        """Очистка ресурсов"""
        try:
            if hasattr(self, 'conn'):
                self.conn.close()
            if hasattr(self, 'voice_queue'):
                self.voice_queue.put("STOP")
        except:
            pass

def main():
    """Главная функция"""
    try:
        jarvis = JarvisAssistant()
        jarvis.run()
    except Exception as e:
        logging.error(f"Критическая ошибка: {e}")
        print(f"Ошибка запуска: {e}")

if __name__ == "__main__":
    main()
