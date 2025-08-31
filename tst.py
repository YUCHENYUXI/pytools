# -*- coding: utf-8 -*-

### 脚本作用：
# 该脚本用于监控指定的学校官网招生页面，检查是否有关于补录、调剂、预调剂等关键词的信息。
# 主要功能：
# 1. 遍历用户配置的学校官网招生页面。
# 2. 对每个页面发起HTTP请求，获取页面内容。
# 3. 使用BeautifulSoup解析HTML内容，提取页面文本。
# 4. 检查文本中是否包含用户配置的关键词。
# 5. 如果找到匹配的关键词，打印包含关键词的页面URL。
# 6. 脚本会持续运行，间隔10分钟检查一次所有配置的页面。

import requests
from bs4 import BeautifulSoup
import time

# --- 用户配置区 START ---
# 在这里添加或修改你要监控的学校官网招生页面
# 示例:
# URL_LIST = [
#     'https://yz.pku.edu.cn/', # 北京大学研究生院
#     'https://www.tsinghua.edu.cn/chn/yjsjy/index.htm', # 清华大学研究生教育
#     'https://gs.fudan.edu.cn/yjszs/list.htm', # 复旦大学研究生招生网
# ]
URL_LIST = [
    'https://graduate.sysu.edu.cn/zsw/postgraduate', # 中山大学研究生招生网 - 硕士招生
    'https://seie.hit.edu.cn/zsjx/list.htm',
    # 'https://sai.sysu.edu.cn/search/all?keys=%E8%A1%A5',
]

# 在这里添加或修改你想搜索的关键词
KEYWORD_LIST = [
    '补录', '补', '调剂', '预调剂', '开放'
]
NOTKEYWORD_LIST = [
    '已录取', '已发放', '已结束', '已满额', '不再补录', '不再开放','补课','奖学金','补考','补习','补助','补贴','补偿','补发','补贴','补助金','补贴金','补偿金',
]
# --- 用户配置区 END ---

# 设置请求头，模拟浏览器访问，防止被部分网站拦截
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
}

def check_websites():
    """
    主函数，遍历所有网址并检查关键词。
    """
    print("--- 开始检测研究生推免补录信息 ---")
    any_found = False

    for url in URL_LIST:
        print(f"\n[检查中] 正在访问: {url}")
        try:
            # 发起网络请求，设置超时时间为10秒
            response = requests.get(url, headers=HEADERS, timeout=10)
            # 确保请求成功
            response.raise_for_status()
            
            # 自动检测并设置正确的编码
            response.encoding = response.apparent_encoding
            
            # 使用BeautifulSoup解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 获取网页标题
            page_title = soup.title.string.strip() if soup.title else "未能获取标题"
            
            # 获取网页所有文本内容，并按行分割
            page_text = soup.get_text()
            lines = [line.strip() for line in page_text.splitlines() if line.strip()]

            # 存储找到的关键词和对应行
            found_matches = {}

            # 遍历关键词列表
            for keyword in KEYWORD_LIST:
                lines_with_keyword = []
                # 遍历网页的每一行文本
                for line in lines:
                    if keyword in line:
                        flag = True
                        for not_keyword in NOTKEYWORD_LIST:
                            if not_keyword in line:
                                flag = False
                                break
                        if flag:
                            lines_with_keyword.append(line)

                # 如果找到了包含关键词的行，就记录下来
                if lines_with_keyword:
                    found_matches[keyword] = lines_with_keyword
            
            # 如果在此URL找到了任何匹配项，就格式化输出
            if found_matches:
                any_found = True
                print_results(page_title, url, found_matches)
            else:
                print("[未发现] 在此页面未找到指定关键词。")

        except requests.exceptions.RequestException as e:
            print(f"[错误] 访问 {url} 失败: {e}")
        except Exception as e:
            print(f"[未知错误] 处理 {url} 时发生错误: {e}")
        
        # 礼貌地等待1秒，避免对目标服务器造成过大压力
        time.sleep(0.1)

    if not any_found:
        print("\n--- 本轮检测完成，所有网站均未发现指定关键词。 ---")
    else:
        print("\n--- 检测完成，祝你申请顺利！ ---")


def print_results(title, url, matches):
    """
    格式化并打印找到的结果。
    """
    print("\n" + "="*80)
    print(f"🎉  [发现目标信息!] 🎉")
    print(f"标题: {title}")
    print(f"网址: {url}")
    print("-"*80)
    
    for keyword, lines in matches.items():
        print(f"关键词 '{keyword}' 匹配内容:")
        for line in lines:
            # 将找到的关键词高亮显示
            highlighted_line = line.replace(keyword, f"-->{keyword}<--")
            print(f"  - {highlighted_line}")
    
    print("="*80 + "\n")
    


if __name__ == '__main__':
    check_websites()
    end=input("输入任意键退出")
