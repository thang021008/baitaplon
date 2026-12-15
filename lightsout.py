import random
import time
import tkinter as tk
from tkinter import messagebox

SIZES = [5, 10, 12, 18]
SCRAMBLE = {5: 10, 10: 20, 12: 40, 18: 70}
BOARD_PX = 480
BG, OFF, ON, HINT = "#11142a", "#262b50", "#ffbe3b", "#6ea0ff"

n = 5
grid = []
sol = []
start = []
start_sol = []
history = []
moves = 0
won = False
hint_cell = -1
t0 = None
timer_id = None

def toggle(g, i):
    h, c = divmod(i, n) #divmod trả về thương và số dư khi chia h cho c, ở đây h là hàng, c là cột
    if self_toggle.get():
        g[i] ^= 1
    if h > 0: g[i - n] ^= 1
    if h < n - 1: g[i + n] ^= 1
    if c > 0: g[i - 1] ^= 1
    if c < n - 1: g[i + 1] ^= 1

def set_level(s):
    global n
    n = s
    new_game()

def new_game():
    global grid, sol, start, start_sol
    for s, nut in level_btns.items():
        nut.config(relief="sunken" if s == n else "raised",
                   font=("Arial", 10, "bold" if s == n else "normal"))
    grid = [0] * (n * n)
    sol = [0] * (n * n)
    presses = 0

    while presses < SCRAMBLE[n] or not any(grid):
        i = random.randrange(n * n) #chọn ngẫu nhiên một ô trong bảng từ 0 đến n*n-1
        toggle(grid, i)
        sol[i] ^= 1
        presses += 1
    start, start_sol = grid[:], sol[:]
    reset()

def reset():
    global grid, sol, history, moves, won, hint_cell, t0, timer_id
    grid = start[:]
    sol = start_sol[:]
    history = []
    moves = 0
    won = False
    hint_cell = -1
    t0 = None
    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None
    lbl_time.config(text="Thời gian: 0:00")
    draw()

def press(i):
    global moves, won, hint_cell, t0
    if won:
        return
    if t0 is None:
        t0 = time.time()
        tick()
    toggle(grid, i)
    sol[i] ^= 1
    history.append(i)
    moves += 1
    hint_cell = -1
    draw()
    if not any(grid):
        won = True
        if timer_id:
            root.after_cancel(timer_id)
        messagebox.showinfo("Chiến thắng!",
                            f"Bạn đã thắng màn {n}×{n} với {moves} nước đi, "
                            f"thời gian {lbl_time.cget('text')[11:]}.")

def undo():
    global moves, won, hint_cell
    if not history or won:
        return
    i = history.pop()  #pop lấy phần tử cuối cùng trong danh sách history
    toggle(grid, i)
    sol[i] ^= 1
    moves -= 1
    hint_cell = -1
    draw()

def hint():
    global hint_cell
    if won:
        return
    hint_cell = sol.index(1) if 1 in sol else -1 #index trả về vị trí đầu tiên của phần tử trong danh sách, nếu không có trả về -1
    draw()

def tick():
    global timer_id
    s = int(time.time() - t0)
    lbl_time.config(text=f"Thời gian: {s // 60}:{s % 60:02d}")
    timer_id = root.after(1000, tick)

def on_click(e):
    cs = BOARD_PX / n
    c, h = int(e.x // cs), int(e.y // cs)
    if 0 <= h < n and 0 <= c < n:
        press(h * n + c)

def draw():
    canvas.delete("all")
    cs = BOARD_PX / n
    kcv = 3
    for i, v in enumerate(grid): #enumerate trả về cả chỉ số và giá trị của phần tử trong danh sách grid
        h, c = divmod(i, n)
        x, y = c * cs, h * cs
        canvas.create_rectangle(x + kcv, y + kcv, x + cs - kcv, y + cs - kcv,
                                fill=ON if v else OFF, outline="")
        if i == hint_cell:
            canvas.create_rectangle(x + 1, y + 1, x + cs - 1, y + cs - 1,
                                    outline=HINT, width=3)
    lbl_moves.config(text=f"Nước đi: {moves}")
    lbl_lit.config(text=f"Đèn sáng: {sum(grid)}")

root = tk.Tk()
root.title("Lights Out")
root.configure(bg=BG)
root.resizable(False, False)
self_toggle = tk.BooleanVar(value=False)

top = tk.Frame(root, bg=BG)
top.pack(padx=12, pady=(12, 6))
level_btns = {}
for s in SIZES:
    b = tk.Button(top, text=f"{s}×{s}", width=7, command=lambda s=s: set_level(s))
    b.pack(side="left", padx=4)
    level_btns[s] = b

info = tk.Frame(root, bg=BG)
info.pack(pady=4)
lbl_moves = tk.Label(info, bg=BG, fg="white", font=("Arial", 12))
lbl_time = tk.Label(info, bg=BG, fg="white", font=("Arial", 12))
lbl_lit = tk.Label(info, bg=BG, fg="white", font=("Arial", 12))
for w in (lbl_moves, lbl_time, lbl_lit):
    w.pack(side="left", padx=10)

canvas = tk.Canvas(root, width=BOARD_PX, height=BOARD_PX, bg=BG, highlightthickness=0)
canvas.pack(padx=12, pady=6)
canvas.bind("<Button-1>", on_click)

ctl = tk.Frame(root, bg=BG)
ctl.pack(pady=(4, 12))
tk.Button(ctl, text="Ván mới", command=new_game).pack(side="left", padx=4)
tk.Button(ctl, text="Chơi lại", command=reset).pack(side="left", padx=4)
tk.Button(ctl, text="Hoàn tác", command=undo).pack(side="left", padx=4)
tk.Button(ctl, text="Gợi ý", command=hint).pack(side="left", padx=4)
tk.Checkbutton(ctl, text="Đảo cả ô được bấm", variable=self_toggle,
               command=new_game, bg=BG, fg="white", selectcolor=OFF,
               activebackground=BG, activeforeground="white").pack(side="left", padx=8)

new_game()
root.mainloop()
