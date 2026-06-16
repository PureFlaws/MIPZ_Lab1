"""
The Game (Renju / Gomoku) — практична робота 1, МІПЗ (вдосконалена версія).

Дошка 19x19: 1 — чорний камінь, 2 — білий камінь, 0 — порожньо.
Перемога — РІВНО п'ять каменів одного кольору поспіль по горизонталі,
вертикалі чи діагоналі. Шість і більше каменів поспіль перемогою не є.

Вивід на кожен тест: колір переможця (1/2/0); якщо хтось переміг —
у другому рядку координати найлівішого каменя п'ятірки (для вертикалі —
найвищого), у форматі "рядок колонка" (1-індексовані).

Запуск:
    python the-reviewed-game.py < input.txt   # дані зі stdin (як у суддівських системах)
    python the-reviewed-game.py input.txt     # або ім'я файлу аргументом
    python the-reviewed-game.py               # без аргументів — сам підхопить
                                              # input.txt із папки скрипта

Що змінено за відгуком (Issue) порівняно з the-game.py:
  1. Додано анотації типів (type hints) до всіх функцій — легше читати
     код і ловити помилки статичними аналізаторами.
  2. Додано іменовані константи кольорів гравців: BLACK = 1, WHITE = 2.
  3. Оптимізовано is_exact_five: перевірку межі `before` винесено ПЕРЕД
     циклом, щоб одразу відсікати камені, які є продовженням довшого ряду,
     не виконуючи зайвих п'яти ітерацій.
  4. read_tokens вміє автоматично знайти input.txt у папці скрипта, якщо
     його запустили без аргументів і без перенаправлення stdin.
"""

from typing import List, Tuple
import os
import sys

SIZE: int = 19        # розмір дошки
WIN_LEN: int = 5      # рівно стільки каменів дають перемогу

# Іменовані константи кольорів (замість «магічних» 0/1/2):
EMPTY: int = 0        # порожня клітинка
BLACK: int = 1        # чорний камінь
WHITE: int = 2        # білий камінь

# Тип дошки — список рядків, кожен рядок — список цілих (кольорів клітинок).
Board = List[List[int]]

# Вектори напрямків. Анкер (r, c) у кожному з них — це саме той камінь,
# який треба вивести (найлівіший; для вертикалі — найвищий):
#   (0, 1)  — горизонталь вправо   -> анкер найлівіший
#   (1, 0)  — вертикаль вниз        -> анкер найвищий
#   (1, 1)  — діагональ "\"         -> анкер верхній-лівий (найлівіший)
#   (-1, 1) — діагональ "/"         -> анкер нижній-лівий (найлівіший)
DIRECTIONS: Tuple[Tuple[int, int], ...] = ((0, 1), (1, 0), (1, 1), (-1, 1))


def cell(board: Board, r: int, c: int) -> int:
    """Значення клітинки або EMPTY, якщо вихід за межі дошки."""
    if 0 <= r < SIZE and 0 <= c < SIZE:
        return board[r][c]
    return EMPTY


def is_exact_five(board: Board, r: int, c: int, dr: int, dc: int) -> bool:
    """
    True, якщо від (r, c) у напрямку (dr, dc) стоїть РІВНО п'ять каменів
    одного кольору: усі WIN_LEN клітинок одного кольору, а клітинки
    безпосередньо перед початком і після кінця — іншого кольору (або поза дошкою).
    """
    color = cell(board, r, c)
    if color == EMPTY:
        return False

    # Оптимізація: межу `before` перевіряємо ДО циклу. Якщо камінь перед
    # анкером того ж кольору, то (r, c) — не початок п'ятірки, а продовження
    # довшого ряду. Тоді одразу виходимо, не скануючи п'ять клітинок дарма.
    if cell(board, r - dr, c - dc) == color:
        return False

    # п'ять каменів кольору color поспіль
    for i in range(WIN_LEN):
        if cell(board, r + dr * i, c + dc * i) != color:
            return False

    # після кінця також не має бути того ж кольору -> рівно п'ять, не більше
    after = cell(board, r + dr * WIN_LEN, c + dc * WIN_LEN)
    return after != color


def find_winner(board: Board) -> Tuple[int, int, int]:
    """
    Повертає (color, row, col), де row/col — 1-індексовані координати
    найлівішого каменя виграшної п'ятірки. Якщо переможця немає — (0, 0, 0).
    """
    for r in range(SIZE):
        for c in range(SIZE):
            if board[r][c] == EMPTY:
                continue
            for dr, dc in DIRECTIONS:
                if is_exact_five(board, r, c, dr, dc):
                    return board[r][c], r + 1, c + 1
    return EMPTY, 0, 0


def read_tokens() -> List[str]:
    """
    Зчитує всі числа (пусті рядки ігноруються). Джерело даних шукається
    у трьох місцях, за пріоритетом:
      1. Файл, переданий аргументом командного рядка (python ... input.txt).
      2. Перенаправлений stdin (python ... < input.txt) — як у суддівських системах.
      3. Файл input.txt у ТІЙ САМІЙ папці, що й цей скрипт — щоб можна було
         просто запустити `python the-reviewed-game.py` без аргументів, і він
         сам підхопив сусідній input.txt незалежно від робочої директорії.
    """
    # 1. Явний аргумент має найвищий пріоритет.
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r") as f:
            return f.read().split()

    # 2. Дані з перенаправленого stdin (термінал не інтерактивний).
    if not sys.stdin.isatty():
        data = sys.stdin.read()
        if data.strip():
            return data.split()

    # 3. Фолбек: input.txt поряд зі скриптом. os.path.abspath(__file__) дає
    #    повний шлях до цього .py, dirname — папку, де він лежить.
    here = os.path.dirname(os.path.abspath(__file__))
    default_path = os.path.join(here, "input.txt")
    if os.path.exists(default_path):
        with open(default_path, "r") as f:
            return f.read().split()

    return []


def main() -> None:
    tokens = read_tokens()
    if not tokens:
        return

    idx = 0
    num_tests = int(tokens[idx])
    idx += 1

    result: List[str] = []
    for _ in range(num_tests):
        board: Board = []
        for r in range(SIZE):
            row = [int(tokens[idx + r * SIZE + col]) for col in range(SIZE)]
            board.append(row)
        idx += SIZE * SIZE

        color, row, col = find_winner(board)
        result.append(str(color))
        if color != EMPTY:
            result.append(f"{row} {col}")

    sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
