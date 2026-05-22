"""
Реализуйте программу проверки состояния окна:
Форма для приложения (ui/c_signals_events_form.ui)

Программа должна обладать следующим функционалом:

1. Возможность перемещения окна по заданным координатам.
2. Возможность получения параметров экрана (вывод производить в plainTextEdit + добавлять время).
    * Кол-во экранов
    * Текущий основной монитор
    * Разрешение экрана
    * На каком экране окно находится
    * Размеры окна
    * Минимальные размеры окна
    * Текущее положение (координаты) окна
    * Координаты центра приложения
    * Отслеживание состояния окна (свернуто/развёрнуто/активно/отображено)
3. Возможность отслеживания состояния окна (вывод производить в консоль + добавлять время).
    * При перемещении окна выводить его старую и новую позицию
    * При изменении размера окна выводить его новый размер
"""


from PySide6 import QtWidgets, QtGui
from datetime import datetime


class Window(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.old_position = self.pos()  # Сохраняем начальную позицию
        self.initUi()
        self.initSignals()
        self.update_window_info()  # Обновляем информацию при запуске

    def initUi(self) -> None:
        """Инициализация интерфейса"""
        # Поле для лога
        self.plainTextEdit = QtWidgets.QPlainTextEdit()
        self.plainTextEdit.setPlaceholderText("Информация о состоянии окна...")

        # Поля для ввода координат
        self.xSpinBox = QtWidgets.QSpinBox()
        self.xSpinBox.setRange(-10000, 10000)
        self.ySpinBox = QtWidgets.QSpinBox()
        self.ySpinBox.setRange(-10000, 10000)

        # Кнопка перемещения окна
        self.moveButton = QtWidgets.QPushButton("Переместить окно")

        # Кнопка обновления информации
        self.refreshButton = QtWidgets.QPushButton("Обновить информацию")

        # Макет для координат и кнопки.
        layout_coords = QtWidgets.QHBoxLayout()
        layout_coords.addWidget(QtWidgets.QLabel("X:"))
        layout_coords.addWidget(self.xSpinBox)
        layout_coords.addWidget(QtWidgets.QLabel("Y:"))
        layout_coords.addWidget(self.ySpinBox)
        layout_coords.addWidget(self.moveButton)

        # Основной макет.
        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(layout_coords)
        layout.addWidget(self.refreshButton)
        layout.addWidget(self.plainTextEdit)

        self.setLayout(layout)
        self.setWindowTitle("Проверка состояния окна")
        self.resize(600, 400)

    def initSignals(self) -> None:
        """Инициализация сигналов"""
        self.moveButton.clicked.connect(self.moveWindowToCoords)
        self.refreshButton.clicked.connect(self.update_window_info)

    def get_timestamp(self) -> str:
        """Возвращает текущую дату и время в формате строки"""
        return datetime.now().strftime("%H:%M:%S.%f")[:-3]

    def log_to_console(self, message: str) -> None:
        """Вывод в консоль с меткой времени"""
        print(f"[{self.get_timestamp()}] {message}")

    def log_to_plain_text_edit(self, message: str) -> None:
        """Вывод в plainTextEdit с меткой времени"""
        self.plainTextEdit.appendPlainText(f"[{self.get_timestamp()}] {message}")

    def moveWindowToCoords(self) -> None:
        """Перемещение окна по заданным координатам"""
        x = self.xSpinBox.value()
        y = self.ySpinBox.value()
        old_pos = self.pos()
        self.move(x, y)
        new_pos = self.pos()

        # Вывод в консоль старой и новой позиции.
        self.log_to_console(f"Окно перемещено: старая позиция {old_pos}, новая позиция {new_pos}")

    def update_window_info(self) -> None:
        """Обновление информации о состоянии окна"""
        info = []

        # Количество экранов.
        screen_count = len(QtWidgets.QApplication.screens())
        info.append(f"Количество экранов: {screen_count}")

        # Текущий основной монитор
        primary_screen = QtWidgets.QApplication.primaryScreen()
        info.append(f"Основной монитор: {primary_screen.name()}")

        # Разрешение экрана (текущего монитора).
        current_screen = self.screen()
        geometry = current_screen.geometry()
        info.append(f"Разрешение экрана: {geometry.width()}x{geometry.height()}")

        # На каком экране окно находится.
        info.append(f"Экран окна: {current_screen.name()}")

        # Размеры окна.
        size = self.size()
        info.append(f"Размеры окна: {size.width()}x{size.height()}")

        # Минимальные размеры окна.
        min_size = self.minimumSize()
        info.append(f"Минимальные размеры окна: {min_size.width()}x{min_size.height()}")


        # Текущее положение (координаты) окна.
        pos = self.pos()
        info.append(f"Текущее положение: X={pos.x()}, Y={pos.y()}")

        # Координаты центра приложения.
        center_x = pos.x() + size.width() // 2
        center_y = pos.y() + size.height() // 2
        info.append(f"Координаты центра: X={center_x}, Y={center_y}")

        # Отслеживание состояния окна.
        if self.isMinimized():
            info.append("Состояние окна: Свёрнуто")
        elif self.isMaximized():
            info.append("Состояние окна: Развёрнуто на весь экран")
        elif self.isActiveWindow():
            info.append("Состояние окна: Активно")
        else:
            info.append("Состояние окна: Отображено")


        # Очищаем и обновляем plainTextEdit.
        self.plainTextEdit.clear()
        for line in info:
            self.log_to_plain_text_edit(line)

    # Переопределённые методы для отслеживания изменений.
    def moveEvent(self, event: QtGui.QMoveEvent) -> None:
        """Отслеживание перемещения окна"""
        old_pos = self.old_position
        new_pos = event.pos()
        self.log_to_console(f"Окно перемещено: старая позиция {old_pos}, новая позиция {new_pos}")
        self.old_position = new_pos
        super().moveEvent(event)

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        """Отслеживание изменения размера окна"""
        new_size = event.size()
        self.log_to_console(f"Размер окна изменён: {new_size.width()}x{new_size.height()}")
        super().resizeEvent(event)


if __name__ == "__main__":
    app = QtWidgets.QApplication()

    window = Window()
    window.show()

    app.exec()
