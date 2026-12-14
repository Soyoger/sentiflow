"""最小 DeepSeek 示例：请求大模型，用 SentiFlow 按句输出。"""

import os

from dotenv import load_dotenv
from openai import OpenAI

from sentiflow import SentenceStream

# 已导出的环境变量优先于仓库根目录的 .env。
load_dotenv()

# 1. 请求大模型：流式返回的是 token 片段，不是句子。
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
)
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "使用MarkDown格式，300字以内，介绍杭州。"}],
    stream=True,
)

# 2. 自然句输出：把每个片段喂给 SentiFlow，standard_markdown 策略剥离 Markdown 并豁免缩写。
stream = SentenceStream("standard_markdown")
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("模型输出： " + sentence)

# 3. 尾句：flush() 输出末尾没有标点的残句。
for sentence in stream.flush():
    print("尾句： " + sentence)
