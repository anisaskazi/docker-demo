# tictactoe.py
# Unbeatable Tic-Tac-Toe (Human vs AI using minimax)
# Works with standard Python 3.x, no external libraries.

import math
import random
from typing import List, Optional, Tuple

Board = List[str]  # 9 cells, indices 0..8. Values: "X", "O", or " "

HUMAN = "X"
AI = "O"
EMPTY = " "

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
    (0, 4, 8), (2, 4, 6)              # diagonals
]

def print_board(b: Board) -> None:
    # Render board with positions 1-9 as hints for empty cells
    def cell(i):
        return b[i] if b[i] != EMPTY else str(i + 1)
    row = lambda r: f" {cell(3*r)} | {cell(3*r+1)} | {cell(3*r+2)} "
    sep = "---+---+---"
    print("\n" + row(0) + f"\n{sep}\n" + row(1) + f"\n{sep}\n" + row(2) + "\n")

def winner(b: Board) -> Optional[str]:
    for a, c, d in WIN_LINES:
        if b[a] != EMPTY and b[a] == b[c] == b[d]:
            return b[a]
    return None

def is_full(b: Board) -> bool:
    return all(cell != EMPTY for cell in b)

def legal_moves(b: Board) -> List[int]:
    return [i for i, v in enumerate(b) if v == EMPTY]

def make_move(b: Board, idx: int, player: str) -> Board:
    newb = b[:]
    newb[idx] = player
    return newb

def minimax(b: Board, player: str, alpha: int, beta: int, depth: int) -> Tuple[int, Optional[int]]:
    # Terminal checks
    win = winner(b)
    if win == AI:
        return (10 - depth, None)
    if win == HUMAN:
        return (-10 + depth, None)
    if is_full(b):
        return (0, None)

    if player == AI:
        best_score = -math.inf
        best_move = None
        for m in legal_moves(b):
            score, _ = minimax(make_move(b, m, AI), HUMAN, alpha, beta, depth + 1)
            if score > best_score:
                best_score, best_move = score, m
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
        return best_score, best_move
    else:
        best_score = math.inf
        best_move = None
        for m in legal_moves(b):
            score, _ = minimax(make_move(b, m, HUMAN), AI, alpha, beta, depth + 1)
            if score < best_score:
                best_score, best_move = score, m
            beta = min(beta, best_score)
            if beta <= alpha:
                break
        return best_score, best_move

def ai_move(b: Board) -> int:
    # Opening variety: pick a random good opening if board is empty
    if b.count(EMPTY) == 9:
        return random.choice([0, 2, 4, 6, 8])  # corners or center
    # Otherwise, minimax
    _, move = minimax(b, AI, -math.inf, math.inf, 0)
    return move if move is not None else random.choice(legal_moves(b))

def ask_human_move(b: Board) -> int:
    valid = set(i + 1 for i in legal_moves(b))
    while True:
        raw = input(f"Your move {sorted(list(valid))}: ").strip()
        if not raw.isdigit():
            print("Enter a number for an empty square.")
            continue
        n = int(raw)
        if n in valid:
            return n - 1
        print("That square is not available. Try again.")

def play_one_game(human_symbol: str) -> None:
    global HUMAN, AI
    HUMAN = human_symbol.upper()
    AI = "O" if HUMAN == "X" else "X"

    board: Board = [EMPTY] * 9
    turn = "X"  # X always starts
    print("\nTic-Tac-Toe — You are", HUMAN, "(AI is", AI + ")")
    print_board(board)

    while True:
        if turn == HUMAN:
            move = ask_human_move(board)
            board = make_move(board, move, HUMAN)
        else:
            print("AI is thinking...")
            move = ai_move(board)
            board = make_move(board, move, AI)
        print_board(board)

        w = winner(board)
        if w:
            if w == HUMAN:
                print("🎉 You win! (Rare!)")
            else:
                print("🤖 AI wins!")
            break
        if is_full(board):
            print("🤝 It's a draw!")
            break

        turn = AI if turn == HUMAN else HUMAN

def main():
    print("=== Unbeatable Tic-Tac-Toe (Python) ===")
    print("How to play: choose a number 1–9 for the square.\n")
    while True:
        choice = input("Do you want to be X and play first? (y/n): ").strip().lower()
        if choice in ("y", "yes"):
            human = "X"
            break
        if choice in ("n", "no"):
            human = "O"
            break
        print("Please enter y or n.")
    play_one_game(human)

    while True:
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again in ("y", "yes"):
            # alternate starting player for variety
            human = "O" if human == "X" else "X"
            play_one_game(human)
        elif again in ("n", "no"):
            print("Thanks for playing! 👋")
            return
        else:
            print("Please enter y or n.")

if __name__ == "__main__":
    main()
