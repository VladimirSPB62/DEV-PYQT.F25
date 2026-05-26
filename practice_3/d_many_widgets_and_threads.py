"""
Реализовать окно, которое будет объединять в себе сразу два предыдущих виджета
"""
from PySide6 import QtWidgets
from b_systeminfo_widget import SystemInfoWidget
from c_weatherapi_widget import WeatherWidget


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Мониторинг системы и погоды")
        self.resize(400, 400)

        # Создаем центральный виджет.
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # Создаем основной макет.
        main_layout = QtWidgets.QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Создаем вкладки.
        tab_widget = QtWidgets.QTabWidget()
        main_layout.addWidget(tab_widget)

        # Добавляем вкладку с системной информацией.
        self.system_widget = SystemInfoWidget()
        tab_widget.addTab(self.system_widget, "Системный мониторинг")

        # Добавляем вкладку с погодой.
        self.weather_widget = WeatherWidget()
        tab_widget.addTab(self.weather_widget, "Погода")


if __name__ == "__main__":
    app = QtWidgets.QApplication()

    window = MainWindow()
    window.show()

    app.exec()
