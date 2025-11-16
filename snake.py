# snake.py
# Classic Snake using tkinter (no external libraries)
# Controls:
#   ↑ ↓ ← →  or  W S A D : move
#   P : pause / resume
#   R : restart
#   Q or Esc : quit

import random
import sys
import tkinter as tk

# ---- Game config ----
CELL_SIZE   = 20
GRID_W      = 30     # cells horizontally
GRID_H      = 20     # cells vertically
SPEED_MS    = 130    # initial tick in milliseconds (lower = faster)
SPEED_STEP  = 3      # speed up (ms) after each food
MIN_SPEED   = 60     # cap the speed increase
SNAKE_COLOR = "#2dd4bf"
HEAD_COLOR  = "#0ea5e9"
FOOD_COLOR  = "#f97316"
GRID_COLOR  = "#1f2937"
BG_COLOR    = "#0b1220"
TEXT_COLOR  = "#e5e7eb"

# Directions as (dx, dy)
DIRS = {
    "Left":  (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1),
    "a": (-1, 0), "d": (1, 0), "w": (0, -1), "s": (0, 1)
}

class SnakeGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Snake — tkinter")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        w = GRID_W * CELL_SIZE
        h = GRID_H * CELL_SIZE

        # Top bar
        top = tk.Frame(root, bg=BG_COLOR)
        top.pack(fill="x", padx=10, pady=6)

        self.score_var = tk.StringVar(value="Score: 0")
        self.best_var = tk.StringVar(value="Best: 0")
        self.status_var = tk.StringVar(value="Ready")

        tk.Label(top, textvariable=self.score_var, fg=TEXT_COLOR, bg=BG_COLOR,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(top, textvariable=self.best_var, fg=TEXT_COLOR, bg=BG_COLOR,
                 font=("Segoe UI", 12)).pack(side="left", padx=12)
        tk.Label(top, textvariable=self.status_var, fg=TEXT_COLOR, bg=BG_COLOR,
                 font=("Segoe UI", 12, "italic")).pack(side="right")

        # Canvas
        self.cv = tk.Canvas(root, width=w, height=h, bg=BG_COLOR, highlightthickness=0)
        self.cv.pack(padx=10, pady=(0, 10))

        # Bottom help
        help_lbl = tk.Label(root, text="Arrows/WASD to move · P pause · R restart · Q/Esc quit",
                            fg="#9ca3af", bg=BG_COLOR, font=("Segoe UI", 10))
        help_lbl.pack(pady=(0, 8))

        # Bind keys
        for key in ["Up", "Down", "Left", "Right", "w", "a", "s", "d"]:
            root.bind(f"<{key}>", self.on_key)
        root.bind("<p>", self.toggle_pause)
        root.bind("<P>", self.toggle_pause)
        root.bind("<r>", self.restart)
        root.bind("<R>", self.restart)
        root.bind("<Escape>", lambda e: self.quit())
        root.bind("<q>", lambda e: self.quit())
        root.protocol("WM_DELETE_WINDOW", self.quit)

        # Internal state
        self.best = 0
        self.after_id = None
        self.reset()
        self.draw_grid()
        self.draw()

        # Start loop
        self.status_var.set("Running")
        self.loop()

    # ----- State management -----
    def reset(self):
        cx, cy = GRID_W // 2, GRID_H // 2
        self.snake = [(cx, cy), (cx-1, cy), (cx-2, cy)]
        self.dir = (1, 0)          # moving right
        self.pending_dir = self.dir
        self.food = self.rand_food()
        self.score = 0
        self.tick = SPEED_MS
        self.paused = False
        self.dead = False
        self.last_move_was_dir_change = False
        self.update_labels()

    def restart(self, event=None):
        if self.after_id: self.root.after_cancel(self.after_id)
        self.reset()
        self.cv.delete("all")
        self.draw_grid()
        self.draw()
        self.status_var.set("Running")
        self.loop()

    def quit(self):
        if self.after_id: self.root.after_cancel(self.after_id)
        self.root.destroy()
        sys.exit(0)

    def update_labels(self):
        self.score_var.set(f"Score: {self.score}")
        self.best = max(self.best, self.score)
        self.best_var.set(f"Best: {self.best}")

    # ----- Game logic -----
    def loop(self):
        if not self.paused and not self.dead:
            self.step()
        self.after_id = self.root.after(self.tick if not self.paused else 120, self.loop)

    def step(self):
        # Apply any buffered direction (prevents reversing in same frame)
        self.dir = self.pending_dir

        head_x, head_y = self.snake[0]
        dx, dy = self.dir
        nx, ny = head_x + dx, head_y + dy

        # collisions with walls
        if nx < 0 or nx >= GRID_W or ny < 0 or ny >= GRID_H:
            self.game_over()
            return

        # collisions with self
        if (nx, ny) in self.snake:
            self.game_over()
            return

        # move
        self.snake.insert(0, (nx, ny))
        ate = (nx, ny) == self.food

        if ate:
            self.score += 1
            self.update_labels()
            self.food = self.rand_food()
            # speed up slightly
            self.tick = max(MIN_SPEED, self.tick - SPEED_STEP)
        else:
            self.snake.pop()

        self.draw()
        self.last_move_was_dir_change = False

    def game_over(self):
        self.dead = True
        self.status_var.set("Game Over — press R to restart")
        self.draw_game_over()

    def toggle_pause(self, event=None):
        if self.dead: return
        self.paused = not self.paused
        self.status_var.set("Paused" if self.paused else "Running")
        if not self.paused:
            self.last_move_was_dir_change = False  # avoid instant reverse on resume

    def on_key(self, event):
        if self.dead: return
        key = event.keysym.lower()
        if key in DIRS:
            ndx, ndy = DIRS[key]
            cdx, cdy = self.dir
            # prevent reversing directly
            if (ndx, ndy) != (-cdx, -cdy):
                # avoid multiple changes between steps (buffer once)
                if not self.last_move_was_dir_change:
                    self.pending_dir = (ndx, ndy)
                    self.last_move_was_dir_change = True

    def rand_food(self):
        spaces = {(x, y) for x in range(GRID_W) for y in range(GRID_H)} - set(self.snake if hasattr(self, "snake") else [])
        return random.choice(list(spaces)) if spaces else (0, 0)

    # ----- Rendering -----
    def draw_grid(self):
        self.cv.delete("grid")
        # subtle grid for aesthetics
        for x in range(0, GRID_W * CELL_SIZE, CELL_SIZE):
            self.cv.create_line(x, 0, x, GRID_H * CELL_SIZE, fill=GRID_COLOR, tags="grid")
        for y in range(0, GRID_H * CELL_SIZE, CELL_SIZE):
            self.cv.create_line(0, y, GRID_W * CELL_SIZE, y, fill=GRID_COLOR, tags="grid")

    def draw(self):
        self.cv.delete("food")
        self.cv.delete("snake")
        # food
        self.draw_cell(self.food, FOOD_COLOR, tag="food", pad=3)

        # snake body
        for i, pos in enumerate(self.snake):
            color = HEAD_COLOR if i == 0 else SNAKE_COLOR
            self.draw_cell(pos, color, tag="snake", pad=(1 if i else 0))

    def draw_cell(self, pos, color, tag="", pad=2):
        x, y = pos
        x1 = x * CELL_SIZE + pad
        y1 = y * CELL_SIZE + pad
        x2 = (x + 1) * CELL_SIZE - pad
        y2 = (y + 1) * CELL_SIZE - pad
        self.cv.create_rectangle(x1, y1, x2, y2, fill=color, outline="", tags=tag)

    def draw_game_over(self):
        w = GRID_W * CELL_SIZE
        h = GRID_H * CELL_SIZE
        self.cv.create_rectangle(0, 0, w, h, fill="#000000", stipple="gray50", outline="", tags="overlay")
        self.cv.create_text(w//2, h//2 - 10, text="GAME OVER", fill="#ffffff",
                            font=("Segoe UI", 24, "bold"), tags="overlay")
        self.cv.create_text(w//2, h//2 + 22, text="Press R to restart", fill="#cbd5e1",
                            font=("Segoe UI", 12), tags="overlay")

def main():
    try:
        root = tk.Tk()
    except tk.TclError as e:
        print("Error: tkinter could not start a window. Are you on a headless system?")
        print(e)
        sys.exit(1)
    SnakeGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()
