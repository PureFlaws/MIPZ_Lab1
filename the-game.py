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

Що змінено за відгуком (Issues) порівняно з the-game.py:
  1. Додано анотації типів (type hints) до всіх функцій — легше читати
     код і ловити помилки статичними аналізаторами.
  2. Додано іменовані константи кольорів гравців: BLACK = 1, WHITE = 2.
  3. Оптимізовано is_exact_five: перевірку межі `before` винесено ПЕРЕД
     циклом, щоб одразу відсікати камені, які є продовженням довшого ряду,
     не виконуючи зайвих п'яти ітерацій.
  4. read_tokens вміє автоматично знайти input.txt у папці скрипта, якщо
     його запустили без аргументів і без перенаправлення stdin.
  5. (Issue #2) Прибрано скорочення у назвах змінних: r/c/dr/dc замінено на
     повні self-descriptive імена row/col/delta_row/delta_col.
  6. (Issue #3) Явно задокументовано, що клітинка `after` за межами дошки
     повертає EMPTY — і це коректний випадок «ряд закінчився», а не помилка.
  7. (Issue #4) Додано перевірку вводу та обробку винятків: якщо чисел
     недостатньо (напр., у рядку менше за 19 колонок) — програма не падає
     з незрозумілим IndexError, а друкує зрозуміле повідомлення про помилку.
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

# Вектори напрямків. Анкер (row, col) у кожному з них — це саме той камінь,
# який треба вивести (найлівіший; для вертикалі — найвищий):
#   (0, 1)  — горизонталь вправо   -> анкер найлівіший
#   (1, 0)  — вертикаль вниз        -> анкер найвищий
#   (1, 1)  — діагональ "\"         -> анкер верхній-лівий (найлівіший)
#   (-1, 1) — діагональ "/"         -> анкер нижній-лівий (найлівіший)
DIRECTIONS: Tuple[Tuple[int, int], ...] = ((0, 1), (1, 0), (1, 1), (-1, 1))


def cell(board: Board, row: int, col: int) -> int:
    """Значення клітинки або EMPTY, якщо вихід за межі дошки."""
    if 0 <= row < SIZE and 0 <= col < SIZE:
        return board[row][col]
    return EMPTY


def is_exact_five(
    board: Board, row: int, col: int, delta_row: int, delta_col: int
) -> bool:
    """
    True, якщо від (row, col) у напрямку (delta_row, delta_col) стоїть РІВНО
    п'ять каменів одного кольору: усі WIN_LEN клітинок одного кольору, а
    клітинки безпосередньо перед початком і після кінця — іншого кольору
    (або поза дошкою).
    """
    color = cell(board, row, col)
    if color == EMPTY:
        return False

    # Оптимізація: межу `before` перевіряємо ДО циклу. Якщо камінь перед
    # анкером того ж кольору, то (row, col) — не початок п'ятірки, а
    # продовження довшого ряду. Тоді одразу виходимо, не скануючи п'ять
    # клітинок дарма.
    if cell(board, row - delta_row, col - delta_col) == color:
        return False

    # п'ять каменів кольору color поспіль
    for step in range(WIN_LEN):
        if cell(board, row + delta_row * step, col + delta_col * step) != color:
            return False

    # Клітинка одразу після п'ятірки. Якщо вона за межами дошки, cell()
    # повертає EMPTY — це нормально (Issue #3): «ряд закінчився краєм дошки»,
    # тобто каменів того самого кольору далі немає. Перемогою НЕ є лише
    # випадок, коли after того самого кольору (тоді каменів шість+).
    after = cell(board, row + delta_row * WIN_LEN, col + delta_col * WIN_LEN)
    return after != color


def find_winner(board: Board) -> Tuple[int, int, int]:
    """
    Повертає (color, row, col), де row/col — 1-індексовані координати
    найлівішого каменя виграшної п'ятірки. Якщо переможця немає — (0, 0, 0).
    """
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                continue
            for delta_row, delta_col in DIRECTIONS:
                if is_exact_five(board, row, col, delta_row, delta_col):
                    return board[row][col], row + 1, col + 1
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


def parse_int(tokens: List[str], idx: int, what: str) -> int:
    """
    Безпечно дістає ціле число з tokens[idx]. Кидає ValueError зі зрозумілим
    повідомленням, якщо чисел не вистачає або токен не є цілим числом
    (Issue #4 — замість «голого» IndexError/ValueError).
    """
    if idx >= len(tokens):
        raise ValueError(
            f"Неповний ввід: очікувалось {what}, але числа закінчилися "
            f"(прочитано лише {len(tokens)} чисел)."
        )
    try:
        return int(tokens[idx])
    except ValueError:
        raise ValueError(
            f"Очікувалось ціле число ({what}), отримано {tokens[idx]!r} "
            f"на позиції {idx}."
        )


def read_board(tokens: List[str], start: int) -> Tuple[Board, int]:
    """
    Зчитує одну дошку SIZE x SIZE, починаючи з індексу `start`.
    Повертає (board, next_index). Якщо чисел на повну дошку 19x19 не
    вистачає (напр., у якомусь рядку менше за 19 колонок) — кидає ValueError
    зі зрозумілим описом, де саме обірвалися дані (Issue #4).
    """
    board: Board = []
    idx = start
    for row in range(SIZE):
        current_row: List[int] = []
        for col in range(SIZE):
            value = parse_int(tokens, idx, f"клітинку (рядок {row + 1}, колонка {col + 1})")
            current_row.append(value)
            idx += 1
        board.append(current_row)
    return board, idx


def main() -> None:
    tokens = read_tokens()
    if not tokens:
        return

    try:
        idx = 0
        num_tests = parse_int(tokens, idx, "кількість тестів")
        idx += 1
        if num_tests < 0:
            raise ValueError(f"Кількість тестів не може бути від'ємною: {num_tests}.")

        result: List[str] = []
        for test_no in range(num_tests):
            try:
                board, idx = read_board(tokens, idx)
            except ValueError as error:
                raise ValueError(f"Тест #{test_no + 1}: {error}")

            color, row, col = find_winner(board)
            result.append(str(color))
            if color != EMPTY:
                result.append(f"{row} {col}")
    except ValueError as error:
        # Зрозуміле повідомлення замість трасування стека + ненульовий код виходу.
        sys.stderr.write(f"Помилка вхідних даних: {error}\n")
        sys.exit(1)

    sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
