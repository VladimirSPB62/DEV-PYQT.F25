# «Монитор ресурсов системы»
# Задача: разработать приложение, которое периодически обновляет в фоновом режиме информацию о «нагрузке»
# (CPU, RAM, диски — можно эмулировать) и отображает её в UI.

# Можно либо использовать реальные данные из psutil, либо полностью эмулировать значения — на ваше усмотрение.

# Функциональные требования

# Отображение в таблице/списке текущих «ресурсов»:
# - CPU: % загрузки,
# - RAM: использовано/доступно,
# - Диск: использовано/доступно.

# Обновление данных каждые N миллисекунд/секунд:
# - выполняется в фоновом потоке,
# - интерфейс не блокируется.

# Возможность:
# - запускать/останавливать мониторинг,
# - изменять период обновления (через QSpinBox).

# Требования к GUI и виджетам.
# Виджеты:
# - QTableWidget или несколько QLabel с текущими значениями,
# - QPushButton (Старт, Стоп),
# - QSpinBox/QSlider (интервал опроса), возможно QChartView/графики.
# Отображение времени последнего обновления.

# Сигналы и слоты
# Worker:
# - metrics_updated(dict metrics) — словарь/структура с текущими значениями,
# - stopped() — мониторинг остановлен,
# - error(str message).
# UI:
# - слот для обновления таблицы/лейблов при каждом metrics_updated,
# - слот для обработки изменения интервала (передача в worker).
# Потоки:
# Worker выполняется в отдельном потоке, который:
# - в цикле с заданным интервалом собирает/генерирует данные,
# - отправляет их в UI через сигнал.
# Корректное завершение при нажатии «Стоп» и при закрытии окна.


import time
import random
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QSpinBox, QLabel,
    QHeaderView, QMessageBox
)
from PySide6.QtCore import QObject, Signal, Slot, QThread, Qt


class ResourceWorker(QObject):
    """
    Рабочий класс, который выполняется в отдельном потоке.
    Собирает данные о системе и передает их в основной поток через сигналы.
    """
    # Сигналы (позволяют безопасно передавать данные между потоками).
    metrics_updated = Signal(dict)  # Передает словарь с данными.
    stopped = Signal()              # Сообщает о завершении работы.
    error = Signal(str)             # Сообщает об ошибке.

    def __init__(self):
        super().__init__()
        self._running = False
        self._interval = 1.0  # интервал сбора данных в секундах.

        # --- Константы для эмуляции (если psutil не установлен) ---.
        self.SIMULATED_TOTAL_RAM_GB = 16
        self.SIMULATED_TOTAL_DISK_GB = 512

    @Slot()
    def start_monitoring(self):
        """Запускает цикл сбора данных."""
        if self._running:
            return

        self._running = True
        self._loop()

    def _loop(self):
        """Основной цикл работы."""
        while self._running:
            try:
                # Сбор данных (эмуляция или реальная).
                data = self._get_metrics()

                # Отправка данных в UI.
                self.metrics_updated.emit(data)

                # Пауза. Чтобы можно было остановить быстро, разбиваем sleep на мелкие части
                # или просто используем time.sleep. Для простоты используем time.sleep.
                # В более сложных системах лучше использовать QWaitCondition.

                start_wait = time.time()
                while (time.time() - start_wait) < self._interval and self._running:
                    time.sleep(0.1)

            except Exception as e:
                self.error.emit(str(e))
                break

        self.stopped.emit()

    @Slot()
    def stop_monitoring(self):
        """Устанавливает флаг остановки."""
        self._running = False

    @Slot(int)
    def set_interval(self, seconds):
        """Изменяет интервал обновления."""
        if seconds < 0.1:
            self._interval = 0.1
        else:
            self._interval = seconds

    def _get_metrics(self):
        """
        Генерирует или получает данные системы.
        Для замены на реальные данные раскомментируйте блок с psutil.
        """
        # --- ЭМУЛЯЦИЯ ДАННЫХ ---
        cpu_load = random.uniform(5, 90)  # %
        ram_used = random.uniform(4, self.SIMULATED_TOTAL_RAM_GB - 1)
        disk_used = random.uniform(100, self.SIMULATED_TOTAL_DISK_GB - 50)

        return {
            "cpu": cpu_load,
            "ram_used": ram_used,
            "ram_total": self.SIMULATED_TOTAL_RAM_GB,
            "disk_used": disk_used,
            "disk_total": self.SIMULATED_TOTAL_DISK_GB
        }

        # --- РЕАЛЬНЫЕ ДАННЫЕ (требуется psutil) ---
        # import psutil
        # cpu = psutil.cpu_percent(interval=None)
        # mem = psutil.virtual_memory()
        # disk = psutil.disk_usage('/')
        # return {
        #     "cpu": cpu,
        #     "ram_used": mem.used / (1024**3),
        #     "ram_total": mem.total / (1024**3),
        #     "disk_used": disk.used / (1024**3),
        #     "disk_total": disk.total / (1024**3)
        # }

class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Монитор ресурсов системы")
        self.resize(500, 300)

        # --- Настройка потока и воркера ---.
        self.thread = QThread()
        self.worker = ResourceWorker()
        self.worker.moveToThread(self.thread)

        # Подключение сигналов воркера к слотам окна.
        self.worker.metrics_updated.connect(self.update_ui)
        self.worker.stopped.connect(self.on_worker_stopped)
        self.worker.error.connect(self.on_worker_error)

        # Запуск потока при старте (но сам мониторинг еще не идет).
        self.thread.started.connect(self.worker.start_monitoring)

        # --- Инициализация UI ---.
        self.__initUi()

    def __initUi(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # 1. Панель управления.
        control_layout = QHBoxLayout()

        self.btn_start = QPushButton("Старт")
        self.btn_start.clicked.connect(self.start_monitoring)

        self.btn_stop = QPushButton("Стоп")
        self.btn_stop.clicked.connect(self.stop_monitoring)
        self.btn_stop.setEnabled(False)

        control_layout.addWidget(self.btn_start)
        control_layout.addWidget(self.btn_stop)

        # Интервал.
        control_layout.addWidget(QLabel("Интервал (сек):"))
        self.spin_interval = QSpinBox()
        self.spin_interval.setRange(1, 60)  # 1 секунда до 60
        self.spin_interval.setValue(1)
        self.spin_interval.valueChanged.connect(self.change_interval)
        control_layout.addWidget(self.spin_interval)

        control_layout.addStretch()
        main_layout.addLayout(control_layout)

        # 2. Таблица отображения.
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Ресурс", "Использовано", "Всего / %"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setRowCount(3)

        # Предзаполнение строк.
        self.table.setItem(0, 0, QTableWidgetItem("CPU"))
        self.table.setItem(1, 0, QTableWidgetItem("RAM (GB)"))
        self.table.setItem(2, 0, QTableWidgetItem("Disk (GB)"))

        # Делаем строки нередактируемыми.
        for row in range(3):
            for col in range(3):
                item = self.table.item(row, col)
                if not item:
                    self.table.setItem(row, col, QTableWidgetItem(""))
                self.table.item(row, col).setFlags(Qt.ItemFlag.ItemIsEnabled)

        main_layout.addWidget(self.table)

        # 3. Статус (время последнего обновления).
        self.lbl_status = QLabel("Статус: Ожидание")
        main_layout.addWidget(self.lbl_status)

    def start_monitoring(self):
        if not self.thread.isRunning():
            # Устанавливаем начальный интервал.
            self.worker.set_interval(self.spin_interval.value())
            self.thread.start()
        else:
            # Если поток запущен, но воркер остановлен, снова вызываем слот start.
            self.worker.start_monitoring()

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.spin_interval.setEnabled(True)
        self.lbl_status.setText("Статус: Мониторинг активен...")

    def stop_monitoring(self):
        self.worker.stop_monitoring()
        # Кнопки разблокируются в слоте on_worker_stopped.

    def change_interval(self, value):
        # Отправляем значение в воркер через сигнал.
        self.worker.set_interval(value)

    @Slot(dict)
    def update_ui(self, data):
        """Обновление таблицы данными из воркера."""
        # CPU
        self.table.item(0, 1).setText(f"{data['cpu']:.1f} %")
        self.table.item(0, 2).setText("-")

        # RAM
        self.table.item(1, 1).setText(f"{data['ram_used']:.2f}")
        self.table.item(1, 2).setText(f"{data['ram_total']:.2f} GB")

        # Disk
        self.table.item(2, 1).setText(f"{data['disk_used']:.2f}")
        self.table.item(2, 2).setText(f"{data['disk_total']:.2f} GB")

        # Время обновления
        current_time = time.strftime("%H:%M:%S")
        self.lbl_status.setText(f"Последнее обновление: {current_time}")

    @Slot()
    def on_worker_stopped(self):
        """Срабатывает, когда воркер завершил цикл."""
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Статус: Остановлено")

    @Slot(str)
    def on_worker_error(self, message):
        """Обработка ошибок из воркера."""
        QMessageBox.critical(self, "Ошибка", f"Произошла ошибка в потоке:\n{message}")
        self.stop_monitoring()

    def closeEvent(self, event):
        """Корректное завершение при закрытии окна."""
        if self.thread.isRunning():
            self.worker.stop_monitoring()
            # Ждем завершения потока (максимум 2 секунды).
            self.thread.quit()
            if not self.thread.wait(2000):
                self.thread.terminate()
                self.thread.wait()
        event.accept()

if __name__ == "__main__":
    app = QApplication()

    window = MainWindow()
    window.show()

    app.exec()
