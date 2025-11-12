import tkinter as tk
from tkinter import messagebox
import time

# Backtracking Solver
def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num or board[i][col] == num:
            return False
    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    return True

def solve_sudoku(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve_sudoku(board):
                            return True
                        board[row][col] = 0
                return False
    return True

# GUI Setup
class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver with Hint and Timer")
        self.root.resizable(False, False)
        self.entries = [[None for _ in range(9)] for _ in range(9)]
        self.solution = None
        self.hint_count = 0
        self.max_hints = 3
        self.game_started = False
        self.end_time = None

        # Time limit selector
        self.time_limit_var = tk.StringVar(value="5")
        tk.Label(self.root, text="Select Time Limit (minutes):", font=('Arial', 10)).grid(row=11, column=0, columnspan=4, pady=5)
        tk.OptionMenu(self.root, self.time_limit_var, "3", "5", "10").grid(row=11, column=4, columnspan=2)

        self.timer_label = tk.Label(self.root, text="Time Left: 00:00", font=('Arial', 12))
        self.timer_label.grid(row=10, column=0, columnspan=9, pady=5)

        self.create_grid()
        self.create_buttons()
        self.update_timer()

    def create_grid(self):
        for row in range(9):
            for col in range(9):
                entry = tk.Entry(self.root, width=2, font=('Arial', 18), justify='center')
                entry.grid(row=row, column=col, padx=2, pady=2)
                entry.bind("<Key>", self.start_game)
                self.entries[row][col] = entry

    def start_game(self, event):
        if not self.game_started:
            self.game_started = True
            minutes = int(self.time_limit_var.get())
            self.end_time = time.time() + (minutes * 60)

    def update_timer(self):
        if self.game_started and self.end_time:
            remaining = int(self.end_time - time.time())
            if remaining <= 0:
                self.timer_label.config(text="Time Left: 00:00")
                self.disable_board()
                messagebox.showinfo("Time's Up", "⏰ Time is up! Game over.")
                self.game_started = False
                return
            minutes = remaining // 60
            seconds = remaining % 60
            self.timer_label.config(text=f"Time Left: {minutes:02}:{seconds:02}")
        self.root.after(1000, self.update_timer)

    def disable_board(self):
        for row in range(9):
            for col in range(9):
                self.entries[row][col].config(state='disabled')

    def enable_board(self):
        for row in range(9):
            for col in range(9):
                self.entries[row][col].config(state='normal')

    def get_board(self):
        board = []
        for row in range(9):
            current_row = []
            for col in range(9):
                val = self.entries[row][col].get()
                current_row.append(int(val) if val.isdigit() else 0)
            board.append(current_row)
        return board

    def set_board(self, board):
        for row in range(9):
            for col in range(9):
                self.entries[row][col].delete(0, tk.END)
                if board[row][col] != 0:
                    self.entries[row][col].insert(0, str(board[row][col]))

    def is_initial_board_valid(self, board):
        for i in range(9):
            row_nums = set()
            col_nums = set()
            for j in range(9):
                if board[i][j] != 0:
                    if board[i][j] in row_nums:
                        return False
                    row_nums.add(board[i][j])
                if board[j][i] != 0:
                    if board[j][i] in col_nums:
                        return False
                    col_nums.add(board[j][i])
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                box_nums = set()
                for i in range(3):
                    for j in range(3):
                        num = board[box_row + i][box_col + j]
                        if num != 0:
                            if num in box_nums:
                                return False
                            box_nums.add(num)
        return True

    def solve(self):
        if self.game_started:
            messagebox.showwarning("Locked", "Solve button can only be used before starting the game.")
            return
        board = self.get_board()
        if not self.is_initial_board_valid(board):
            messagebox.showerror("Invalid Input", "Duplicate numbers found in row, column, or box.")
            return
        self.solution = [row[:] for row in board]
        if solve_sudoku(self.solution):
            self.set_board(self.solution)
            messagebox.showinfo("Congratulations!"," The puzzle is solved.")
        else:
            messagebox.showerror("Error", "No solution exists for the given puzzle.")

    def get_hint(self):
        if not self.game_started:
            messagebox.showwarning("Start Game", "Start the game before using hints.")
            return
        if self.hint_count >= self.max_hints:
            messagebox.showinfo("Hint Limit", "You have used all 3 hints.")
            return
        if self.solution is None:
            board = self.get_board()
            if not self.is_initial_board_valid(board):
                messagebox.showerror("Invalid Input", "Fix the board before asking for a hint.")
                return
            self.solution = [row[:] for row in board]
            if not solve_sudoku(self.solution):
                messagebox.showerror("Error", "No solution exists to provide a hint.")
                return
        current_board = self.get_board()
        for row in range(9):
            for col in range(9):
                if current_board[row][col] == 0:
                    self.entries[row][col].insert(0, str(self.solution[row][col]))
                    self.hint_count += 1
                    return
        messagebox.showinfo("Hint", "No empty cells left to fill.")

    def clear(self):
        for row in range(9):
            for col in range(9):
                self.entries[row][col].config(state='normal')
                self.entries[row][col].delete(0, tk.END)
        self.solution = None
        self.hint_count = 0
        self.game_started = False
        self.end_time = None
        self.timer_label.config(text="Time Left: 00:00")

    def create_buttons(self):
        solve_btn = tk.Button(self.root, text="Solve", command=self.solve, width=10)
        solve_btn.grid(row=9, column=1, columnspan=2, pady=10)

        hint_btn = tk.Button(self.root, text="Hint", command=self.get_hint, width=10)
        hint_btn.grid(row=9, column=3, columnspan=2, pady=10)

        clear_btn = tk.Button(self.root, text="Clear", command=self.clear, width=10)
        clear_btn.grid(row=9, column=5, columnspan=2, pady=10)

# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()