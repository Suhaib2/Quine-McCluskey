# TODO
import sys
from colorclass import Color, Windows
from core.qm.petrick import multiply, remove_dups, multiply_all, reduce_expr, min_len_terms, count_literals, \
    fewest_literals
from terminaltables import AsciiTable
import string
import random


class QM:
    def __init__(self, minterms, dcares=[], chars=[]):

        # используется, чтобы дать пользователю возможность распечатать шаги решения
        self.procedure = ""

        # убедитесь, что элементы в минтермах целые числа
        minterms = [int(x) for x in minterms]

        if dcares:
            dcares = [int(x) for x in dcares]

        # получить количество битов для представления каждого двоичного файла
        self.nbits = len(bin(max(minterms + dcares))[2:])

        # convert minterms to binary
        self.minterms = self.to_binary(minterms)

        if dcares:
            self.dont_cares = self.to_binary(dcares)

        else:
            self.dont_cares = []

        # содержит все основные импликанты на основе минтермов
        self.prime_implicants = []

        # хранит все минтермы
        self.combined = []

        # содержит все основные импликанты на основе минтермов
        self.essential_prime_implicants = []

        # Таблица охвата, используемая для определения основных основных импликантов
        self.coverage_table = {}

        # for example a,b,c
        # cортировока символы
        self.chars = sorted(chars)

    def to_binary(self, minterms=[], nbits=0):
        """Преобразует каждый элемент в минтермсах в его двоичное представление."""

        if nbits:
            mx = nbits
        else:
            mx = self.nbits

        bminterms = []
        for minterm in minterms:
            bstr = bin(minterm)[2:]
            bstr = (mx - len(bstr)) * '0' + bstr
            bminterms.append(bstr)

        return bminterms

    def combine(self, min1, min2):
        """Объединяет два минтерма, если они отличаются ровно на одну позицию."""

        if len(min1) != len(min2):
            raise ValueError("Оба термина различаются по длине")
        # получить позиции, в которых две строки различаются
        pos = [i for i in range(len(min1)) if min1[i] != min2[i]]

        # если два термина отличаются ровно на 1 позицию, вернуть новую строку с подчеркиванием
        # в позициях, которыми они отличаются
        if len(pos) == 1:
            i = pos[0]  # i - индекс позиции одинарной разности
            return min1[:i] + '-' + min1[i + 1:]

        # ничего не возвращается, если оба не могут быть объединены.

    def combine_groups(self, group1=[], group2=[]):
        """Объединяет минтермы в две группы минтермов."""

        # содержит результат комбинации двух групп
        result = []

        # prime_implicants+=group1 + group2
        for mt1 in group1:
            has_combined = False
            for mt2 in group2:
                offspring = self.combine(mt1, mt2)

                if offspring:
                    has_combined = True

                    self.combined.append(mt1)
                    self.combined.append(mt2)

                    # предотвратить дублирование результатов
                    if offspring not in result:
                        result.append(offspring)

        return result

    def combine_generation(self, generation=[]):
        """Объединяет группы"""

        new_gen = []

        for i in range(len(generation) - 1):
            new_group = self.combine_groups(generation[i], generation[i + 1])

            # группа не может быть результатом комбинации, т. е. никакие минтермы не объединяются
            if new_group:
                new_gen.append(new_group)

        return new_gen

    def group_minterms(self, mts=[]):
        """Группирует элементы в минтермах по количеству единиц в их двоичном представлении."""

        mts.sort()
        grps = []

        # максимально возможное количество групп
        num_groups = len(mts[0])

        ##########################for printing to the console##################################
        table_data = [
            ['Группа', 'Минтермы (десятичный)', 'Минтермы (двоичный)']
        ]
        table = AsciiTable(table_data)
        table.inner_row_border = True

        self.procedure += '\nШаг 1. Группировка минитермов\n'
        #########################################################################################

        for i in range(num_groups + 1):
            grp = [x for x in mts if x.count('1') == i]

            if grp:
                grps.append(grp)

        for i in range(len(grps)):
            ##################################for printing to the console###############################
            num_ones = grps[i][0].count('1')
            grp = grps[i]
            table_data.append([num_ones, str(int(grp[0], 2)), grp[0]])

            for j in range(1, len(grp)):
                table.table_data[i + 1][1] += "\n" + str(int(grp[j], 2))
                table.table_data[i + 1][2] += "\n" + grp[j]

        self.procedure += str(table.table)
        ###########################################################################################

        return grps

    def pis(self):
        """Вычисляет основные импликанты на основе минтермов"""
        mts = self.minterms + self.dont_cares
        new_gen = self.group_minterms(mts)

        all_gens = [new_gen]

        while new_gen:
            for group in new_gen:
                for term in group:
                    # сначала рассмотрим все минтермы в группе как потенциальные основные импликанты
                    self.prime_implicants.append(term)

            new_gen = self.combine_generation(new_gen)

            if new_gen:
                all_gens.append(new_gen)

        # filter self.prime импликанты, чтобы содержать только те термины, которые не удалось объединить, т.е. фактические простые импликанты
        self.prime_implicants = [pi for pi in self.prime_implicants if pi not in self.combined]

        # содержит данные таблицы, которые будут сохранены
        table_data = [
            []
        ]

        # добавить заголовок для каждого этапа
        for gen in all_gens:
            i = all_gens.index(gen)

            table_data[0].append('Этап ' + str(i))

        # добавить фактические данные для каждого этапа
        for gen in all_gens:
            i = all_gens.index(gen)
            for grp in gen:
                # добавлять строки только для первого этапа
                j = gen.index(grp)

                if i == 0:
                    temp = ["" for x in table_data[0]]
                    table_data.append(temp)

                # Для последующих этапов добавляют данные в соответствующие места
                for mt in grp:
                    table_data[j + 1][i] += str(mt) + "  "

                    # Добавьте галочку в сторону всех терминов, которые объединили
                    if mt in self.combined:
                        table_data[j + 1][i] += '*'
                    # Добавить звезду в сторону всех основных имплантатов
                    else:
                        table_data[j + 1][i] += u'\u2713'

                    table_data[j + 1][i] += "\n"

        table = AsciiTable(table_data)
        table.inner_row_border = True

        self.procedure += '\n\nШаг 2: Объединение минитеров\n'
        # Добавить таблицу с шагами, которые будут добавлены в процесс
        self.procedure += table.table

        self.procedure += '\n\nОсновные импликанты \n ----------------\n'
        # печать импликантов
        for pi in self.prime_implicants:
            ch = ' (' + self.to_char(pi, self.chars) + ') ' if self.chars else ''
            self.procedure += ('  ' + pi + ch + '\n')

        return self.prime_implicants

    def can_cover(self, pi, minterm):
        """Проверяет, может ли основной импликант (PI) может покрыть минитерм"""

        # Извлеките импликант который содержит тире
        pos = [i for i in range(len(pi)) if pi[i] == '-']

        for i in range(len(pi)):
            if i not in pos and pi[i] != minterm[i]:
                return False

        return True

    def primary_epis(self):
        """Вычисляет основные существенные импликанты на основе минитермов"""
        # Для каждого минитерма определяются все основные импликанты и покрывает их
        for minterm in self.minterms:
            self.coverage_table[minterm] = []
            for pi in self.prime_implicants:
                if self.can_cover(pi, minterm):
                    self.coverage_table[minterm].append(pi)

        # Нахождение основных импликант, которые являются единственными, покрывающими любые минитермы
        # Для печати таблицы покрытия

        ####################################for printing to terminal#####################################
        table_data = [[''] + [x for x in self.minterms]]

        for pi in self.prime_implicants:
            table_data.append([pi] + ['' for x in self.minterms])

            for mt in self.minterms:
                if pi in self.coverage_table[mt]:
                    table_data[self.prime_implicants.index(pi) + 1][self.minterms.index(mt) + 1] = 'X'

                    if len(self.coverage_table[mt]) == 1:
                        table_data[self.prime_implicants.index(pi) + 1][self.minterms.index(mt) + 1] = 'X'

        table_data.append([''] + ['' for x in self.minterms])

        #################################################################################################

        for minterm in self.minterms:
            if len(self.coverage_table[minterm]) == 1:
                self.essential_prime_implicants.append(self.coverage_table[minterm][0])

        for minterm in self.minterms:
            if set(self.coverage_table[minterm]).intersection(set(self.essential_prime_implicants)):
                table_data[-1][self.minterms.index(minterm) + 1] = u'\u2713'
        # Фильтр
        self.essential_prime_implicants = list(set(self.essential_prime_implicants))

        # уменьшить таблицу покрытия, чтобы включить только минитермы, не покрытые

        self.coverage_table = {k: v for k, v in self.coverage_table.items() if \
                               not set(v).intersection(set(self.essential_prime_implicants))}

        table = AsciiTable(table_data)
        table.inner_row_border = True

        self.procedure += '\n\nШаг 3: Таблица покрытия\n'
        self.procedure += table.table

        if self.essential_prime_implicants:
            self.procedure += '\n\nПервичные существенные основные импликанты\n'

            for pi in self.essential_prime_implicants:
                ch = ' (' + self.to_char(pi, self.chars) + ') ' if self.chars else ''
                self.procedure += ('  ' + pi + ch + '\n')

        return self.essential_prime_implicants

    def secondary_epis(self):
        """Вычисляет вторичные основные существенные импликанты"""
        # Возвращает другие не существенные импликанты, необходимые для завершения таблицы покрытия
        # TODO
        # Изменить алгоритм из секции Petrick, чтобы быть более надежным
        # удерживает возможные значения карты битовые строки, например, 10_1
        # Метод Петрика затем применяется к представлению символов
        # Для лучшего представления визуализации https://en.wikipedia.org/wiki/petrick%27s_method
        mapvals = list(string.ascii_letters + string.digits)

        mapped = []
        charmap = {}
        prod = []  # результат алгоритма Petrick

        for mterm in self.coverage_table:
            strrep = ""
            for t in self.coverage_table[mterm]:
                if t not in mapped:
                    ch = random.choice(mapvals)
                    charmap[ch] = t
                    mapped.append(t)
                    mapvals.remove(ch)
                else:
                    for key in charmap:
                        if t in charmap[key]:
                            ch = key

                # add the corresponding character to a list
                # c = [x for x in mapped if t in self.coverage_table[x]][0]
                if t == self.coverage_table[mterm][-1]:
                    strrep += ch

                else:
                    strrep += ch + '+'
            prod.append(strrep)

        # print('prime implicants',self.prime_implicants)
        # print('essential prime implicants ',self.essential_prime_implicants)

        new_prod = []

        # Если необходимо вычислить вторичные основные существенные импликанты
        if prod:
            # use petrick's method for minimizaition
            prod = multiply_all(prod)

            prod = remove_dups(prod)

            prod = (reduce_expr(prod))

            prod = min_len_terms(prod)

            prod = fewest_literals(prod)

            for t in prod:
                tempstr = ""
                for s in t:
                    ch = self.to_char(charmap[s], self.chars) if self.chars else charmap[s]
                    if s == t[-1]:
                        tempstr += ch
                    else:
                        tempstr += ch + ' + '
                new_prod.append(tempstr)

        return new_prod

    def minimize(self):
        """Минимизирует схему и возвращает список терминов для минимизированной схемы"""

        # Фактический процесс минимизации
        # нахождение основных импликант
        pis = self.pis()

        essential_pi_sol = ""

        primary_epis = self.primary_epis()

        for pi in primary_epis:
            ch = self.to_char(pi, self.chars) if self.chars else pi

            if pi == primary_epis[-1]:
                essential_pi_sol += ch
            else:
                essential_pi_sol += ch + ' V '

        # вычислить часть решения, которая должна исходить из вторичного существенного простого импликант
        secondary_epi_sols = self.secondary_epis()
        possible_solutions = []

        if secondary_epi_sols:
            for spi in secondary_epi_sols:
                if essential_pi_sol:
                    possible_solutions.append(essential_pi_sol + ' V ' + spi)
                else:
                    possible_solutions.append(spi)
        else:
            possible_solutions.append(essential_pi_sol)

        result_output = ['f(' + ', '.join(self.chars) + ') = ' + sol.replace('+', 'V') for sol in possible_solutions]
        self.procedure += '\nРешение\n'
        self.procedure += result_output[0] + '\n'

        if len(result_output) > 1:
            self.procedure += '\n\nДругие возможные решения \n'

            for i in range(1, len(result_output)):
                self.procedure += result_output[i] + '\n'

        print(result_output)
        return result_output

    def to_char(self, term, chars):
        """Преобразует двоичный термин в его символьное представление."""

        i = 0
        res = ''

        # Проверка наличия достаточного количества переменных в chars
        if len(chars) < len(term):
            raise ValueError("Not enough characters provided in chars list.")

        for ch in term:
            if ch == '1':
                res += chars[i]
            elif ch == '0':
                res = res + chars[i] + "'"

            i += 1

        return res

    # реализация алгоритма Петрика
