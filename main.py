import sys
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt


class SalaryCalculator(QWidget):
    def __init__(self):
        super().__init__()
        # Константы
        self.MROT = 15279  # МРОТ
        self.SALARY = 28000  # Оклад
        self.EMPLOYEE_DEDUCTION = 500  # Вычет на работника
        self.DEPENDENT_DEDUCTION = 1200  # Вычет на иждивенца
        self.NDFL_RATE = 13  # Процент НДФЛ
        self.UNION_RATE = 1  # Процент профсоюзного взноса

        # Тарифные коэффициенты
        self.tariff_coefficients = {
            '1': 1.00,
            '2': 1.30,
            '3': 1.55,
            '4': 1.85
        }

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Расчет расходной части заработной платы')
        self.setGeometry(100, 100, 500, 500)

        main_layout = QVBoxLayout()

        # Заголовок
        title = QLabel("Расчет расходной части заработной платы")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 14px; font-weight: bold; margin: 10px;")
        main_layout.addWidget(title)

        # Поля ввода
        grid_layout = QGridLayout()
        grid_layout.setSpacing(10)

        # Количество иждивенцев
        grid_layout.addWidget(QLabel("Количество иждивенцев (1-10):"), 0, 0)
        self.dependents_spin = QSpinBox()
        self.dependents_spin.setRange(1, 10)
        self.dependents_spin.setValue(1)
        grid_layout.addWidget(self.dependents_spin, 0, 1)

        # Вычет на работника (только для отображения)
        grid_layout.addWidget(QLabel("Вычет на работника, руб.:"), 1, 0)
        self.employee_deduction_label = QLabel(f"{self.EMPLOYEE_DEDUCTION}")
        self.employee_deduction_label.setStyleSheet("background-color: #f0f0f0; padding: 5px;")
        grid_layout.addWidget(self.employee_deduction_label, 1, 1)

        # Вычет на иждивенца (только для отображения)
        grid_layout.addWidget(QLabel("Вычет на 1 иждивенца, руб.:"), 2, 0)
        self.dependent_deduction_label = QLabel(f"{self.DEPENDENT_DEDUCTION}")
        self.dependent_deduction_label.setStyleSheet("background-color: #f0f0f0; padding: 5px;")
        grid_layout.addWidget(self.dependent_deduction_label, 2, 1)

        # Тарифный разряд
        grid_layout.addWidget(QLabel("Тарифный разряд:"), 3, 0)
        self.tariff_combo = QComboBox()
        self.tariff_combo.addItems(['1', '2', '3', '4'])
        grid_layout.addWidget(self.tariff_combo, 3, 1)

        # Членство в профсоюзе
        grid_layout.addWidget(QLabel("Членство в профсоюзе:"), 4, 0)
        self.union_combo = QComboBox()
        self.union_combo.addItems(['да', 'нет'])
        grid_layout.addWidget(self.union_combo, 4, 1)

        main_layout.addLayout(grid_layout)

        # Кнопки расчетов
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(5)

        self.ndfl_btn = QPushButton("Рассчитать НДФЛ")
        self.ndfl_btn.clicked.connect(self.calculate_ndfl)
        self.ndfl_btn.setStyleSheet("background-color: #3498db; color: white; padding: 8px;")
        buttons_layout.addWidget(self.ndfl_btn)

        self.union_btn = QPushButton("Рассчитать профсоюзный взнос")
        self.union_btn.clicked.connect(self.calculate_union_fee)
        self.union_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 8px;")
        buttons_layout.addWidget(self.union_btn)

        self.total_btn = QPushButton("Рассчитать итого удержано")
        self.total_btn.clicked.connect(self.calculate_total)
        self.total_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px;")
        buttons_layout.addWidget(self.total_btn)

        self.chart_btn = QPushButton("Показать гистограмму")
        self.chart_btn.clicked.connect(self.show_chart)
        self.chart_btn.setStyleSheet("background-color: #9b59b6; color: white; padding: 8px;")
        buttons_layout.addWidget(self.chart_btn)

        main_layout.addLayout(buttons_layout)

        # Результаты
        results_group = QGroupBox("Результаты расчетов")
        results_layout = QGridLayout()

        # НДФЛ
        results_layout.addWidget(QLabel("НДФЛ, руб.:"), 0, 0)
        self.ndfl_result = QLineEdit()
        self.ndfl_result.setReadOnly(True)
        results_layout.addWidget(self.ndfl_result, 0, 1)

        # Профсоюзный взнос
        results_layout.addWidget(QLabel("Профсоюзный взнос, руб.:"), 1, 0)
        self.union_result = QLineEdit()
        self.union_result.setReadOnly(True)
        results_layout.addWidget(self.union_result, 1, 1)

        # Итого удержано
        results_layout.addWidget(QLabel("Итого удержано, руб.:"), 2, 0)
        self.total_result = QLineEdit()
        self.total_result.setReadOnly(True)
        self.total_result.setStyleSheet("font-weight: bold; color: #c0392b;")
        results_layout.addWidget(self.total_result, 2, 1)

        # Зарплата к выплате
        results_layout.addWidget(QLabel("Зарплата к выплате, руб.:"), 3, 0)
        self.net_salary_result = QLineEdit()
        self.net_salary_result.setReadOnly(True)
        self.net_salary_result.setStyleSheet("font-weight: bold; color: #27ae60;")
        results_layout.addWidget(self.net_salary_result, 3, 1)

        results_group.setLayout(results_layout)
        main_layout.addWidget(results_group)

        # Кнопка очистки
        self.clear_btn = QPushButton("Очистить все")
        self.clear_btn.clicked.connect(self.clear_all)
        self.clear_btn.setStyleSheet("background-color: #95a5a6; color: white; padding: 8px;")
        main_layout.addWidget(self.clear_btn)

        self.setLayout(main_layout)

    def calculate_ndfl(self):
        """Расчет НДФЛ"""
        try:
            dependents = self.dependents_spin.value()

            # Вычисляем налогооблагаемую базу
            tax_base = self.SALARY - self.EMPLOYEE_DEDUCTION - (dependents * self.DEPENDENT_DEDUCTION)

            # Если база отрицательная, налог = 0
            tax_base = max(tax_base, 0)

            # Рассчитываем НДФЛ
            ndfl = (tax_base * self.NDFL_RATE) / 100
            ndfl = round(ndfl, 2)

            self.ndfl_result.setText(f"{ndfl:.2f}")

            # Сохраняем для графика
            self.calculated_ndfl = ndfl

            # Рассчитываем зарплату с учетом тарифного коэффициента
            tariff = self.tariff_coefficients.get(self.tariff_combo.currentText(), 1.0)
            adjusted_salary = self.SALARY * tariff

            # Обновляем зарплату к выплате
            net_salary = adjusted_salary - ndfl

            # Вычитаем профсоюзный взнос если есть
            if self.union_result.text():
                union_fee = float(self.union_result.text())
                net_salary -= union_fee

            self.net_salary_result.setText(f"{net_salary:.2f}")

        except Exception as e:
            self.ndfl_result.setText("Ошибка")

    def calculate_union_fee(self):
        """Расчет профсоюзного взноса"""
        try:
            if self.union_combo.currentText() == 'да':
                union_fee = (self.SALARY * self.UNION_RATE) / 100
                union_fee = round(union_fee, 2)
                self.union_result.setText(f"{union_fee:.2f}")
            else:
                self.union_result.setText("0.00")

            # Сохраняем для графика
            self.calculated_union_fee = float(self.union_result.text())

            # Обновляем итого удержано
            if self.ndfl_result.text() and self.union_result.text():
                ndfl = float(self.ndfl_result.text())
                union_fee = float(self.union_result.text())
                total = ndfl + union_fee
                self.total_result.setText(f"{total:.2f}")

            # Обновляем зарплату к выплате
            if self.ndfl_result.text():
                tariff = self.tariff_coefficients.get(self.tariff_combo.currentText(), 1.0)
                adjusted_salary = self.SALARY * tariff
                ndfl = float(self.ndfl_result.text())
                union_fee = float(self.union_result.text())
                net_salary = adjusted_salary - ndfl - union_fee
                self.net_salary_result.setText(f"{net_salary:.2f}")

        except Exception as e:
            self.union_result.setText("Ошибка")

    def calculate_total(self):
        """Расчет итого удержано"""
        try:
            ndfl_text = self.ndfl_result.text()
            union_text = self.union_result.text()

            if ndfl_text and union_text:
                ndfl = float(ndfl_text)
                union_fee = float(union_text)
                total = ndfl + union_fee
                self.total_result.setText(f"{total:.2f}")

                # Обновляем зарплату к выплате
                tariff = self.tariff_coefficients.get(self.tariff_combo.currentText(), 1.0)
                adjusted_salary = self.SALARY * tariff
                net_salary = adjusted_salary - total
                self.net_salary_result.setText(f"{net_salary:.2f}")
        except:
            self.total_result.setText("Ошибка")

    def show_chart(self):
        """Показ гистограммы НДФЛ и профсоюзного взноса"""
        try:
            ndfl = float(self.ndfl_result.text()) if self.ndfl_result.text() else 0
            union_fee = float(self.union_result.text()) if self.union_result.text() else 0

            # Создаем график
            fig, ax = plt.subplots(figsize=(8, 6))

            categories = ['НДФЛ', 'Профсоюзный взнос']
            values = [ndfl, union_fee]
            colors = ['#3498db', '#2ecc71']

            bars = ax.bar(categories, values, color=colors, alpha=0.8)

            # Добавляем подписи значений
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2, height + 10,
                        f'{value:.2f} руб.', ha='center', va='bottom', fontweight='bold')

            ax.set_ylabel('Сумма, руб.')
            ax.set_title('Гистограмма удержаний из заработной платы')

            # Добавляем информацию о зарплате
            tariff = self.tariff_coefficients.get(self.tariff_combo.currentText(), 1.0)
            adjusted_salary = self.SALARY * tariff
            total_deductions = ndfl + union_fee
            net_salary = adjusted_salary - total_deductions

            info_text = (f"Оклад: {self.SALARY:.2f} руб.\n"
                         f"Тарифный коэффициент: {tariff}\n"
                         f"Зарплата с коэффициентом: {adjusted_salary:.2f} руб.\n"
                         f"Всего удержано: {total_deductions:.2f} руб.\n"
                         f"Зарплата к выплате: {net_salary:.2f} руб.")

            ax.text(0.02, 0.98, info_text, transform=ax.transAxes,
                    verticalalignment='top', fontsize=9,
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

            plt.tight_layout()
            plt.show()

        except Exception as e:
            print(f"Ошибка при построении графика: {e}")

    def clear_all(self):
        """Очистка всех полей"""
        self.dependents_spin.setValue(1)
        self.tariff_combo.setCurrentIndex(0)
        self.union_combo.setCurrentIndex(0)
        self.ndfl_result.clear()
        self.union_result.clear()
        self.total_result.clear()
        self.net_salary_result.clear()


def main():
    app = QApplication(sys.argv)
    window = SalaryCalculator()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()