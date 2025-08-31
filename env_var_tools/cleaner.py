import os
import winreg
import ctypes
## 摘要
# 该脚本用于清理Windows环境变量中的无效路径。
# 主要功能：
# 1. 检查用户环境变量和系统环境变量中的路径是否有效。
# 2. 识别无效路径（如不存在的目录）。
# 3. 提示用户是否删除无效路径。
# 4. 保存更新后的环境变量。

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

def find_invalid_paths(env_vars):
    invalid = {}
    for key, value in env_vars.items():
        # 只处理可能是路径的变量
        if isinstance(value, str) and (':' in value or '\\' in value):
            paths = value.split(';')
            invalid_paths = [p for p in paths if p and not os.path.exists(os.path.expandvars(p.strip()))]
            if invalid_paths:
                invalid[key] = invalid_paths
    return invalid

def prompt_user_for_removal(env_vars, scope='user'):
    updated_vars = {}
    for key, bad_paths in env_vars.items():
        print(f"\n环境变量 '{key}' 中的无效路径:")
        original = get_env_vars(scope).get(key, "")
        paths = original.split(';')
        valid_paths = []

        for p in paths:
            if p.strip() in bad_paths:
                choice = input(f"    删除无效路径 '{p}'? [y/N]: ").strip().lower()
                if choice == 'y':
                    continue
            valid_paths.append(p.strip())

        updated_value = ';'.join(valid_paths).strip(';')
        updated_vars[key] = updated_value
    return updated_vars

def save_env_vars(updated_vars, scope='user'):
    root = winreg.HKEY_CURRENT_USER if scope == 'user' else winreg.HKEY_LOCAL_MACHINE
    subkey = r'Environment' if scope == 'user' else r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'

    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
            for k, v in updated_vars.items():
                winreg.SetValueEx(key, k, 0, winreg.REG_EXPAND_SZ, v)
                print(f"✅ 已更新环境变量: {k}")
    except Exception as e:
        print(f"❌ 写入环境变量失败: {e}")

def main():
    if not is_admin():
        print("⚠️ 建议使用管理员权限运行以修改系统环境变量。")

    for scope in ['user', 'system']:
        print(f"\n🔍 检查 {scope} 环境变量...")
        env_vars = get_env_vars(scope)
        invalid = find_invalid_paths(env_vars)
        if not invalid:
            print("✅ 没有发现无效路径。")
            continue

        updated = prompt_user_for_removal(invalid, scope)
        if updated:
            save_env_vars(updated, scope)

if __name__ == "__main__":
    print("attention! this script will modify your environment variables, please make sure you know what you are doing.")
    print("attention! without admin permission, one can just preview invalid sys_env_vars! Manual modification is required.")
    main()
