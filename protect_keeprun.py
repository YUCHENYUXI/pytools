import ctypes
import win32gui
import win32con
import time
import sys
import win32gui
import win32con
import threading
import time
# 程序简介
# 该脚本用于防止系统进入休眠状态，同时在渲染任务完成后关闭显示器以保护OLED屏幕。
# 主要功能：
# 1. 防止系统进入休眠状态。
# 2. 在渲染任务完成后，在5秒后关闭显示器信号。
# 3. 提供用户手动中断的方式，以确保渲染任务能够正常完成。

# 定义Windows API常量
# --- 防止系统休眠所需 ---
# ES_CONTINUOUS: 通知系统，状态应保持有效，直到下一次调用SetThreadExecutionState
# ES_SYSTEM_REQUIRED: 强制系统处于工作状态，阻止系统进入睡眠
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001

# --- 控制显示器电源所需 ---
# HWND_BROADCAST: 消息将发送到系统中的所有顶级窗口
# WM_SYSCOMMAND: 系统命令消息
# SC_MONITORPOWER: 显示器电源相关的系统命令
# 参数: 2 -> 关闭显示器; -1 -> 开启显示器; 1 -> 低功耗模式
HWND_BROADCAST = 0xFFFF
WM_SYSCOMMAND = 0x0112
SC_MONITORPOWER = 0xF170
MONITOR_OFF = 2
MONITOR_ON = -1
MAX_TRY_TIME = 30

def turn_off_monitor_async(try_time: int):
    """
    在单独的线程中执行关闭显示器的操作。
    """
    print("[操作] 正在异步关闭显示器...")
    if try_time > MAX_TRY_TIME:
        print(f"[错误] 关闭显示器命令发送失败，次数已经超出: {try_time}")
        return
    
    try:
        win32gui.SendMessage(win32con.HWND_BROADCAST, win32con.WM_SYSCOMMAND, win32con.SC_MONITORPOWER, 2)
        print("[操作] 关闭显示器命令已发送。")
    except Exception as e:
        print(f"[错误] 发送关闭显示器命令时发生错误: {e}")


def main():
    """
    主函数，用于执行防止休眠和关闭显示器的逻辑。
    """
    try_time = 0
    try:
        print("--- Premiere Pro 渲染助手已启动 ---")
        print("此脚本将执行以下操作:")
        print("1. 防止电脑进入休眠状态。")
        print("2. 在5秒后关闭显示器信号以保护OLED屏幕。")
        print("\n重要提示:")
        print(" - 渲染任务应在后台正常进行。")
        print(" - 要想恢复正常并重新点亮屏幕，请在此窗口按 CTRL+C。")
        print("-----------------------------------------")

        # 步骤1: 通知Windows阻止系统休眠
        print("\n[状态] 防止系统休眠已激活...")
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)

        # 步骤2: 倒计时并关闭显示器
        for i in range(5, 0, -1):
            sys.stdout.write(f"\r[操作] 将在 {i} 秒后关闭显示器...")
            sys.stdout.flush()
            time.sleep(1)
        
        print("\n[操作] 正在关闭显示器...")
        # 创建一个新线程来执行关闭显示器的函数
        try_time += 1
        monitor_thread = threading.Thread(target=turn_off_monitor_async, args=(try_time,))
        monitor_thread.daemon = True
        monitor_thread.start()

        time.sleep(1)

        # 步骤3: 持续运行，直到用户手动中断
        print("[状态] 脚本正在后台运行，请勿关闭此窗口。按 CTRL+C 退出并恢复屏幕。")
        while True:
            time.sleep(3600) # 脚本在此长时间休眠，以降低CPU占用，实际的防休眠由API调用维持

    except KeyboardInterrupt:
        # 当用户按下 CTRL+C 时，执行清理操作
        print("\n\n[操作] 接收到退出指令 (CTRL+C)。")
        def reopen_monitor():
            win32gui.SendMessage(HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, MONITOR_ON)

            
        # 步骤4: 恢复显示器
        print("[操作] 正在重新开启显示器...")
        reopener = threading.Thread(target=reopen_monitor)
        reopener.daemon = True
        reopener.start()

        time.sleep(1) # 等待显示器响应

        # 步骤5: 恢复系统的正常休眠策略
        print("[状态] 恢复系统正常休眠策略...")
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
        
        print("--- 渲染助手已安全退出 ---")

if __name__ == "__main__":
    main()