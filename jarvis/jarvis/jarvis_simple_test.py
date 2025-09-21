"""
Упрощенная версия Джарвиса для тестирования
"""

import os
import subprocess
import webbrowser
from datetime import datetime
import json

class SimpleJarvis:
    def __init__(self):
        self.command_history = []
        self.is_running = True
        
    def speak(self, text):
        """Вывод текста в консоль"""
        print(f"🤖 Джарвис: {text}")
    
    def listen(self):
        """Получение команды от пользователя"""
        print("🎤 Введите команду (или 'выход' для завершения):")
        return input("👤 Вы: ").lower().strip()
    
    def execute_command(self, command):
        """Выполнение команды"""
        if not command:
            return "Команда пустая"
        
        # Сохранение в историю
        self.command_history.append(command)
        
        # Выход
        if command in ["выход", "пока", "до свидания", "exit", "quit"]:
            self.is_running = False
            return "До свидания! Приятного дня!"
        
        # Время
        elif "время" in command:
            now = datetime.now()
            return f"Сейчас {now.strftime('%H:%M')}"
        
        # Дата
        elif "дата" in command:
            now = datetime.now()
            return f"Сегодня {now.strftime('%d.%m.%Y')}"
        
        # Открытие сайтов
        elif "открой" in command and "сайт" in command:
            site = command.split("сайт")[-1].strip()
            site_mapping = {
                "вконтакте": "https://vk.com",
                "вк": "https://vk.com",
                "ютуб": "https://youtube.com",
                "youtube": "https://youtube.com",
                "гугл": "https://google.com",
                "google": "https://google.com",
                "яндекс": "https://yandex.ru"
            }
            
            if site in site_mapping:
                webbrowser.open(site_mapping[site])
                return f"Открываю {site}"
            else:
                return f"Сайт {site} не найден в списке"
        
        # Запуск приложений
        elif "запусти" in command:
            app = command.split("запусти")[-1].strip()
            app_mapping = {
                "калькулятор": "calc.exe",
                "блокнот": "notepad.exe",
                "проводник": "explorer.exe"
            }
            
            if app in app_mapping:
                try:
                    subprocess.Popen(app_mapping[app])
                    return f"Запускаю {app}"
                except:
                    return f"Не удалось запустить {app}"
            else:
                return f"Приложение {app} не найдено"
        
        # Системная информация
        elif "система" in command or "компьютер" in command:
            return f"""
            💻 Информация о системе:
            • Пользователь: {os.getenv('USERNAME', 'Unknown')}
            • Текущая папка: {os.getcwd()}
            • Время: {datetime.now().strftime('%H:%M:%S')}
            """
        
        # Помощь
        elif "помощь" in command or "help" in command:
            return """
            🤖 Джарвис - Умный помощник!
            
            📋 Доступные команды:
            • "время" - показать время
            • "дата" - показать дату
            • "открой сайт [название]" - открыть сайт
            • "запусти [приложение]" - запустить программу
            • "система" - информация о системе
            • "помощь" - показать эту справку
            • "выход" - завершить работу
            """
        
        # Математические вычисления
        elif "посчитай" in command or "вычисли" in command:
            try:
                # Извлечение выражения
                if "посчитай" in command:
                    expr = command.split("посчитай")[-1].strip()
                else:
                    expr = command.split("вычисли")[-1].strip()
                
                # Замена слов на символы
                expr = expr.replace("плюс", "+").replace("минус", "-")
                expr = expr.replace("умножить на", "*").replace("разделить на", "/")
                
                # Безопасное вычисление
                allowed_chars = set('0123456789+-*/(). ')
                if all(c in allowed_chars for c in expr):
                    result = eval(expr)
                    return f"Результат: {result}"
                else:
                    return "Выражение содержит недопустимые символы"
            except:
                return "Ошибка вычисления"
        
        # Создание заметок
        elif "заметка" in command:
            content = command.split("заметка")[-1].strip()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"заметка_{timestamp}.txt"
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Заметка от {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                    f.write(f"{content}\n")
                return f"Заметка сохранена в файл {filename}"
            except:
                return "Ошибка создания заметки"
        
        # Поиск в интернете
        elif "найди" in command:
            query = command.split("найди")[-1].strip()
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            return f"Выполняю поиск: {query}"
        
        # Неизвестная команда
        else:
            return f"Не понимаю команду: '{command}'. Скажите 'помощь' для списка команд."
    
    def run(self):
        """Основной цикл работы"""
        self.speak("Здравствуйте! Я Джарвис, ваш умный помощник. Готов к работе!")
        
        print("\n" + "="*50)
        print("🤖 ДЖАРВИС ЗАПУЩЕН (ТЕСТОВАЯ ВЕРСИЯ)")
        print("="*50)
        print("Введите 'помощь' для списка команд")
        print("Введите 'выход' для завершения работы")
        print("="*50 + "\n")
        
        while self.is_running:
            try:
                command = self.listen()
                if command:
                    response = self.execute_command(command)
                    self.speak(response)
                    
                    if not self.is_running:
                        break
                        
            except KeyboardInterrupt:
                print("\nПрограмма завершена пользователем")
                self.speak("До свидания!")
                break
            except Exception as e:
                print(f"Ошибка: {e}")
                self.speak("Произошла ошибка. Попробуйте еще раз.")

def main():
    """Главная функция"""
    try:
        jarvis = SimpleJarvis()
        jarvis.run()
    except Exception as e:
        print(f"Критическая ошибка: {e}")

if __name__ == "__main__":
    main()
