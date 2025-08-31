import os
import hashlib

# 介绍：
# 原理功能目的:
# 该脚本用于在指定目录下查找与目标文件内容相同的所有文件。
# 主要功能：
# 1. 计算目标文件的哈希值。
# 2. 遍历指定目录下的所有文件，计算每个文件的哈希值。
# 3. 对比文件哈希值，找到与目标文件内容相同的文件。
# 4. 输出找到的所有相同文件的路径。
# 使用方法：
# 1. 确保已安装Python环境。
# 2. 将目标文件路径和搜索目录路径替换到脚本中的 `target_file` 和 `search_path` 变量。
# 3. 运行脚本，即可在指定目录下查找与目标文件内容相同的文件。

def get_file_hash(file_path, algorithm='sha256', chunk_size=8192):
    """计算文件的哈希值，支持多种哈希算法"""
    hash_func = hashlib.new(algorithm)
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except Exception as e:
        print(f"无法读取文件 {file_path}: {e}")
        return None


def find_duplicate_files(target_file, search_path, algorithm='sha256'):
    """查找与目标文件相同内容的文件"""
    if not os.path.isfile(target_file):
        print(f"错误: {target_file} 不是一个有效的文件。")
        return []

    target_hash = get_file_hash(target_file, algorithm)
    if target_hash is None:
        return []

    duplicates = []
    for root, _, files in os.walk(search_path):
        for file in files:
            file_path = os.path.join(root, file)
            if file_path == target_file:
                continue  # 跳过自身

            file_hash = get_file_hash(file_path, algorithm)
            if file_hash == target_hash:
                duplicates.append(file_path)

    return duplicates


if __name__ == "__main__":
    target_file = r"P:\PAR\pad_mars_dataset\pad_mars_dataset\0001C1T00010001C1T0001F001.jpg"  # 目标文件路径
    search_path = r"P:\PAR\pad_mars_dataset"  # 需要搜索的目录

    duplicates = find_duplicate_files(target_file, search_path)
    if duplicates:
        print("找到相同的文件:")
        for dup in duplicates:
            print(dup)
    else:
        print("未找到相同的文件。")
