import tkinter as tk
from tkinter import messagebox, simpledialog
import random

# Initialize window
root = tk.Tk()
root.title("Tic Tac Toe")
root.configure(bg="#2c3e50")  # background color of window

# Ask Player 1 name
player1 = simpledialog.askstring("Player Name", "Enter Player 1 Name:", parent=root)
if not player1:
    player1 = "Player 1"
computer = "Computer"

current_player = "X"
buttons = [[None, None, None] for _ in range(3)]

# Function to check winner
def check_winner():
    for row in range(3):
        if buttons[row][0]["text"] == buttons[row][1]["text"] == buttons[row][2]["text"] != "":
            return True
    for col in range(3):
        if buttons[0][col]["text"] == buttons[1][col]["text"] == buttons[2][col]["text"] != "":
            return True
    if buttons[0][0]["text"] == buttons[1][1]["text"] == buttons[2][2]["text"] != "":
        return True
    if buttons[0][2]["text"] == buttons[1][1]["text"] == buttons[2][0]["text"] != "":
        return True
    return False

# Function for computer move
def computer_move():
    empty_cells = [(r, c) for r in range(3) for c in range(3) if buttons[r][c]["text"] == ""]
    if empty_cells:
        row, col = random.choice(empty_cells)
        buttons[row][col]["text"] = "O"
        buttons[row][col].configure(fg="red")  # O will be red
        if check_winner():
            messagebox.showinfo("Game Over", f"{computer} wins!")
            reset_board()
        elif all(buttons[r][c]["text"] != "" for r in range(3) for c in range(3)):
            messagebox.showinfo("Game Over", "It's a Tie!")
            reset_board()

# Function when button is clicked
def on_click(row, col):
    global current_player

    if buttons[row][col]["text"] == "" and current_player == "X":
        buttons[row][col]["text"] = "X"
        buttons[row][col].configure(fg="green")  # X will be green

        if check_winner():
            messagebox.showinfo("Game Over", f"{player1} wins!")
            reset_board()
            return
        elif all(buttons[r][c]["text"] != "" for r in range(3) for c in range(3)):
            messagebox.showinfo("Game Over", "It's a Tie!")
            reset_board()
            return

        # Switch to computer
        current_player = "O"
        root.after(500, computer_turn)  # small delay for realism

def computer_turn():
    global current_player
    computer_move()
    current_player = "X"

# Function to reset board
def reset_board():
    global current_player
    current_player = "X"
    for r in range(3):
        for c in range(3):
            buttons[r][c]["text"] = ""
            buttons[r][c].configure(fg="black")  # reset text color

# Create 3x3 buttons
for r in range(3):
    for c in range(3):
        buttons[r][c] = tk.Button(
            root,
            text="",
            font=("Arial", 24, "bold"),
            width=5,
            height=2,
            bg="#ecf0f1",  # light gray background
            activebackground="#bdc3c7",  # when pressed
            relief="raised",
            bd=5,
            command=lambda r=r, c=c: on_click(r, c)
        )
        buttons[r][c].grid(row=r, column=c, padx=5, pady=5)

# Run application
root.mainloop()
