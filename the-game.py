"""
The Game (Renju / Gomoku) — практична робота 1, МІПЗ.

Дошка 19x19: 1 — чорний камінь, 2 — білий камінь, 0 — порожньо.
Перемога — РІВНО п'ять каменів одного кольору поспіль по горизонталі,
вертикалі чи діагоналі. Шість і більше каменів поспіль перемогою не є.

Вивід на кожен тест: колір переможця (1/2/0); якщо хтось переміг —
у другому рядку координати найлівішого каменя п'ятірки (для вертикалі —
найвищого), у форматі "рядок колонка" (1-індексовані).

Запуск:
    python the-game.py < input.txt      # дані зі stdin (як у суддівських системах)
    python the-game.py input.txt        # або ім'я файлу аргументом
"""

import sys

SIZE = 19        # розмір дошки
WIN_LEN = 5      # рівно стільки каменів дають перемогу
EMPTY = 0        # позначення порожньої клітинки

# Вектори напрямків. Анкер (r, c) у кожному з них — це саме той камінь,
# який треба вивести (найлівіший; для вертикалі — найвищий):
#   (0, 1)  — горизонталь вправо   -> анкер найлівіший
#   (1, 0)  — вертикаль вниз        -> анкер найвищий
#   (1, 1)  — діагональ "\"         -> анкер верхній-лівий (найлівіший)
#   (-1, 1) — діагональ "/"         -> анкер нижній-лівий (найлівіший)
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (-1, 1))


def cell(board, r, c):
    """Значення клітинки або EMPTY, якщо вихід за межі дошки."""
    if 0 <= r < SIZE and 0 <= c < SIZE:
        return board[r][c]
    return EMPTY


def is_exact_five(board, r, c, dr, dc):
    """
    True, якщо від (r, c) у напрямку (dr, dc) стоїть РІВНО п'ять каменів
    одного кольору: усі WIN_LEN клітинок одного кольору, а клітинки
    безпосередньо перед початком і після кінця — іншого кольору (або поза дошкою).
    """
    color = cell(board, r, c)
    if color == EMPTY:
        return False

    # п'ять каменів кольору color поспіль
    for i in range(WIN_LEN):
        if cell(board, r + dr * i, c + dc * i) != color:
            return False

    # межі: ні перед, ні після не має бути того ж кольору -> рівно п'ять
    before = cell(board, r - dr, c - dc)
    after = cell(board, r + dr * WIN_LEN, c + dc * WIN_LEN)
    return before != color and after != color


def find_winner(board):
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


def read_tokens():
    """Зчитує всі числа з файлу-аргументу або зі stdin (пусті рядки ігноруються)."""
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r") as f:
            return f.read().split()
    return sys.stdin.read().split()


def main():
    tokens = read_tokens()
    if not tokens:
        return

    idx = 0
    num_tests = int(tokens[idx])
    idx += 1

    result = []
    for _ in range(num_tests):
        board = []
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