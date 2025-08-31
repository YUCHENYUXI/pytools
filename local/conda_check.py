import os
import re
import sys

# 检查当前运行环境是否为 Windows
if sys.platform == "win32":
    import winreg
else:
    print("此脚本主要为 Windows 环境设计，注册表检查功能在非 Windows 系统上将跳过。")
    winreg = None

def search_file_for_patterns(filepath, patterns):
    """
    在给定文件中搜索指定的正则表达式模式。
    返回一个包含 (行号, 行内容) 的列表，用于匹配的行。
    """
    matches = []
    # 确保文件存在且可读
    if not os.path.exists(filepath) or not os.path.isfile(filepath):
        return matches

    # 尝试读取文件，忽略编码错误
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f, 1):
                for pattern in patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        matches.append((i, line.strip()))
                        break  # 找到一个模式即可，无需检查此行的其他模式
    except Exception:
        # 忽略无法读取的文件（例如权限问题或二进制文件）
        pass
    return matches

def check_registry_autorun(patterns):
    """
    检查 HKEY_CURRENT_USER\Software\Microsoft\Command Processor\AutoRun 注册表项
    是否存在指定模式。
    返回注册表值和任何匹配项。
    """
    if winreg is None:
        return None, []

    key_path = r"Software\Microsoft\Command Processor"
    value_name = "AutoRun"
    matches = []
    autorun_value = None

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            try:
                autorun_value, reg_type = winreg.QueryValueEx(key, value_name)
                if isinstance(autorun_value, str):
                    for pattern in patterns:
                        if re.search(pattern, autorun_value, re.IGNORECASE):
                            matches.append(autorun_value)
                            break
            except FileNotFoundError:
                # 值不存在
                pass
            except Exception:
                # 忽略读取值时可能出现的错误
                pass
    except FileNotFoundError:
        # 注册表键不存在
        pass
    except Exception:
        # 忽略打开注册表键时可能出现的错误
        pass
    return autorun_value, matches

# 定义要检查的文本文件路径
# 这些文件通常包含脚本或配置信息
files_to_check = [
    r"F:\apps\conda\Scripts\conda-script.py",
    r"F:\apps\conda\Scripts\conda-env-script.py",
    r"F:\apps\conda\condabin\conda.bat",
    r"F:\apps\conda\Library\bin\conda.bat",
    r"F:\apps\conda\condabin\_conda_activate.bat",
    r"F:\apps\conda\condabin\rename_tmp.bat",
    r"F:\apps\conda\condabin\conda_auto_activate.bat",
    r"F:\apps\conda\condabin\conda_hook.bat",
    r"F:\apps\conda\Scripts\activate.bat",
    r"F:\apps\conda\condabin\activate.bat",
    r"F:\apps\conda\condabin\deactivate.bat",
    r"F:\apps\conda\Scripts\activate",  # 可能没有文件扩展名
    r"F:\apps\conda\Scripts\deactivate",  # 可能没有文件扩展名
    r"F:\apps\conda\etc\profile.d\conda.sh",
    r"F:\apps\conda\etc\fish\conf.d\conda.fish",
    r"F:\apps\conda\shell\condabin\Conda.psm1",
    r"F:\apps\conda\shell\condabin\conda-hook.ps1",  # 报错文件本身，检查其内容是否有不一致
    r"F:\apps\conda\Lib\site-packages\xontrib\conda.xsh",
    r"F:\apps\conda\etc\profile.d\conda.csh",
    os.path.expanduser(r"~\Documents\PowerShell\profile.ps1"),  # 用户 PowerShell 配置文件
    os.path.expanduser(r"~\Documents\WindowsPowerShell\profile.ps1")  # 用户 Windows PowerShell 配置文件
]

# 定义要搜索的正则表达式模式
# 使用 re.escape 来处理路径中的特殊字符，并使用 '[\\\\/]' 来匹配正反斜杠
keyword_patterns = [
    re.escape(r"F:\apps\conda\Library\shell\condabin\conda-hook.ps1").replace(r"\\", r"[\\\\/]"),
    r"conda-hook\.ps1",  # 更通用的文件名匹配
    re.escape(r"conda\Library\shell").replace(r"\\", r"[\\\\/]"), # 检查相关路径
    r"conda activate tool-env" # 检查你希望激活的命令是否也在附近
]

print("开始检查可能导致问题的配置文件和注册表项...\n")

found_issues = False

# 检查文件
for file_path in files_to_check:
    matches = search_file_for_patterns(file_path, keyword_patterns)
    if matches:
        found_issues = True
        print(f"在文件 '{file_path}' 中发现匹配项:")
        for line_num, line_content in matches:
            print(f"  行 {line_num}: {line_content}")
        print("-" * 50)

# 检查注册表
autorun_value, reg_matches = check_registry_autorun(keyword_patterns)
if reg_matches:
    found_issues = True
    print(f"在注册表项 'HKEY_CURRENT_USER\\Software\\Microsoft\\Command Processor\\AutoRun' 中发现匹配项:")
    print(f"  AutoRun 值: {autorun_value}")
    print("-" * 50)
elif autorun_value:
    # 如果 AutoRun 值存在但未匹配特定关键词，也报告出来，可能包含其他相关配置
    print(f"注册表项 'HKEY_CURRENT_USER\\Software\\Microsoft\\Command Processor\\AutoRun' 存在，但未找到特定关键词。")
    print(f"  AutoRun 值: {autorun_value}")
    print("-" * 50)

if not found_issues:
    print("在检查的文件和注册表项中未发现与 'conda-hook.ps1' 或相关路径直接匹配的行。")
    print("这可能意味着问题存在于 VS Code 的内部配置 (settings.json) 或其他未在此脚本中检查的启动脚本中。")

print("\n**重要提示**: 根据您描述的原始问题，最常见的解决方案是检查并修改 VS Code 的用户或工作区 `settings.json` 文件。")
print("具体来说，请查找 `\"terminal.integrated.profiles.windows\"` 部分，并检查其中 PowerShell 配置的 `\"args\"` 数组。")
print("您需要从中移除或修改任何包含 `'F:\\apps\\conda\\Library\\shell\\condabin\\conda-hook.ps1'` 的命令行参数。")
print("例如，如果您的 `args` 数组包含类似 `\"& 'F:\\apps\\conda\\Library\\shell\\condabin\\conda-hook.ps1' ; conda activate 'base'\"` 的内容，")
print("您可以尝试将其修改为更简洁的命令，如 `\"conda activate tool-env\"`，或者如果 VS Code 的 Python 扩展能够自动激活环境，甚至可以将其留空。")