"""
Реализовать виджет, который будет работать с потоком WeatherHandler из модуля a_threads

Создавать форму можно как в ручную, так и с помощью программы Designer

Форма должна содержать:
1. поле для ввода широты и долготы (после запуска потока они должны блокироваться)
2. поле для ввода времени задержки (после запуска потока оно должно блокироваться)
3. поле для вывода информации о погоде в указанных координатах
4. поток необходимо запускать и останавливать при нажатии на кнопку
"""

from PySide6 import QtWidgets, QtCore, QtGui
from a_threads import WeatherHandler


class WeatherWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Создаем основной макет
        self.main_layout = QtWidgets.QVBoxLayout()
        self.setLayout(self.main_layout)

        # Поля для координат
        self.lat_label = QtWidgets.QLabel("Широта:")
        self.lat_edit = QtWidgets.QLineEdit()

        self.lon_label = QtWidgets.QLabel("Долгота:")
        self.lon_edit = QtWidgets.QLineEdit()

        # Поле задержки
        self.delay_label = QtWidgets.QLabel("Задержка (сек):")
        self.delay_spin = QtWidgets.QSpinBox()
        self.delay_spin.setRange(1, 60)
        self.delay_spin.setValue(10)

        # Кнопка управления
        self.control_button = QtWidgets.QPushButton("Запустить мониторинг")

        # Поле вывода данных
        self.weather_info = QtWidgets.QLabel("Ожидание данных...")
        self.weather_info.setWordWrap(True)

        # Добавляем элементы в макет
        self.main_layout.addWidget(self.lat_label)
        self.main_layout.addWidget(self.lat_edit)
        self.main_layout.addWidget(self.lon_label)
        self.main_layout.addWidget(self.lon_edit)
        self.main_layout.addWidget(self.delay_label)
        self.main_layout.addWidget(self.delay_spin)
        self.main_layout.addWidget(self.control_button)
        self.main_layout.addWidget(self.weather_info)

        # Инициализация потока
        self.weather_thread = None

        # Подключение сигналов
        self.control_button.clicked.connect(self.toggle_monitoring)

    def toggle_monitoring(self):
        if self.weather_thread is None:
            # Проверяем корректность введенных координат
            try:
                lat = float(self.lat_edit.text())
                lon = float(self.lon_edit.text())
            except ValueError:
                self.weather_info.setText("Ошибка: введите корректные координаты!")
                return

            # Создаем поток
            self.weather_thread = WeatherHandler(lat, lon, self)
            self.weather_thread.weatherDataReceived.connect(self.update_weather)

            # Блокируем поля ввода
            self.lat_edit.setEnabled(False)
            self.lon_edit.setEnabled(False)
            self.delay_spin.setEnabled(False)
            self.control_button.setText("Остановить мониторинг")

            # Устанавливаем задержку
            self.weather_thread.setDelay(self.delay_spin.value())

            # Запускаем поток
            self.weather_thread.start()
        else:
            # Останавливаем мониторинг
            self.weather_thread.stop()
            self.weather_thread = None

            # Разблокируем поля
            self.lat_edit.setEnabled(True)
            self.lon_edit.setEnabled(True)
            self.delay_spin.setEnabled(True)
            self.control_button.setText("Запустить мониторинг")
            self.weather_info.setText("Ожидание данных...")

    def update_weather(self, data):
        try:
            current_weather = data.get('current_weather', {})
            temp = current_weather.get('temperature', 'Н/Д')
            wind_speed = current_weather.get('windspeed_ms', 'Н/Д')
            wind_dir = current_weather.get('winddirection', 'Н/Д')
            weathercode = current_weather.get('weathercode', 'Н/Д')
            humidity = current_weather.get('humidity', 'Н/Д')

            # Определяем описание погоды
            weather_conditions = {
                0: "Ясно",
                1: "Ясно",
                2: "Небольшая облачность",
                3: "Облачно",
                45: "Туман",
                56: "Дымка",
                61: "Небольшой дождь",
                63: "Дождь",
                71: "Небольшой снег",
                73: "Снег",
                75: "Сильный снег",
                80: "Небольшой дождь",
                95: "Гроза",
                96: "Гроза со снегом",
                99: "Торнадо"
            }

            # Формируем строку с информацией
            weather_text = (
                f"Текущая погода:\n"
                f"Температура: {temp}°C\n"
                f"Влажность: {humidity}%\n"
                f"Скорость ветра: {wind_speed} м/с\n"
                f"Направление ветра: {wind_dir}°\n"
                f"Состояние: {weather_conditions.get(weathercode, 'Неизвестно')}"
            )

            self.weather_info.setText(weather_text)

        except Exception as e:
            self.weather_info.setText(f"Ошибка при получении данных: {str(e)}")

    def handle_error(self, error_message):
        self.weather_info.setText(f"Произошла ошибка: {error_message}")
        self.control_button.setText("Запустить мониторинг")
        self.lat_edit.setEnabled(True)
        self.lon_edit.setEnabled(True)
        self.delay_spin.setEnabled(True)
        self.weather_thread = None


if __name__ == "__main__":
    app = QtWidgets.QApplication()

    window = WeatherWidget()
    window.show()

    app.exec()