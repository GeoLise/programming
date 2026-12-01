# Раздел 3. Однострочники
#
# Напишите программы-однострочники. Сравните их с наивными решениями,
# проверьте на случайных данных и объясните, когда уместна краткая запись.
#
# Срезы и вызовы sum, set и max удобно читать в одну строку.
# Обработку ошибок при разборе чисел удобнее вынести в отдельную функцию.
# Пошаговый вариант RLE понятнее, если читатель незнаком с groupby.

from collections.abc import Hashable, Iterable, Sequence
from itertools import groupby
from random import choices, randint
from string import ascii_letters


# 3.1. Преобразовать элементы списка s из строковой в числовую форму.
def parse_number(value: str):
    try:
        return int(value)
    except ValueError:
        return float(value)


def to_numbers(s: Iterable[str]):
    return [parse_number(value) for value in s]


# 3.2. Подсчитать количество различных элементов в последовательности s.
def count_distinct(s: Iterable[Hashable]):
    return len(set(s))


# 3.3. Обратить последовательность s без использования функций.
def reverse_sequence(s: Sequence[object]): return s[::-1]


# 3.4. Выдать индексы всех вхождений элемента x в последовательность s.
def find_indices(s: Iterable[object], x: object):
    return [index for index, value in enumerate(s) if value == x]


# 3.5. Сложить элементы списка s с чётными индексами.
def sum_even_indices(s: Sequence[int | float]): return sum(s[::2])


# 3.6. Найти строку максимальной длины в списке строк s.
def longest_string(s: Iterable[str]):
    return max(s, key=len)


# 3.7. Проверить, относится ли число к числам харшад.
# Число харшад делится нацело на сумму своих цифр.
def is_harshad(n: int):
    return n > 0 and n % sum(map(int, str(n))) == 0


# 3.8. Сгенерировать случайную строку с заданной максимальной длиной.
def random_string(max_length: int):
    return "".join(choices(ascii_letters, k=randint(0, max_length)))


# 3.9. Реализовать функцию-однострочник для RLE-сжатия.
# rle_encode('ABBCCCDEF') →
# [('A', 1), ('B', 2), ('C', 3), ('D', 1), ('E', 1), ('F', 1)]
def rle_encode(s: Iterable[str]):
    return [(value, sum(1 for _ in group)) for value, group in groupby(s)]
