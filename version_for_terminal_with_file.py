from core.qm.qm import QM
from colorclass import Windows
import sys

# Включаем цвета в терминале для Windows (пока не работает)
if sys.platform == "win32":
    Windows.enable(auto_colors=True)


# Функция для проверки, можно ли преобразовать строку в целое число
def representsInt(s):
    # Проверяем, может ли строка s быть преобразована в целое число
    try:
        int(s)
        return True
    except ValueError:
        return False


# Получаем данные от пользователя для minterms, don't cares и show_steps
minterms_input = input("Введите minterms: ")
dont_cares_input = []
num_variables = input("Введите количество переменных: ")
# show_steps_input = input("Показать шаги? (да/нет): ").lower()

# Разбираем введенные данные
minterms = minterms_input.split() if minterms_input else []
dont_cares = dont_cares_input.split() if dont_cares_input else []

# Проверяем введенные данные на валидность

# Проверка minterms
if not minterms:
    sys.exit('Ошибка: Ожидались значения minterms')

for mt in minterms:
    if (mt and not representsInt(mt)) or ((mt and representsInt(mt)) and int(mt) < 0):
        sys.exit('Ошибка: Ожидались целочисленные значения для minterms')

# Проверка don't cares
if dont_cares:
    for dc in dont_cares:
        if (dc and not representsInt(dc)) or ((dc and representsInt(dc)) and int(dc) < 0):
            sys.exit('Ошибка: Ожидались целочисленные значения для don\'t cares')
        if dc in minterms:
            sys.exit('Ошибка: Терм не может быть и minterm, и don\'t care одновременно')

# Проверка количества переменных
if not representsInt(num_variables) or int(num_variables) <= 0:
    sys.exit('Ошибка: Ожидалось положительное целочисленное значение для количества переменных')

# Создаем имена переменных
variables = [f'x{i}' for i in range(1, int(num_variables) + 1)]

# Создаем объект QM и минимизируем
flag = True
qm = QM(minterms, dont_cares, variables)
try:
    sols = qm.minimize()
except ValueError:
    with open('out_file.txt', 'w', encoding='utf-8') as file:
        file.write('Not enough characters provided in chars list!')
    flag = False

# Выводим результат
# if show_steps_input == 'да':
#     print(qm.procedure)
# else:
#     print('Решение')
#     print(sols[0])
#
#     if len(sols) > 1:
#         for i in range(1, len(sols)):
#             print(sols[i])

# bbb = [bin(int(i))[2:].rstrip() for i in minterms]
# for i, j in list(zip(minterms, bbb)):
#     print(i, '-', j)

if flag:
    with open('out_file.txt', 'w', encoding='utf-8') as file:
        file.write(qm.procedure)

# print(qm.procedure)
