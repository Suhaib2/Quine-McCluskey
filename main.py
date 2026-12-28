import subprocess
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from core.qm.qm import QM
from colorclass import Windows
import platform


class QMMinimizerApp(QWidget):
    def __init__(self):
        super().__init__()

        self.initUI()

    def initUI(self):

        self.minterms_label = QLabel('Введите минитермы:')
        self.minterms_input = QLineEdit()

        self.num_variables_label = QLabel('Введите количество переменных:')
        self.num_variables_input = QLineEdit()

        self.calculate_button = QPushButton('Выполнить расчет')
        self.calculate_button.clicked.connect(self.calculate)

        layout = QVBoxLayout()
        layout.addWidget(self.minterms_label)
        layout.addWidget(self.minterms_input)
        layout.addWidget(self.num_variables_label)
        layout.addWidget(self.num_variables_input)
        layout.addWidget(self.calculate_button)

        self.setLayout(layout)
        self.setWindowTitle('Минимизации Квайна–Мак-Класки')
        self.resize(600, 200)

    def calculate(self):
        minterms_input = self.minterms_input.text()
        dont_cares_input = []
        num_variables = self.num_variables_input.text()

        minterms = minterms_input.split() if minterms_input else []
        dont_cares = dont_cares_input.split() if dont_cares_input else []

        # Проверка минитермов
        if not minterms:
            self.show_error_message('Ошибка: Ожидались значения минитермов')
            return

        for mt in minterms:
            if (mt and not self.represents_int(mt)) or ((mt and self.represents_int(mt)) and int(mt) < 0):
                self.show_error_message('Ошибка: Ожидались целочисленные значения для минитермов')
                return

        # Проверка don't cares
        if dont_cares:
            for dc in dont_cares:
                if (dc and not self.represents_int(dc)) or ((dc and self.represents_int(dc)) and int(dc) < 0):
                    self.show_error_message('Ошибка')
                    return
                if dc in minterms:
                    self.show_error_message('Ошибка')
                    return

        # Проверка количества переменных
        if not self.represents_int(num_variables) or int(num_variables) <= 0:
            self.show_error_message('Ошибка: Ожидалось положительное целочисленное значение для количества переменных')
            return

        # Создаем имена переменных
        variables = [f'x{i}' for i in range(1, int(num_variables) + 1)]

        # Создаем объект QM и минимизируем
        flag = True
        qm = QM(minterms, dont_cares, variables)
        try:
            sols = qm.minimize()
        except ValueError:
            self.show_error_message('Количество переменных должно соответствовать минитермоном')
            flag = False

        # Выводим значения и их двоичное представление
        binary_values = {int(mt): format(int(mt), '04b') for mt in minterms}

        # Save the result to a file
        if flag:
            with open('out_file.txt', 'w', encoding='utf-8') as file:
                for value, binary_representation in binary_values.items():
                    file.write(f"{value} - {binary_representation}\n")
                file.write(qm.procedure)

            # Open the file in the default text editor
            self.open_text_editor('out_file.txt')

    def represents_int(self, s):
        # Проверяем, может ли строка s быть преобразована в целое число
        try:
            int(s)
            return True
        except ValueError:
            return False

    def show_error_message(self, message):
        # Выводим сообщение об ошибке с использованием QMessageBox
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText(message)
        msg.setWindowTitle("Ошибка")
        msg.exec_()

    def open_text_editor(self, filepath):
        # Определение операционной системы
        system_platform = platform.system()

        # Открываем файл в текстовом редакторе в зависимости от операционной системы
        try:
            if system_platform == 'Windows':
                subprocess.run(['notepad.exe', filepath], check=True)
            elif system_platform == 'Darwin':  # macOS
                subprocess.run(['open', '-a', 'TextEdit', filepath], check=True)
            else:
                print(f"Не понятная платформа: {system_platform}")
        except Exception as e:
            print(f"Ошибка при открытии текстового редактора: {e}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    qm_app = QMMinimizerApp()
    qm_app.show()
    sys.exit(app.exec_())
