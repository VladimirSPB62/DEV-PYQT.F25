"""
Реализуйте программу взаимодействия виджетов друг с другом:
Форма для приложения (ui/d_eventfilter_settings_form.ui)

Программа должна обладать следующим функционалом:

1. Добавить для dial возможность установки значений кнопками клавиатуры(+ и -),
   выводить новые значения в консоль

2. Соединить между собой QDial, QSlider, QLCDNumber
   (изменение значения в одном, изменяет значения в других)

3. Для QLCDNumber сделать отображение в различных системах счисления (oct, hex, bin, dec),
   изменять формат отображаемого значения в зависимости от выбранного в comboBox параметра.

4. Сохранять значение выбранного в comboBox режима отображения
   и значение LCDNumber в QSettings, при перезапуске программы выводить
   в него соответствующие значения
"""

from PySide6 import QtWidgets, QtCore


class Window(QtWidgets.QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = QtCore.QSettings("MyCompany", "EventFilterApp")

        self.lcd_modes = {
            "hex": QtWidgets.QLCDNumber.Mode.Hex,
            "dec": QtWidgets.QLCDNumber.Mode.Dec,
            "oct": QtWidgets.QLCDNumber.Mode.Oct,
            "bin": QtWidgets.QLCDNumber.Mode.Bin,
        }

        self.initUi()
        self.loadSettings()

    def initUi(self) -> None:
        """Инициализация интерфейса"""
        layout = QtWidgets.QVBoxLayout()

        # Создаём виджеты
        self.dial = QtWidgets.QDial()
        self.dial.valueChanged.connect(self.onValueChanged)
        self.dial.installEventFilter(self)

        self.lcd = QtWidgets.QLCDNumber()
        self.lcd.display(14)
        self.lcd.setMinimumHeight(60)
        self.lcd.setSegmentStyle(QtWidgets.QLCDNumber.SegmentStyle.Flat)

        self.slider = QtWidgets.QSlider()
        self.slider.setOrientation(QtCore.Qt.Orientation.Horizontal)
        # self.slider.setRange(0, 255)
        self.slider.valueChanged.connect(self.onValueChanged)

        self.cb = QtWidgets.QComboBox()
        self.cb.addItems(list(self.lcd_modes.keys()))
        self.cb.currentTextChanged.connect(lambda mode: self.lcd.setMode(self.lcd_modes[mode]))

        # Добавляем виджеты в макет.
        layout.addWidget(QtWidgets.QLabel("Dial (регулируется клавишами +/-)"))
        layout.addWidget(self.dial)
        layout.addWidget(QtWidgets.QLabel("LCD Number (разные системы счисления)"))
        layout.addWidget(self.lcd)
        layout.addWidget(QtWidgets.QLabel("Slider"))
        layout.addWidget(self.slider)
        layout.addWidget(QtWidgets.QLabel("Режим отображения:"))
        layout.addWidget(self.cb)

        self.setLayout(layout)
        self.setWindowTitle("Взаимодействие виджетов и фильтрация событий")

    def onValueChanged(self, value: int) -> None:
        """Синхронизация значений между dial, slider и lcd"""
        # Блокируем сигналы, чтобы избежать рекурсии.
        self.dial.blockSignals(True)
        self.slider.blockSignals(True)

        self.dial.setValue(value)
        self.slider.setValue(value)
        self.lcd.display(value)

        # Разблокируем сигналы.
        self.dial.blockSignals(False)
        self.slider.blockSignals(False)

        print(f"Новое значение: {value}")

    def onModeChanged(self, mode: str) -> None:
        """Изменение режима отображения LCD Number"""
        if mode in self.lcd_modes:
            self.lcd.setMode(self.lcd_modes[mode])
            print(f"Режим отображения изменён на: {mode}")

    def eventFilter(self, watched, event) -> bool:
        """Обработка клавиатурных событий для dial"""
        if watched == self.dial and event.type() == QtCore.QEvent.Type.KeyPress:
            current_value = self.dial.value()

            if event.key() == QtCore.Qt.Key.Key_Minus:
                new_value = max(0, current_value - 1)
                self.dial.setValue(new_value)
                print(f"Dial уменьшено: {current_value} → {new_value}")
                return True

            elif event.key() == QtCore.Qt.Key.Key_Plus:
                new_value = min(255, current_value + 1)
                self.dial.setValue(new_value)
                print(f"Dial увеличено: {current_value} → {new_value}")
                return True

        return super().eventFilter(watched, event)

    def loadSettings(self) -> None:
        """Загрузка сохранённых настроек при запуске"""
        # Загружаем режим отображения.
        saved_mode = self.settings.value("lcd_mode", "dec")
        index = self.cb.findText(saved_mode)
        if index != -1:
            self.cb.setCurrentIndex(index)
            self.onModeChanged(saved_mode)

        # Загружаем значение LCD.
        saved_value = self.settings.value("lcd_value", 14, type=int)
        self.onValueChanged(saved_value)


    def closeEvent(self, event) -> None:
        """Сохранение настроек при закрытии окна"""
        # Сохраняем режим отображения.
        self.settings.setValue("lcd_mode", self.cb.currentText())
        # Сохраняем значение LCD
        self.settings.setValue("lcd_value", self.lcd.value())

        super().closeEvent(event)


if __name__ == "__main__":
    app = QtWidgets.QApplication()

    window = Window()
    window.show()

    app.exec()
