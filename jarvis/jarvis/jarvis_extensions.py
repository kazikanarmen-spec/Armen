"""
Расширения для Джарвиса - дополнительные функции и возможности
"""

import requests
import json
import re
import os
import subprocess
import webbrowser
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

class JarvisExtensions:
    """Класс с дополнительными функциями для Джарвиса"""
    
    def __init__(self):
        self.weather_api_key = None
        self.news_api_key = None
        self.currency_api_key = None
        self.load_api_keys()
    
    def load_api_keys(self):
        """Загрузка API ключей из файла"""
        try:
            if os.path.exists('api_keys.json'):
                with open('api_keys.json', 'r') as f:
                    keys = json.load(f)
                    self.weather_api_key = keys.get('weather_api_key')
                    self.news_api_key = keys.get('news_api_key')
                    self.currency_api_key = keys.get('currency_api_key')
        except Exception as e:
            logging.error(f"Ошибка загрузки API ключей: {e}")
    
    def get_weather_real(self, city: str = "Москва") -> str:
        """Получение реальной погоды через API"""
        if not self.weather_api_key:
            return "API ключ для погоды не настроен. Создайте файл api_keys.json"
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': self.weather_api_key,
                'units': 'metric',
                'lang': 'ru'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if response.status_code == 200:
                temp = data['main']['temp']
                humidity = data['main']['humidity']
                description = data['weather'][0]['description']
                wind_speed = data['wind']['speed']
                
                weather_info = f"""
                🌤️ Погода в {city}:
                • Температура: {temp}°C
                • Описание: {description}
                • Влажность: {humidity}%
                • Ветер: {wind_speed} м/с
                """
                return weather_info.strip()
            else:
                return f"Ошибка получения погоды: {data.get('message', 'Неизвестная ошибка')}"
                
        except Exception as e:
            logging.error(f"Ошибка получения погоды: {e}")
            return f"Ошибка получения погоды: {e}"
    
    def get_news(self, category: str = "general", count: int = 5) -> str:
        """Получение новостей"""
        if not self.news_api_key:
            return "API ключ для новостей не настроен"
        
        try:
            url = "https://newsapi.org/v2/top-headlines"
            params = {
                'country': 'ru',
                'category': category,
                'apiKey': self.news_api_key,
                'pageSize': count
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if response.status_code == 200 and data['articles']:
                news_text = f"📰 Последние новости ({category}):\n\n"
                
                for i, article in enumerate(data['articles'][:count], 1):
                    title = article['title']
                    news_text += f"{i}. {title}\n"
                
                return news_text.strip()
            else:
                return "Не удалось получить новости"
                
        except Exception as e:
            logging.error(f"Ошибка получения новостей: {e}")
            return f"Ошибка получения новостей: {e}"
    
    def get_currency_rate(self, from_currency: str = "USD", to_currency: str = "RUB") -> str:
        """Получение курса валют"""
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if response.status_code == 200:
                rate = data['rates'].get(to_currency)
                if rate:
                    return f"💱 Курс {from_currency}/{to_currency}: {rate:.4f}"
                else:
                    return f"Валюта {to_currency} не найдена"
            else:
                return "Ошибка получения курса валют"
                
        except Exception as e:
            logging.error(f"Ошибка получения курса валют: {e}")
            return f"Ошибка получения курса валют: {e}"
    
    def translate_text(self, text: str, target_lang: str = "en") -> str:
        """Перевод текста (заглушка)"""
        # Здесь можно интегрировать Google Translate API
        return f"Перевод '{text}' на {target_lang} (функция в разработке)"
    
    def set_reminder(self, text: str, time_str: str) -> str:
        """Установка напоминания"""
        try:
            # Парсинг времени
            time_patterns = [
                r'через (\d+) минут',
                r'через (\d+) часов',
                r'в (\d{1,2}):(\d{2})',
                r'через (\d+) дней'
            ]
            
            reminder_time = None
            
            for pattern in time_patterns:
                match = re.search(pattern, time_str)
                if match:
                    if 'минут' in time_str:
                        minutes = int(match.group(1))
                        reminder_time = datetime.now() + timedelta(minutes=minutes)
                    elif 'часов' in time_str:
                        hours = int(match.group(1))
                        reminder_time = datetime.now() + timedelta(hours=hours)
                    elif 'дней' in time_str:
                        days = int(match.group(1))
                        reminder_time = datetime.now() + timedelta(days=days)
                    elif ':' in time_str:
                        hour, minute = int(match.group(1)), int(match.group(2))
                        reminder_time = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
                        if reminder_time < datetime.now():
                            reminder_time += timedelta(days=1)
                    break
            
            if reminder_time:
                # Сохранение напоминания в файл
                reminder_data = {
                    'text': text,
                    'time': reminder_time.isoformat(),
                    'created': datetime.now().isoformat()
                }
                
                reminders_file = 'reminders.json'
                reminders = []
                
                if os.path.exists(reminders_file):
                    with open(reminders_file, 'r', encoding='utf-8') as f:
                        reminders = json.load(f)
                
                reminders.append(reminder_data)
                
                with open(reminders_file, 'w', encoding='utf-8') as f:
                    json.dump(reminders, f, ensure_ascii=False, indent=2)
                
                return f"⏰ Напоминание установлено на {reminder_time.strftime('%H:%M, %d.%m.%Y')}: {text}"
            else:
                return "Не удалось распознать время напоминания"
                
        except Exception as e:
            logging.error(f"Ошибка установки напоминания: {e}")
            return f"Ошибка установки напоминания: {e}"
    
    def check_reminders(self) -> List[str]:
        """Проверка активных напоминаний"""
        try:
            reminders_file = 'reminders.json'
            if not os.path.exists(reminders_file):
                return []
            
            with open(reminders_file, 'r', encoding='utf-8') as f:
                reminders = json.load(f)
            
            current_time = datetime.now()
            active_reminders = []
            updated_reminders = []
            
            for reminder in reminders:
                reminder_time = datetime.fromisoformat(reminder['time'])
                if reminder_time <= current_time:
                    active_reminders.append(reminder['text'])
                else:
                    updated_reminders.append(reminder)
            
            # Обновление файла (удаление выполненных напоминаний)
            with open(reminders_file, 'w', encoding='utf-8') as f:
                json.dump(updated_reminders, f, ensure_ascii=False, indent=2)
            
            return active_reminders
            
        except Exception as e:
            logging.error(f"Ошибка проверки напоминаний: {e}")
            return []
    
    def system_optimization(self) -> str:
        """Оптимизация системы"""
        try:
            import psutil
            
            # Очистка временных файлов
            temp_dirs = [
                os.environ.get('TEMP', ''),
                os.environ.get('TMP', ''),
                os.path.expanduser('~/.cache')
            ]
            
            cleaned_files = 0
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    for root, dirs, files in os.walk(temp_dir):
                        for file in files:
                            try:
                                file_path = os.path.join(root, file)
                                if os.path.isfile(file_path):
                                    os.remove(file_path)
                                    cleaned_files += 1
                            except:
                                pass
            
            # Информация о системе
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            optimization_info = f"""
            🧹 Оптимизация системы завершена:
            • Очищено временных файлов: {cleaned_files}
            • Свободная память: {memory.available // (1024**3)}GB
            • Свободное место на диске: {disk.free // (1024**3)}GB
            """
            
            return optimization_info.strip()
            
        except Exception as e:
            logging.error(f"Ошибка оптимизации системы: {e}")
            return f"Ошибка оптимизации системы: {e}"
    
    def create_backup(self, folder_path: str = ".") -> str:
        """Создание резервной копии"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}"
            
            if os.path.exists(folder_path):
                import shutil
                shutil.make_archive(backup_name, 'zip', folder_path)
                return f"💾 Резервная копия создана: {backup_name}.zip"
            else:
                return f"Папка {folder_path} не найдена"
                
        except Exception as e:
            logging.error(f"Ошибка создания резервной копии: {e}")
            return f"Ошибка создания резервной копии: {e}"
    
    def network_diagnostics(self) -> str:
        """Диагностика сети"""
        try:
            import socket
            
            # Проверка интернет-соединения
            try:
                socket.create_connection(("8.8.8.8", 53), timeout=3)
                internet_status = "✅ Интернет доступен"
            except:
                internet_status = "❌ Интернет недоступен"
            
            # Получение IP адреса
            try:
                hostname = socket.gethostname()
                local_ip = socket.gethostbyname(hostname)
            except:
                local_ip = "Не удалось определить"
            
            # Проверка DNS
            try:
                socket.gethostbyname("google.com")
                dns_status = "✅ DNS работает"
            except:
                dns_status = "❌ Проблемы с DNS"
            
            diagnostics = f"""
            🌐 Диагностика сети:
            • {internet_status}
            • Локальный IP: {local_ip}
            • {dns_status}
            """
            
            return diagnostics.strip()
            
        except Exception as e:
            logging.error(f"Ошибка диагностики сети: {e}")
            return f"Ошибка диагностики сети: {e}"
    
    def process_management(self, action: str, process_name: str = None) -> str:
        """Управление процессами"""
        try:
            import psutil
            
            if action == "list":
                # Список процессов
                processes = []
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                    try:
                        processes.append(proc.info)
                    except:
                        pass
                
                # Сортировка по использованию CPU
                processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
                
                result = "📋 Топ процессов по CPU:\n"
                for i, proc in enumerate(processes[:10], 1):
                    result += f"{i}. {proc['name']} (PID: {proc['pid']}) - CPU: {proc['cpu_percent']:.1f}%\n"
                
                return result.strip()
            
            elif action == "kill" and process_name:
                # Завершение процесса
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        if process_name.lower() in proc.info['name'].lower():
                            proc.kill()
                            return f"✅ Процесс {proc.info['name']} (PID: {proc.info['pid']}) завершен"
                    except:
                        pass
                
                return f"❌ Процесс {process_name} не найден"
            
            else:
                return "Использование: 'процессы' для списка, 'убить [имя]' для завершения"
                
        except Exception as e:
            logging.error(f"Ошибка управления процессами: {e}")
            return f"Ошибка управления процессами: {e}"
    
    def file_search(self, query: str, path: str = ".") -> str:
        """Поиск файлов"""
        try:
            import glob
            
            # Поиск файлов по шаблону
            search_pattern = os.path.join(path, f"*{query}*")
            files = glob.glob(search_pattern, recursive=True)
            
            if files:
                result = f"🔍 Найдено файлов с '{query}':\n"
                for i, file in enumerate(files[:10], 1):  # Показываем первые 10
                    file_size = os.path.getsize(file) if os.path.isfile(file) else 0
                    result += f"{i}. {file} ({file_size} байт)\n"
                
                if len(files) > 10:
                    result += f"... и еще {len(files) - 10} файлов"
                
                return result.strip()
            else:
                return f"❌ Файлы с '{query}' не найдены"
                
        except Exception as e:
            logging.error(f"Ошибка поиска файлов: {e}")
            return f"Ошибка поиска файлов: {e}"

# Создание экземпляра расширений
extensions = JarvisExtensions()
