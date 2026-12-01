# Раздел 5. Редакционное расстояние

import re
from collections.abc import Callable, Iterable, Sequence
from functools import cache
from pathlib import Path
from random import Random


# 5.1. Реализуйте наивную и однострочную версии расстояния Хэмминга
# между битовыми представлениями двух неотрицательных целых чисел.
def ham_dist_naive(a: int, b: int) -> int:
    distance = 0
    while a or b:
        distance += (a & 1) != (b & 1)
        a >>= 1
        b >>= 1
    return distance


def ham_dist(a: int, b: int) -> int:
    return (a ^ b).bit_count()


# 5.2. Реализуйте код с повторением и декодирование по большинству.
# Исправьте сообщение, переданное тройками битов для 8-битных символов.
REPEATED_MESSAGE = (
    815608, 2064837, 2093080, 2063879, 196608, 2067983, 10457031,
    1830912, 2067455, 2093116, 1044928, 2064407, 6262776, 2027968,
    4423680, 2068231, 2068474, 1999352, 1019903, 2093113, 2068439,
    2064455, 1831360, 1936903, 2067967, 2068456,
)


def encode_val(width: int, repeats: int, value: int) -> int:
    mask = (1 << repeats) - 1
    encoded = 0
    for bit in range(width - 1, -1, -1):
        encoded <<= repeats
        if (value >> bit) & 1:
            encoded |= mask
    return encoded


def decode_val(width: int, repeats: int, value: int) -> int:
    mask = (1 << repeats) - 1
    decoded = 0
    for bit in range(width - 1, -1, -1):
        block = (value >> (bit * repeats)) & mask
        decoded = (decoded << 1) | (block.bit_count() > repeats // 2)
    return decoded


def decode_repeated_message(values: Iterable[int] = REPEATED_MESSAGE) -> str:
    return "".join(chr(decode_val(8, 3, value)) for value in values)


# 5.3. Вычислите расстояние Левенштейна, учитывая вставку, удаление
# и замену. Для рекуррентной формулы используйте декоратор cache.
def prefix_distances(
    a: Sequence[object], b: Sequence[object]
) -> Callable[[int, int], int]:
    @cache
    def distance(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return max(i, j)
        if a[i - 1] == b[j - 1]:
            return distance(i - 1, j - 1)
        return 1 + min(
            distance(i - 1, j),
            distance(i, j - 1),
            distance(i - 1, j - 1),
        )

    return distance


def lev_dist(a: Sequence[object], b: Sequence[object]) -> int:
    return prefix_distances(a, b)(len(a), len(b))


# 5.4. Восстановите виды операций, превращающих исходную строку в целевую
# за минимальное число шагов. Пример: ['замена', 'удаление', 'замена'].
def lev_edits(
    a: Sequence[object], b: Sequence[object]
) -> list[tuple[str, int, int]]:
    distance = prefix_distances(a, b)
    edits = []
    i, j = len(a), len(b)
    while i or j:
        if i and j and a[i - 1] == b[j - 1]:
            i -= 1
            j -= 1
        elif i and j and distance(i, j) == 1 + distance(i - 1, j - 1):
            i -= 1
            j -= 1
            edits.append(("замена", i, j))
        elif j and distance(i, j) == 1 + distance(i, j - 1):
            j -= 1
            edits.append(("вставка", i, j))
        else:
            i -= 1
            edits.append(("удаление", i, j))
    return edits


def lev_dist_ops(a: Sequence[object], b: Sequence[object]) -> list[str]:
    return [operation for operation, _, _ in reversed(lev_edits(a, b))]


# 5.5. Сгенерируйте Python-команды, которые преобразуют список x в y
# за минимальное число операций. Добавьте тестирование на случайных данных.
def lev_dist_gen(a: Sequence[object], b: Sequence[object]) -> list[str]:
    commands = []
    for operation, i, j in lev_edits(a, b):
        if operation == "замена":
            commands.append(f"x[{i}] = y[{j}]")
        elif operation == "вставка":
            commands.append(f"x.insert({i}, y[{j}])")
        else:
            commands.append(f"del x[{i}]")
    return commands


def test_lev_dist_gen() -> None:
    random = Random(42)
    for _ in range(300):
        source = random.choices("абв", k=random.randrange(16))
        target = random.choices("абв", k=random.randrange(16))
        commands = lev_dist_gen(source, target)
        x = source.copy()
        exec("\n".join(commands), {"x": x, "y": target})
        assert x == target
        assert len(commands) == lev_dist(source, target)


# 5.6. Исправляйте слова по частотному словарю. Сначала ищите точное
# совпадение, затем самое частое слово на расстоянии 1, потом 2.
# Если подходящих слов нет, оставьте исходное слово.
WORD_LIST = Path(__file__).with_name("data") / "words.txt"
RUSSIAN_WORD = re.compile(r"[а-яё]+(?:-[а-яё]+)*", re.IGNORECASE)


@cache
def load_dictionary() -> dict[str, int]:
    frequencies = {}
    with WORD_LIST.open(encoding="utf-8-sig") as file:
        for line in file:
            word, frequency = line.split()
            frequencies[word] = int(frequency)
    return frequencies


def correct_words(
    text: str,
    pattern: re.Pattern[str],
    distance: Callable[[str, str], int],
    latin_letters: dict[int, str] | None = None,
) -> str:
    frequencies = load_dictionary()

    @cache
    def correct(word: str) -> str:
        key = word.lower()
        if latin_letters is not None:
            key = key.translate(latin_letters)
        if key in frequencies:
            best_word = key
        else:
            best_word, best_rank = word, (3, 0)
            for candidate, frequency in frequencies.items():
                if abs(len(candidate) - len(key)) > 2:
                    continue
                rank = (distance(key, candidate), -frequency)
                if rank[0] <= 2 and rank < best_rank:
                    best_word, best_rank = candidate, rank

        if word.isupper():
            return best_word.upper()
        if word[0].isupper():
            return best_word[0].upper() + best_word[1:]
        return best_word

    return pattern.sub(lambda match: correct(match[0]), text)


def spell(text: str) -> str:
    return correct_words(text, RUSSIAN_WORD, lev_dist)


# 5.7. Учтите похожие по написанию латинские буквы и перестановки
# соседних символов при исправлении русских слов.
LATIN_LOOKALIKES = str.maketrans("abcehkmoptxy", "авсенкмортху")
MIXED_WORD = re.compile(r"[a-zа-яё]+(?:-[a-zа-яё]+)*", re.IGNORECASE)


def modified_lev_dist(a: str, b: str) -> int:
    a = a.lower().translate(LATIN_LOOKALIKES)
    b = b.lower().translate(LATIN_LOOKALIKES)

    @cache
    def distance(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return max(i, j)
        left, right = a[i - 1], b[j - 1]
        if left == right:
            return distance(i - 1, j - 1)
        best = 1 + min(
            distance(i - 1, j),
            distance(i, j - 1),
            distance(i - 1, j - 1),
        )
        old_left = a.rfind(right, 0, i - 1)
        old_right = b.rfind(left, 0, j - 1)
        if old_left != -1 and old_right != -1:
            skipped = i - old_left - 2 + j - old_right - 2
            best = min(best, distance(old_left, old_right) + skipped + 1)
        return best

    return distance(len(a), len(b))


def spell_modified(text: str) -> str:
    return correct_words(text, MIXED_WORD, modified_lev_dist, LATIN_LOOKALIKES)
