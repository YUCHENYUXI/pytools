### 摘要
# 该脚本用于使用Deepseek模型的Tokenizer对文本进行编码。
# 主要功能：
# 1. 加载Deepseek模型的Tokenizer。
# 2. 对输入的文本进行编码。
# 3. 打印编码结果。

# 安装依赖：
# pip3 install transformers
# python3 deepseek_tokenizer.py
import transformers

chat_tokenizer_dir = "./"

tokenizer = transformers.AutoTokenizer.from_pretrained( 
        chat_tokenizer_dir, trust_remote_code=True
        )

result = tokenizer.encode("Hello!")
print(result)
