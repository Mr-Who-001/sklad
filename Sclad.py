import sqlite3
import sys
from pathlib import Path

from PyQt5 import QtGui
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QApplication, QDateEdit, QDesktopWidget, QFileDialog, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
    QAbstractItemView, QWidget,
)

from database import Warehouse, WarehouseError

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else BASE_DIR
ICON_PATH = str(BASE_DIR / 'ico.png')
WINDOW_STYLE = (
    'QMainWindow, QWidget {background-color: white;} '
    'QLabel {color:#666666} '
    'QPushButton {background-color: #00a3e8; color: white; border: none; border-radius: 15px;} '
    'QPushButton:hover {background-color: #30b7f0;}'
)


def warehouse():
    return QApplication.instance().warehouse


def show_result(label, action, success):
    try:
        action()
    except (WarehouseError, OSError, sqlite3.Error) as exc:
        label.setText(str(exc))
    else:
        label.setText(success)


def navigate(previous, next_window):
    QApplication.instance().current_window = next_window
    next_window.show()
    previous.close()
    previous.deleteLater()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setWindowTitle('Меню')
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.name = QLabel('Склад', self)
        self.name.resize(145, 50)
        self.name.move(230, 20)
        self.name.setFont(QtGui.QFont("Times", 32, QtGui.QFont.Bold))

        self.bt1 = QPushButton('Привоз товара', self)
        self.bt1.setGeometry(185, 120, 230, 40)
        self.bt1.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt1.clicked.connect(self.open_receive)
        self.bt2 = QPushButton('Отвоз товара', self)
        self.bt2.setGeometry(185, 180, 230, 40)
        self.bt2.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt2.clicked.connect(self.transportation)
        self.bt4 = QPushButton('Таблица', self)
        self.bt4.setGeometry(185, 240, 230, 40)
        self.bt4.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt4.clicked.connect(self.table)
        self.bt5 = QPushButton('Добавить товар', self)
        self.bt5.setGeometry(185, 300, 230, 40)
        self.bt5.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt5.clicked.connect(self.append)
        self.bt6 = QPushButton('Удалить товар', self)
        self.bt6.setGeometry(185, 360, 230, 40)
        self.bt6.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt6.clicked.connect(self.delete)
        self.bt7 = QPushButton('Изменения в товаре', self)
        self.bt7.setGeometry(185, 420, 230, 40)
        self.bt7.setFont(QtGui.QFont("Times", 14, QtGui.QFont.Bold))
        self.bt7.clicked.connect(self.changes)

    def append(self):
        navigate(self, AddProductWindow())

    def delete(self):
        navigate(self, DeleteProductWindow())

    def changes(self):
        navigate(self, EditMenuWindow())

    def open_receive(self):
        navigate(self, ReceiveStockWindow())

    def transportation(self):
        navigate(self, DispatchStockWindow())

    def table(self):
        try:
            window = InventoryWindow()
        except sqlite3.Error as exc:
            QMessageBox.warning(self, 'Ошибка базы данных', str(exc))
            return
        navigate(self, window)


class AddProductWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setWindowTitle('Добавление')
        self.setFixedSize(600, 500)
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.pn = QLabel('Имя товара', self)
        self.pn.setGeometry(70, 0, 150, 40)
        self.pn.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.l1 = QLineEdit(self)
        self.l1.setGeometry(70, 40, 120, 30)
        self.qof = QLabel('Кол-во товара', self)
        self.qof.setGeometry(220, 0, 160, 40)
        self.qof.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.l2 = QLineEdit(self)
        self.l2.setGeometry(210, 40, 150, 30)
        self.ppu = QLabel('Цена за единицу', self)
        self.ppu.setGeometry(380, 0, 150, 40)
        self.ppu.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.l3 = QLineEdit(self)
        self.l3.setGeometry(380, 40, 150, 30)

        self.prim = QLabel('Выберите фотографию товара (необязательно).', self)
        self.prim.setGeometry(20, 80, 560, 60)
        self.prim.setWordWrap(True)
        self.prim.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

        self.pf = QLabel('Фото продукта', self)
        self.pf.setGeometry(237, 150, 150, 40)
        self.pf.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.l4 = QLineEdit(self)
        self.l4.setGeometry(100, 190, 300, 30)
        self.photo_button = QPushButton('Обзор', self)
        self.photo_button.setGeometry(415, 190, 90, 30)
        self.photo_button.clicked.connect(self.choose_photo)

        self.btap = QPushButton('Добавить', self)
        self.btap.setGeometry(225, 250, 150, 30)
        self.btap.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.btap.clicked.connect(self.submit_add)

        self.result = QLabel(self)
        self.result.setGeometry(20, 300, 560, 50)
        self.result.setAlignment(Qt.AlignCenter)
        self.result.setWordWrap(True)
        self.result.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

    def choose_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Выбрать фотографию', '', 'Изображения (*.png *.jpg *.jpeg *.bmp)')
        if path:
            self.l4.setText(path)

    def submit_add(self):
        def action():
            photo = None
            if self.l4.text().strip():
                path = Path(self.l4.text().strip())
                if not path.is_absolute():
                    path = BASE_DIR / 'img' / path
                if path.stat().st_size > 10 * 1024 * 1024:
                    raise WarehouseError('Размер фотографии не должен превышать 10 МБ')
                if QtGui.QImage(str(path)).isNull():
                    raise WarehouseError('Не удалось прочитать изображение')
                photo = path.read_bytes()
            warehouse().add_product(self.l1.text(), self.l2.text(), self.l3.text(), photo)
        show_result(self.result, action, 'Товар успешно добавлен')

    def go_back(self):
        navigate(self, MainWindow())


class DeleteProductWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.setWindowTitle('Удаление')
        self.t1 = QLabel('Введите в строку id товара или его название', self)
        self.t1.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.t1.move(130, 155)
        self.vod = QLineEdit(self)
        self.vod.setGeometry(225, 195, 150, 30)
        self.bt = QPushButton('Удалить', self)
        self.bt.setGeometry(225, 245, 150, 30)
        self.bt.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt.clicked.connect(self.submit_delete)

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

        self.itog = QLabel(self)
        self.itog.setGeometry(0, 295, 600, 30)
        self.itog.setAlignment(Qt.AlignCenter)
        self.itog.setWordWrap(True)
        self.itog.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

    def go_back(self):
        navigate(self, MainWindow())

    def submit_delete(self):
        show_result(self.itog, lambda: warehouse().delete_product(self.vod.text()),
                    'Удаление успешно выполнено')


class EditMenuWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowTitle('Изменения в товаре')
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.bt1 = QPushButton('Изменить имя товара', self)
        self.bt1.setGeometry(200, 195, 200, 40)
        self.bt1.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt1.clicked.connect(lambda: self.open_edit('1'))
        self.bt2 = QPushButton('Изменить цену товара', self)
        self.bt2.setGeometry(200, 265, 200, 40)
        self.bt2.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt2.clicked.connect(lambda: self.open_edit('2'))

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

    def open_edit(self, t):
        navigate(self, EditProductWindow(t))

    def go_back(self):
        navigate(self, MainWindow())


class EditProductWindow(QWidget):
    def __init__(self, t):
        super().__init__()
        self.j = t

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowTitle('Изменения')
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.t = QLabel('Введите в строку id товара или его название', self)
        self.t.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.t.setGeometry(0, 150, 600, 20)
        self.t.setAlignment(Qt.AlignCenter)
        self.vod = QLineEdit(self)
        self.vod.setGeometry(225, 200, 150, 30)
        self.t1 = QLabel(self)
        self.t1.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.t1.setGeometry(0, 250, 600, 20)
        self.t1.setAlignment(Qt.AlignCenter)
        if self.j == '1':
            self.t1.setText('Введите новое название')
        else:
            self.t1.setText('Введите новую цену')
        self.vod1 = QLineEdit(self)
        self.vod1.setGeometry(225, 300, 150, 30)
        self.bt = QPushButton('Готово', self)
        self.bt.setGeometry(225, 350, 150, 40)
        self.bt.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt.clicked.connect(self.submit_edit)

        self.rez = QLabel(self)
        self.rez.setGeometry(20, 395, 560, 50)
        self.rez.setAlignment(Qt.AlignCenter)
        self.rez.setWordWrap(True)
        self.rez.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

    def submit_edit(self):
        if self.j == '1':
            show_result(self.rez, lambda: warehouse().rename_product(self.vod.text(), self.vod1.text()),
                        'Название успешно изменено')
        else:
            show_result(self.rez, lambda: warehouse().change_price(self.vod.text(), self.vod1.text()),
                        'Цена успешно изменена')

    def go_back(self):
        navigate(self, EditMenuWindow())


class ReceiveStockWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.setWindowTitle('Приход товара')
        self.l1 = QLabel('Введите дату', self)
        self.l1.setGeometry(120, 207, 150, 30)
        self.l1.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.d = QDateEdit(self)
        self.d.setDate(QDate.currentDate())
        self.d.setCalendarPopup(True)
        self.d.setDisplayFormat('dd.MM.yyyy')
        self.d.setGeometry(120, 237, 120, 20)
        self.l2 = QLabel('Введите id товара(название)', self)
        self.l2.setGeometry(190, 112, 270, 40)
        self.l2.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.vod = QLineEdit(self)
        self.vod.setGeometry(240, 152, 150, 30)
        self.l3 = QLabel('Кол-во прибывшего товара', self)
        self.l3.setGeometry(260, 207, 270, 30)
        self.l3.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.vod1 = QLineEdit(self)
        self.vod1.setGeometry(300, 237, 150, 25)
        self.bt = QPushButton('Фиксация привоза', self)
        self.bt.setGeometry(215, 297, 170, 40)
        self.bt.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt.clicked.connect(self.submit_movement)

        self.rez = QLabel(self)
        self.rez.setGeometry(0, 350, 600, 40)
        self.rez.setAlignment(Qt.AlignCenter)
        self.rez.setWordWrap(True)
        self.rez.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

    def submit_movement(self):
        show_result(self.rez, lambda: warehouse().move_stock(
            self.vod.text(), self.vod1.text(), self.d.date().toString(Qt.ISODate), True),
            'Количество товара успешно увеличено')

    def go_back(self):
        navigate(self, MainWindow())


class DispatchStockWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.setWindowTitle('Расход товара')
        self.l1 = QLabel('Введите дату', self)
        self.l1.setGeometry(120, 207, 150, 30)
        self.l1.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.d = QDateEdit(self)
        self.d.setDate(QDate.currentDate())
        self.d.setCalendarPopup(True)
        self.d.setDisplayFormat('dd.MM.yyyy')
        self.d.setGeometry(120, 237, 120, 20)
        self.l2 = QLabel('Введите id товара(название)', self)
        self.l2.setGeometry(190, 112, 270, 40)
        self.l2.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.vod = QLineEdit(self)
        self.vod.setGeometry(240, 152, 150, 30)
        self.l3 = QLabel('Кол-во убывшего товара', self)
        self.l3.setGeometry(260, 207, 270, 30)
        self.l3.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.vod1 = QLineEdit(self)
        self.vod1.setGeometry(300, 237, 150, 25)
        self.bt = QPushButton('Фиксация отвоза', self)
        self.bt.setGeometry(215, 297, 170, 40)
        self.bt.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt.clicked.connect(self.submit_movement)

        self.rez = QLabel(self)
        self.rez.setGeometry(0, 350, 600, 40)
        self.rez.setAlignment(Qt.AlignCenter)
        self.rez.setWordWrap(True)
        self.rez.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))

        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

    def submit_movement(self):
        show_result(self.rez, lambda: warehouse().move_stock(
            self.vod.text(), self.vod1.text(), self.d.date().toString(Qt.ISODate), False),
            'Количество товара успешно уменьшено')

    def go_back(self):
        navigate(self, MainWindow())


class InventoryWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(WINDOW_STYLE)
        self.setGeometry(400, 400, 600, 500)
        self.setFixedSize(600, 500)
        qtRectangle = self.frameGeometry()
        centerPoint = QDesktopWidget().availableGeometry().center()
        qtRectangle.moveCenter(centerPoint)
        self.move(qtRectangle.topLeft())
        self.setWindowIcon(QtGui.QIcon(ICON_PATH))
        self.setWindowTitle('Таблица')

        products = warehouse().products()
        table = QTableWidget(self)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.resize(560, 420)
        table.move(20, 10)
        table.setColumnCount(5)
        table.setRowCount(len(products))
        table.setHorizontalHeaderLabels(["id", "Название товара", "Количество товара", 'Цена', 'Итоговая стоимость'])
        t = 0
        for i in products:
            table.setItem(t, 0, QTableWidgetItem(str(i[0])))
            table.setItem(t, 1, QTableWidgetItem(str(i[1])))
            table.setItem(t, 2, QTableWidgetItem(str(i[2])))
            table.setItem(t, 3, QTableWidgetItem(str(i[3])))
            table.setItem(t, 4, QTableWidgetItem(str(int(i[2]) * int(i[3]))))
            t += 1

        table.resizeColumnsToContents()
        self.back = QPushButton('Назад', self)
        self.back.setGeometry(480, 450, 100, 30)
        self.back.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.back.clicked.connect(self.go_back)

        self.bt_ot = QPushButton('Создать отчёт', self)
        self.bt_ot.setGeometry(20, 450, 150, 30)
        self.bt_ot.setFont(QtGui.QFont("Times", 12, QtGui.QFont.Bold))
        self.bt_ot.clicked.connect(self.report)

    def go_back(self):
        navigate(self, MainWindow())

    def report(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Сохранить отчёт', str(DATA_DIR / 'Отчёт.csv'), 'CSV (*.csv)')
        if not path:
            return
        if not path.lower().endswith('.csv'):
            path += '.csv'
        try:
            warehouse().export_report(path)
        except (OSError, sqlite3.Error) as exc:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось сохранить отчёт: {exc}')
        else:
            QMessageBox.information(self, 'Отчёт', 'Отчёт успешно сохранён')


def main():
    app = QApplication(sys.argv)
    try:
        app.warehouse = Warehouse(DATA_DIR / 'sclad.db')
    except (OSError, sqlite3.Error) as exc:
        QMessageBox.critical(None, 'Ошибка базы данных', str(exc))
        sys.exit(1)
    app.current_window = MainWindow()
    app.current_window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
