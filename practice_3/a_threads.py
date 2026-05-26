"""
Модуль в котором содержаться потоки Qt
"""

import time

import psutil
from PySide6 import QtCore
import requests


class SystemInfo(QtCore.QThread):
    systemInfoReceived = QtCore.Signal(list)  # TODO Создайте экземпляр класса Signal и передайте ему в конструктор тип данных передаваемого значения (в текущем случае list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.delay = None  # TODO создайте атрибут класса self.delay = None, для управлением задержкой получения данных

    def run(self) -> None:  # TODO переопределить метод run
        if self.delay is None:  # TODO Если задержка не передана в поток перед его запуском
            self.delay = 1  # TODO то устанавливайте значение 1

        while True:  # TODO Запустите бесконечный цикл получения информации о системе
            cpu_value = psutil.cpu_percent()  # TODO с помощью вызова функции cpu_percent() в пакете psutil получите загрузку CPU
            ram_value = psutil.virtual_memory().percent  # TODO с помощью вызова функции virtual_memory().percent в пакете psutil получите загрузку RAM
            self.systemInfoReceived.emit([cpu_value, ram_value])  # TODO с помощью метода .emit передайте в виде списка данные о загрузке CPU и RAM
            time.sleep(self.delay)  # TODO с помощью функции .sleep() приостановите выполнение цикла на время self.delay


class WeatherHandler(QtCore.QThread):
    # TODO Пропишите сигналы, которые считаете нужными
    weatherDataReceived = QtCore.Signal(dict)  # Сигнал для передачи данных о погоде.
    errorOccurred = QtCore.Signal(str)  # Сигнал для передачи ошибок.

    def __init__(self, lat, lon, parent=None):
        super().__init__(parent)

        self.__api_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        self.__delay = 10
        self.__status = True

    def setDelay(self, delay) -> None:
        """
        Метод для установки времени задержки обновления сайта

        :param delay: время задержки обновления информации о доступности сайта
        :return: None
        """

        self.__delay = delay

    def stop(self) -> None:
        self.__status = False

    def run(self) -> None:
        # TODO настройте метод для корректной работы

        while self.__status:
            # TODO Примерный код ниже
            """
            response = requests.get(self.__api_url)
            data = response.json()
            ваш_сигнал.emit(data)
            sleep(delay)
            """

            try:
                response = requests.get(self.__api_url)
                if response.status_code == 200:
                    data = response.json()
                    self.weatherDataReceived.emit(data)  # Исправлено: добавлен self.
                else:
                    self.errorOccurred.emit(f"Ошибка запроса: {response.status_code}")
            except requests.exceptions.RequestException as e:
                self.errorOccurred.emit(f"Ошибка сети: {str(e)}")
            except Exception as e:
                self.errorOccurred.emit(f"Неизвестная ошибка: {str(e)}")
            time.sleep(self.__delay)
