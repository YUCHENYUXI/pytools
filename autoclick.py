### 作用：
# 该脚本用于在全屏窗口中标记多个点击位置，然后在3秒后自动点击这些位置。
# 主要功能：
# 1. 打开全屏窗口。
# 2. 鼠标点击位置会在窗口中标记为红点。
# 3. 点击窗口任意位置添加标记点，点击Enter键结束标记。
# 4. 3秒后自动点击所有标记位置。

import tkinter as tk
import threading
import time
from pynput.mouse import Controller, Button

mouse = Controller()
click_positions = []

# 标记点的 GUI 窗口
def create_gui():
    def mark_point(event):
        # 获取鼠标点击相对窗口的位置，并转换为屏幕绝对位置
        x = event.x_root
        y = event.y_root
        click_positions.append((x, y))
        canvas.create_oval(event.x - 5, event.y - 5, event.x + 5, event.y + 5, fill='red')

    def on_enter(event=None):
        root.destroy()  # 关闭窗口，继续执行点击操作

    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.attributes('-alpha', 0.3)
    root.configure(bg='black')
    canvas = tk.Canvas(root, bg='black')
    canvas.pack(fill=tk.BOTH, expand=True)

    canvas.bind("<Button-1>", mark_point)
    root.bind("<Return>", on_enter)
    root.mainloop()

# 点击任务
def perform_clicks():
    time.sleep(3)  # 等待3秒
    threads = []

    def click_at(pos):
        mouse.position = pos
        mouse.press(Button.left)
        mouse.release(Button.left)

    for pos in click_positions:
        click_at(pos)


# 主流程
if __name__ == "__main__":
    create_gui()
    print(f"将在3秒后点击这些位置：{click_positions}")
    perform_clicks()
    print("点击完成。")
