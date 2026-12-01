# Раздел 4. Ассорти из небольших задач

import sys
from typing import TextIO


# 4.2. Реализуйте аналог print() с выводом через sys.stdout.write().
def my_print(
    *values: object,
    sep: str | None = " ",
    end: str | None = "\n",
    file: TextIO | None = None,
    flush: bool = False,
) -> None:
    if sep is None:
        sep = " "
    if end is None:
        end = "\n"
    if not isinstance(sep, str):
        raise TypeError("sep должен быть строкой или None")
    if not isinstance(end, str):
        raise TypeError("end должен быть строкой или None")

    stream = sys.stdout if file is None else file
    for index, value in enumerate(values):
        if index:
            stream.write(sep)
        stream.write(str(value))
    stream.write(end)
    if flush:
        stream.flush()


# 4.3. Переведите функцию TEA из C/C++ на Python и расшифруйте сообщение
# из условия с ключом [0, 4, 5, 1]. Вычисления ведутся в uint32_t.
TEA_CIPHERTEXT = """
E3238557 6204A1F8 E6537611 174E5747
5D954DA8 8C2DFE97 2911CB4C 2CB7C66B
E7F185A0 C7E3FA40 42419867 374044DF
2519F07D 5A0C24D4 F4A960C5 31159418
F2768EC7 AEAF14CF 071B2C95 C9F22699
FFB06F41 2AC90051 A53F035D 830601A7
EB475702 183BAA6F 12626744 9B75A72F
8DBFBFEC 73C1A46E FFB06F41 2AC90051
97C5E4E9 B1C26A21 DD4A3463 6B71162F
8C075668 7975D565 6D95A700 7272E637
"""


def decrypt(v: list[int], k: list[int]) -> list[int]:
    v0, v1 = v
    k0, k1, k2, k3 = k
    total, delta = 0xC6EF3720, 0x9E3779B9
    mask = 0xFFFFFFFF
    for _ in range(32):
        v1 = (v1 - (((v0 << 4) + k2) ^ (v0 + total)
                    ^ ((v0 >> 5) + k3))) & mask
        v0 = (v0 - (((v1 << 4) + k0) ^ (v1 + total)
                    ^ ((v1 >> 5) + k1))) & mask
        total = (total - delta) & mask
    return [v0, v1]


def decrypt_message(
    ciphertext: str = TEA_CIPHERTEXT,
    key: list[int] | None = None,
) -> str:
    if key is None:
        key = [0, 4, 5, 1]
    words = [int(word, 16) for word in ciphertext.split()]
    if len(words) % 2:
        raise ValueError("Шифротекст должен содержать чётное число слов")

    chars = []
    for i in range(0, len(words), 2):
        block = words[i:i + 2]
        for char in decrypt(block, key):
            chars.append(chr(char))
    return "".join(chars)
