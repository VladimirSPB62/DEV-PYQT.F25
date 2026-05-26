"""
Реализовать виджет, который будет работать с потоком SystemInfo из модуля a_threads

Создавать форму можно как в ручную, так и с помощью программы Designer

Форма должна содержать:
1. поле для ввода времени задержки
2. поле для вывода информации о загрузке CPU
3. поле для вывода информации о загрузке RAM
4. поток необходимо запускать сразу при старте приложения
5. установку времени задержки сделать "горячей", т.е. поток должен сразу
реагировать на изменение времени задержки
"""

from PySide6 import QtWidgets, QtGui
from a_threads import SystemInfo


class SystemInfoWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Создаем основной макет
        self.main_layout = QtWidgets.QVBoxLayout()
        self.setLayout(self.main_layout)

        # Поле для задержки
        self.delay_label = QtWidgets.QLabel("Задержка (сек):")
        self.delay_spin = QtWidgets.QSpinBox()
        self.delay_spin.setRange(1, 10)
        self.delay_spin.setValue(1)

        # Поля для отображения данных
        self.cpu_label = QtWidgets.QLabel("CPU: 0%")
        self.ram_label = QtWidgets.QLabel("RAM: 0%")

        # Добавляем элементы в макет
        self.main_layout.addWidget(self.delay_label)
        self.main_layout.addWidget(self.delay_spin)
        self.main_layout.addWidget(self.cpu_label)
        self.main_layout.addWidget(self.ram_label)

        # Создаем и настраиваем поток
        self.system_thread = SystemInfo()
        self.system_thread.systemInfoReceived.connect(self.update_info)
        self.delay_spin.valueChanged.connect(self.update_delay)

        # Запускаем поток при инициализации
        self.system_thread.start()

    def update_info(self, data):
        if len(data) == 2:
            cpu_value, ram_value = data
            self.cpu_label.setText(f"CPU: {cpu_value}%")
            self.ram_label.setText(f"RAM: {ram_value}%")

    def update_delay(self):
        self.system_thread.delay = self.delay_spin.value()


if __name__ == "__main__":
    app = QtWidgets.QApplication()

    window = SystemInfoWidget()
    window.show()

    app.exec()