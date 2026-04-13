import tkinter as tk
from tkinter import ttk
import time
APP_TITLE = "Memory Maze (Prototype)"
WINDOW_W, WINDOW_H = 1100, 650

# Theme colours
BG_TOP = "#0b1b33"
BG_BOT = "#061120"
GOLD = "#f7d27a"
TEXT = "#f3f6ff"
MUTED = "#b9c3da"

BTN_GREEN = "#3ad16b"
BTN_ORANGE = "#ff9f3d"
BTN_RED = "#ff5a5a"
BTN_DARK = "#1b2c4a"

MAZE_BORDER = "#53b9ff"
MAZE_WALL = "#53b9ff"
MAZE_BG = "#0f2242"

PLAYER_Y = "#ffd066"
AI_R = "#ff6c86"
FLAG_GREEN = "#42e08f"
FLAG_ORANGE = "#ffb15a"
FLAG_POLE = "#ffffff"

print('my name is hassan zahid butt')


class MemoryMazePrototype(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.minsize(900, 560)

        # App state
        self.difficulty = tk.StringVar(value="EASY")
        self.score = 0
        self.start_time = None
        self.timer_running = False

        # Container
        self.container = tk.Frame(self, bg=BG_BOT)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (MainMenuFrame, GameFrame, ResultFrame):
            frame = F(parent=self.container, app=self)
            self.frames[F.__name__] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show("MainMenuFrame")

    def show(self, name: str):
        self.frames[name].tkraise()
        if name == "MainMenuFrame":
            self.stop_timer()
        if name == "GameFrame":
            self.start_game()
        if name == "ResultFrame":
            self.stop_timer()

    def start_game(self):
        # reset for prototype demo
        self.score = 0
        self.start_time = time.time()
        self.timer_running = True
        self.frames["GameFrame"].refresh_labels()
        self.frames["GameFrame"].tick()

    def stop_timer(self):
        self.timer_running = False

    def finish_game(self, winner="PLAYER"):
        elapsed = self.get_elapsed_time_str()
        self.frames["ResultFrame"].set_result(winner=winner, elapsed=elapsed, score=self.score)
        self.show("ResultFrame")

    def get_elapsed_time_str(self):
        if not self.start_time:
            return "00:00"
        secs = int(time.time() - self.start_time)
        mm = secs // 60
        ss = secs % 60
        return f"{mm:02d}:{ss:02d}"


class GradientCanvas(tk.Canvas):
    """Simple vertical gradient background."""
    def __init__(self, parent, color1, color2, **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        self.delete("grad")
        w = self.winfo_width()
        h = self.winfo_height()
        if h <= 1:
            return
        r1, g1, b1 = self.winfo_rgb(self.color1)
        r2, g2, b2 = self.winfo_rgb(self.color2)
        r_ratio = (r2 - r1) / h
        g_ratio = (g2 - g1) / h
        b_ratio = (b2 - b1) / h

        for i in range(h):
            nr = int(r1 + (r_ratio * i)) // 256
            ng = int(g1 + (g_ratio * i)) // 256
            nb = int(b1 + (b_ratio * i)) // 256
            color = f"#{nr:02x}{ng:02x}{nb:02x}"
            self.create_line(0, i, w, i, fill=color, tags=("grad",))


class MainMenuFrame(tk.Frame):
    def __init__(self, parent, app: MemoryMazePrototype):
        super().__init__(parent, bg=BG_BOT)
        self.app = app

        bg = GradientCanvas(self, BG_TOP, BG_BOT)
        bg.pack(fill="both", expand=True)

        # Center card
        card = tk.Frame(bg, bg=BG_BOT)
        card.place(relx=0.5, rely=0.5, anchor="center")

        title = tk.Label(card, text="MEMORY MAZE", fg=GOLD, bg=BG_BOT,
                         font=("Arial", 44, "bold"))
        title.pack(pady=(0, 20))

        # Difficulty row
        diff_label = tk.Label(card, text="Difficulty", fg=MUTED, bg=BG_BOT,
                              font=("Arial", 16, "bold"))
        diff_label.pack(pady=(0, 8))

        diff_row = tk.Frame(card, bg=BG_BOT)
        diff_row.pack(pady=(0, 18))

        for opt in ["EASY", "MEDIUM", "HARD"]:
            rb = tk.Radiobutton(
                diff_row,
                text=opt,
                value=opt,
                variable=self.app.difficulty,
                indicatoron=False,
                width=10,
                fg=TEXT,
                bg=BTN_DARK,
                selectcolor=BTN_ORANGE,
                activebackground=BTN_DARK,
                activeforeground=TEXT,
                font=("Arial", 14, "bold"),
                relief="flat",
                padx=10,
                pady=8
            )
            rb.pack(side="left", padx=8)

        # Buttons (green/orange/red)
        def make_btn(text, color, command):
            return tk.Button(
                card, text=text, command=command,
                bg=color, fg="#081018",
                font=("Arial", 18, "bold"),
                width=28, height=2,
                relief="flat",
                activebackground=color,
                activeforeground="#081018"
            )

        make_btn("START GAME", BTN_GREEN, lambda: self.app.show("GameFrame")).pack(pady=8)
        make_btn("SELECT DIFFICULTY", BTN_ORANGE, lambda: None).pack(pady=8)
        make_btn("EXIT", BTN_RED, self.app.destroy).pack(pady=8)

        hint = tk.Label(card, text="Prototype UI only (no real gameplay).",
                        fg=MUTED, bg=BG_BOT, font=("Arial", 12, "bold"))
        hint.pack(pady=(16, 0))


class GameFrame(tk.Frame):
    def __init__(self, parent, app: MemoryMazePrototype):
        super().__init__(parent, bg=BG_BOT)
        self.app = app

        bg = GradientCanvas(self, BG_TOP, BG_BOT)
        bg.pack(fill="both", expand=True)

        # Top HUD: Time left, Score right 
        self.time_lbl = tk.Label(bg, text="Time: 00:00", fg=TEXT, bg=BG_TOP,
                                 font=("Arial", 18, "bold"))
        self.time_lbl.place(x=30, y=20)

        self.score_lbl = tk.Label(bg, text="Score: 0", fg=TEXT, bg=BG_TOP,
                                  font=("Arial", 18, "bold"))
        self.score_lbl.place(x=WINDOW_W - 200, y=20)

        self.diff_lbl = tk.Label(bg, text="Difficulty: EASY", fg=MUTED, bg=BG_TOP,
                                 font=("Arial", 12, "bold"))
        self.diff_lbl.place(x=30, y=52)

        # Maze frame
        frame = tk.Frame(bg, bg=MAZE_BORDER)
        frame.place(relx=0.5, rely=0.42, anchor="center", width=980, height=420)

        inner = tk.Frame(frame, bg=MAZE_BG)
        inner.place(x=10, y=10, width=960, height=400)

        # Static maze drawing canvas
        self.canvas = tk.Canvas(inner, bg=MAZE_BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Bottom power-up indicator area (UI only)
        pu = tk.Frame(bg, bg=BG_BOT)
        pu.place(relx=0.5, rely=0.84, anchor="center")

        tk.Label(pu, text="Power-ups:", fg=MUTED, bg=BG_BOT,
                 font=("Arial", 14, "bold")).pack(side="left", padx=(0, 10))

        for name in ["Shield", "Boost", "Freeze"]:
            chip = tk.Label(pu, text=name, fg=TEXT, bg=BTN_DARK,
                            font=("Arial", 12, "bold"), padx=10, pady=6)
            chip.pack(side="left", padx=8)

        # Controls row
        controls = tk.Frame(bg, bg=BG_BOT)
        controls.place(relx=0.5, rely=0.93, anchor="center")

        tk.Button(controls, text="Finish (Player Win)", bg=BTN_GREEN, fg="#081018",
                  font=("Arial", 12, "bold"), relief="flat",
                  command=lambda: self.app.finish_game("PLAYER")).pack(side="left", padx=8)

        tk.Button(controls, text="Finish (AI Win)", bg=BTN_RED, fg="#081018",
                  font=("Arial", 12, "bold"), relief="flat",
                  command=lambda: self.app.finish_game("AI")).pack(side="left", padx=8)

        tk.Button(controls, text="Back to Menu", bg=BTN_DARK, fg=TEXT,
                  font=("Arial", 12, "bold"), relief="flat",
                  command=lambda: self.app.show("MainMenuFrame")).pack(side="left", padx=8)

        # Draw initial static maze
        self.bind("<Configure>", lambda e: self.draw_static_maze())

    def refresh_labels(self):
        self.diff_lbl.config(text=f"Difficulty: {self.app.difficulty.get()}")
        self.score_lbl.config(text=f"Score: {self.app.score}")
        self.time_lbl.config(text=f"Time: {self.app.get_elapsed_time_str()}")
        self.draw_static_maze()

    def tick(self):
        # prototype demo: score increases with time
        if self.app.timer_running:
            self.app.score += 1
            self.refresh_labels()
            self.after(1000, self.tick)

    def draw_static_maze(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 10 or h < 10:
            return

        rows, cols = 13, 29  # static representation
        cell = min(w // cols, h // rows)
        ox = (w - cell * cols) // 2
        oy = (h - cell * rows) // 2

        # A simple static pattern maze (walls)
        # 1=wall, 0=path
        grid = [[0]*cols for _ in range(rows)]
        for r in range(rows):
            for c2 in range(cols):
                if r in (0, rows-1) or c2 in (0, cols-1):
                    grid[r][c2] = 1
        # add some internal walls
        for r in range(2, rows-2, 2):
            for c2 in range(2, cols-2):
                if (c2 + r) % 3 == 0:
                    grid[r][c2] = 1
        for c2 in range(3, cols-3, 4):
            for r in range(1, rows-1):
                if r % 3 != 0:
                    grid[r][c2] = 1

        # draw walls
        for r in range(rows):
            for c2 in range(cols):
                if grid[r][c2] == 1:
                    x1 = ox + c2 * cell
                    y1 = oy + r * cell
                    c.create_rectangle(x1, y1, x1+cell, y1+cell, fill=MAZE_WALL, outline="")

        # labels (Player / AI / Exit) 
        c.create_text(ox + 120, oy + (rows*cell)//2 - 40, text="Player", fill=TEXT, font=("Arial", 16, "bold"))
        c.create_text(ox + cols*cell - 220, oy + (rows*cell)//2 - 40, text="AI", fill=TEXT, font=("Arial", 16, "bold"))
        c.create_text(ox + cols*cell - 90, oy + (rows*cell)//2 - 40, text="Exit", fill=TEXT, font=("Arial", 16, "bold"))

        # icons positions (static)
        px, py = ox + 4*cell + cell//2, oy + 2*cell + cell//2
        ax, ay = ox + (cols-6)*cell + cell//2, oy + 2*cell + cell//2
        ex, ey = ox + (cols-3)*cell + cell//2, oy + (rows-3)*cell + cell//2

        # player circle
        c.create_oval(px-12, py-12, px+12, py+12, fill=PLAYER_Y, outline="")
        # AI circle
        c.create_oval(ax-12, ay-12, ax+12, ay+12, fill=AI_R, outline="")
        # exit flag
        c.create_line(ex, ey-20, ex, ey+18, fill=FLAG_POLE, width=3)
        c.create_polygon(ex, ey-20, ex+22, ey-12, ex, ey-4, fill=FLAG_ORANGE, outline="")
        c.create_rectangle(ex-6, ey+14, ex+26, ey+22, fill=FLAG_GREEN, outline="")


class ResultFrame(tk.Frame):
    def __init__(self, parent, app: MemoryMazePrototype):
        super().__init__(parent, bg=BG_BOT)
        self.app = app

        bg = GradientCanvas(self, BG_TOP, BG_BOT)
        bg.pack(fill="both", expand=True)

        self.title1 = tk.Label(bg, text="CONGRATULATIONS!", fg=GOLD, bg=BG_BOT,
                               font=("Arial", 52, "bold"))
        self.title1.place(relx=0.5, rely=0.25, anchor="center")

        self.title2 = tk.Label(bg, text="You Win!", fg=GOLD, bg=BG_BOT,
                               font=("Arial", 38, "bold"))
        self.title2.place(relx=0.5, rely=0.35, anchor="center")

        self.time_lbl = tk.Label(bg, text="Time: 00:00", fg=TEXT, bg=BG_BOT,
                                 font=("Arial", 32, "bold"))
        self.time_lbl.place(relx=0.5, rely=0.48, anchor="center")

        self.score_lbl = tk.Label(bg, text="Score: 0", fg=TEXT, bg=BG_BOT,
                                  font=("Arial", 32, "bold"))
        self.score_lbl.place(relx=0.5, rely=0.58, anchor="center")

        self.play_btn = tk.Button(bg, text="PLAY AGAIN", bg=BTN_GREEN, fg="#081018",
                                  font=("Arial", 20, "bold"), width=26, height=2,
                                  relief="flat", command=lambda: self.app.show("GameFrame"))
        self.play_btn.place(relx=0.5, rely=0.75, anchor="center")

        self.menu_btn = tk.Button(bg, text="EXIT TO MAIN MENU", bg=BTN_DARK, fg=TEXT,
                                  font=("Arial", 14, "bold"), width=26, height=2,
                                  relief="flat", command=lambda: self.app.show("MainMenuFrame"))
        self.menu_btn.place(relx=0.5, rely=0.86, anchor="center")

    def set_result(self, winner: str, elapsed: str, score: int):
        if winner == "PLAYER":
            self.title1.config(text="CONGRATULATIONS!")
            self.title2.config(text="You Win!")
        else:
            self.title1.config(text="GAME OVER!")
            self.title2.config(text="AI Wins!")

        self.time_lbl.config(text=f"Time: {elapsed}")
        self.score_lbl.config(text=f"Score: {score}")


if __name__ == "__main__":
    app = MemoryMazePrototype()
    app.mainloop()