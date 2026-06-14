# -*- coding: utf-8 -*-
"""
Tic-Tac-Toe with Minimax AI
Author: Debasish Rabha
"""

import math


# ── Board helpers ──────────────────────────────────────────────────────────────

def new_board():
    return [' '] * 9


def show_board(board):
    print()
    for row in range(3):
        cells = board[row * 3 : row * 3 + 3]
        print(f"  {cells[0]} | {cells[1]} | {cells[2]}")
        if row < 2:
            print(" ---+---+---")
    print()


def show_positions():
    print()
    for row in range(3):
        start = row * 3
        print(f"  {start} | {start+1} | {start+2}")
        if row < 2:
            print(" ---+---+---")
    print()


def free_cells(board):
    return [i for i, cell in enumerate(board) if cell == ' ']


def is_full(board):
    return ' ' not in board


# ── Win detection ──────────────────────────────────────────────────────────────

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def has_won(board, player):
    return any(all(board[i] == player for i in line) for line in WIN_LINES)


def game_over(board):
    return has_won(board, 'X') or has_won(board, 'O') or is_full(board)


# ── Minimax algorithm ──────────────────────────────────────────────────────────

def minimax(board, depth, maximizing):
    if has_won(board, 'O'):
        return 10 - depth
    if has_won(board, 'X'):
        return -10 + depth
    if is_full(board):
        return 0

    if maximizing:
        best_score = -math.inf
        for pos in free_cells(board):
            board[pos] = 'O'
            score = minimax(board, depth + 1, False)
            board[pos] = ' '
            best_score = max(score, best_score)
        return best_score
    else:
        best_score = math.inf
        for pos in free_cells(board):
            board[pos] = 'X'
            score = minimax(board, depth + 1, True)
            board[pos] = ' '
            best_score = min(score, best_score)
        return best_score


def best_move(board):
    top_score = -math.inf
    chosen = None
    for pos in free_cells(board):
        board[pos] = 'O'
        score = minimax(board, 0, False)
        board[pos] = ' '
        if score > top_score:
            top_score = score
            chosen = pos
    return chosen


# ── Human input ────────────────────────────────────────────────────────────────

def human_move(board):
    while True:
        raw = input("Your move (0–8): ").strip()
        if not raw.isdigit():
            print("  Please type a number.")
            continue
        pos = int(raw)
        if pos not in range(9):
            print("  Enter a number between 0 and 8.")
        elif board[pos] != ' ':
            print("  That cell is taken — pick another.")
        else:
            return pos


# ── Main game loop ─────────────────────────────────────────────────────────────

def play_game():
    print("\n" + "=" * 48)
    print("    TIC-TAC-TOE  |  You = X      AI = O")
    print("=" * 48)
    print("Position reference:")
    show_positions()

    board = new_board()

    while True:
        choice = input("Who goes first?  1 = You   2 = AI : ").strip()
        if choice in ('1', '2'):
            human_turn = (choice == '1')
            break
        print("  Type 1 or 2.")

    print("\nGame on!\n")

    while not game_over(board):
        show_board(board)
        if human_turn:
            pos = human_move(board)
            board[pos] = 'X'
            if has_won(board, 'X'):
                show_board(board)
                print("You win!")
                return
        else:
            print("AI thinking…")
            pos = best_move(board)
            board[pos] = 'O'
            print(f"AI played position {pos}")
            if has_won(board, 'O'):
                show_board(board)
                print("AI wins! Better luck next time.")
                return
        human_turn = not human_turn

    show_board(board)
    print("It's a draw! Well played.")


# ── Minimax description + demo (shown only when user picks option 2) ───────────

def run_demo():
    print("\n" + "=" * 58)
    print("   MINIMAX ALGORITHM — DESCRIPTION & DEMONSTRATION")
    print("=" * 58)

    print("""
WHAT IS MINIMAX?
────────────────
Minimax is a recursive decision-making algorithm used in two-player
zero-sum games (where one player's gain equals the other's loss).

It works by exploring all possible future moves in the game and
assigning a score to each outcome:

    ┌─────────────────────┬────────┐
    │  Outcome            │  Score │
    ├─────────────────────┼────────┤
    │  AI (O) wins        │  +10   │
    │  Human (X) wins     │  -10   │
    │  Draw               │   0    │
    └─────────────────────┴────────┘

KEY IDEA:
  • The AI (O) is the MAXIMISER — it always picks the move with
    the HIGHEST score.
  • The Human (X) is the MINIMISER — the algorithm assumes the
    human always picks the move that gives the AI the LOWEST score.
  • This makes the AI unbeatable — it plays perfectly against
    every possible human response.

HOW THE RECURSION WORKS:
  1. If the game is over (win/draw) → return the score directly.
  2. If it is the AI's turn → try every empty cell, recurse,
     and return the MAXIMUM score found.
  3. If it is the Human's turn → try every empty cell, recurse,
     and return the MINIMUM score found.
  4. After each recursive try, UNDO the move (backtracking) so
     other branches can be explored with a clean board.

COMPLEXITY:
  Time  : O(b^d)  — b ≈ 9 possible moves, d ≤ 9 depth
  Space : O(d)    — recursion stack, at most 9 levels deep
  Total states explored: at most 9! = 362,880  (tiny for a computer)
""")

    print("─" * 58)
    print("  LIVE SCENARIOS — watch Minimax decide")
    print("─" * 58)

    scenarios = [
        {
            "title": "Scenario 1 — AI can win immediately",
            "board": ['X', 'O', 'X',
                      'O', ' ', ' ',
                      ' ', ' ', ' '],
            "explanation": (
                "O occupies positions 1 and 3. Minimax finds that placing O\n"
                "  in a certain cell completes a winning line immediately\n"
                "  (score = +10 at depth 1), so it takes the win at once."
            ),
        },
        {
            "title": "Scenario 2 — AI must block the human",
            "board": ['X', 'X', ' ',
                      'O', 'O', ' ',
                      ' ', ' ', ' '],
            "explanation": (
                "X threatens to win at position 2 (top row complete).\n"
                "  If the AI ignores it, Minimax finds that branch ends in\n"
                "  score = -10. So the algorithm is forced to block — not\n"
                "  by a special rule, but because every other score is worse."
            ),
        },
        {
            "title": "Scenario 3 — Strategic opening",
            "board": ['X', ' ', ' ',
                      ' ', 'O', ' ',
                      ' ', ' ', 'X'],
            "explanation": (
                "No immediate win or block needed. Minimax evaluates all\n"
                "  7 remaining empty cells across the full game tree and\n"
                "  picks the position that maximises long-term winning chances."
            ),
        },
    ]

    for s in scenarios:
        print(f"\n  {s['title']}")
        show_board(s["board"])
        print(f"  What Minimax sees:\n  {s['explanation']}")
        move = best_move(s["board"])
        print(f"\n  ► Minimax chooses: position {move}")
        print()


# ── Entry point ────────────────────────────────────────────────────────────────

def main():
    while True:
        print("\n" + "=" * 48)
        print("  MAIN MENU")
        print("  1. Play against AI")
        print("  2. Minimax algorithm — description & demo")
        print("  3. Quit")
        choice = input("Choice: ").strip()

        if choice == '1':
            play_game()
            again = input("\nPlay again? (y/n): ").strip().lower()
            if again != 'y':
                break
        elif choice == '2':
            run_demo()
            input("Press Enter to continue…")
        elif choice == '3':
            break
        else:
            print("Type 1, 2, or 3.")

    print("\nThanks for playing!")


if __name__ == "__main__":
    main()
