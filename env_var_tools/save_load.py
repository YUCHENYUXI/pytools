### 摘要：
# 该脚本用于备份和恢复Windows环境变量。
# 主要功能：
# 1. 备份当前用户或系统环境变量到JSON文件。
# 2. 从JSON文件恢复环境变量。
# 3. 支持用户环境变量和系统环境变量的备份和恢复。

import os
import json
import winreg
import datetime
import ctypes

BACKUP_DIR = "env_backups"
os.makedirs(BACKUP_DIR, exist_ok=True)

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def get_env_vars(scope='user'):
    root = winreg.HKEY_CURRENT_USER if scope == 'user' else winreg.HKEY_LOCAL_MACHINE
    subkey = r'Environment' if scope == 'user' else r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'
    env_vars = {}
    try:
        with winreg.OpenKey(root, subkey) as key:
            for i in range(0, winreg.QueryInfoKey(key)[1]):
                name, value, _ = winreg.EnumValue(key, i)
                env_vars[name] = value
    except Exception as e:
        print(f"读取{scope}环境变量失败: {e}")
    return env_vars

def save_backup(env_vars, scope='user'):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{scope}_env_backup_{timestamp}.json"
    path = os.path.join(BACKUP_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(env_vars, f, indent=2, ensure_ascii=False)
    print(f"✅ 环境变量已备份到: {path}")

def load_backup_file():
    backups = sorted([f for f in os.listdir(BACKUP_DIR) if f.endswith('.json')])
    if not backups:
        print("❌ 没有可用的备份文件。")
        return None

    print("\n可用的备份文件：")
    for i, f in enumerate(backups):
        print(f"{i + 1}. {f}")
    choice = input("选择要恢复的备份编号: ").strip()
    try:
        idx = int(choice) - 1
        filepath = os.path.join(BACKUP_DIR, backups[idx])
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        print("❌ 选择无效")
        return None

def restore_env_vars(backup_data, scope='user'):
    if not backup_data:
        return
    current = get_env_vars(scope)
    changes = {}

    for k, v in backup_data.items():
        if current.get(k) != v:
            print(f"\n变量: {k}")
            print(f"  当前值: {current.get(k)}")
            print(f"  备份值: {v}")
            confirm = input("是否恢复此变量？[y/N]: ").strip().lower()
            if confirm == 'y':
                changes[k] = v

    if not changes:
        print("无变更。")
        return

    root = winreg.HKEY_CURRENT_USER if scope == 'user' else winreg.HKEY_LOCAL_MACHINE
    subkey = r'Environment' if scope == 'user' else r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'

    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
            for k, v in changes.items():
                winreg.SetValueEx(key, k, 0, winreg.REG_EXPAND_SZ, v)
                print(f"✅ 已恢复变量: {k}")
    except Exception as e:
        print(f"❌ 写入失败: {e}")

def main():
    print("📌 选择操作：")
    print("1. 备份环境变量")
    print("2. 恢复环境变量")
    choice = input("输入 1 或 2: ").strip()

    if choice not in ['1', '2']:
        print("❌ 输入无效")
        return

    scope = input("应用范围 (user/system): ").strip().lower()
    if scope not in ['user', 'system']:
        print("❌ 范围无效，只能是 'user' 或 'system'")
        return

    if choice == '1':
        vars = get_env_vars(scope)
        save_backup(vars, scope)
    elif choice == '2':
        if scope == 'system' and not is_admin():
            print("❗ 恢复系统变量需要管理员权限。")
            return
        data = load_backup_file()
        restore_env_vars(data, scope)

if __name__ == '__main__':
    main()
