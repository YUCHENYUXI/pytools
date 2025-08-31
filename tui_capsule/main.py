import json
from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static

class TimeCapsuleApp(App):
    """一个使用TUI构建的番茄钟和任务管理应用。"""

    # 设置应用的标题
    TITLE = "Time Capsule"
    # 设置应用的子标题
    SUB_TITLE = "专注每一刻"

    def __init__(self):
        super().__init__()
        self.config = self.load_config()

    def load_config(self) -> dict:
        """加载用户的配置文件。"""
        config_path = Path("config.json")
        if not config_path.exists():
            # 在实际应用中，这里应该创建一个默认配置
            return {} 
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def compose(self) -> ComposeResult:
        """创建应用的子组件（UI布局）。"""
        yield Header()
        
        # 从加载的配置中获取座右铭
        motto = self.config.get("user_profile", {}).get("motto", "一个伟大的旅程，始于足下。")
        yield Static(motto, id="motto")

        yield Footer()

if __name__ == "__main__":
    app = TimeCapsuleApp()
    app.run()



# import ...: 我们从 textual 库导入了核心的 App 类和几个基础的UI组件 (Header, Footer, Static)。
# TimeCapsuleApp(App): 这是我们的主应用类，它继承了Textual的 App，所有的功能都将围绕它构建。
# __init__ 和 load_config: 当应用一被创建 (app = TimeCapsuleApp())，它就会立刻调用 load_config 方法去读取 config.json 文件，并把结果存放在 self.config 变量中，供整个应用随时使用。
# compose(self) -> ComposeResult: 这是Textual的核心方法之一。它定义了应用的UI布局。yield 关键字在这里的作用是“产出”一个UI组件。我们依次产出了一个顶部标题栏、一个用于显示座右铭的静态文本框和一个底部快捷键栏。
# if __name__ == "__main__":: 这是Python程序的标准入口。它创建了我们应用的一个实例并调用 .run() 方法，让TUI界面真正地运行起来。