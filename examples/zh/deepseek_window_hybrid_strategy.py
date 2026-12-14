"""最小 DeepSeek 示例：请求大模型，用 SentiFlow 按阈值输出。"""

import os

from dotenv import load_dotenv
from openai import OpenAI

from sentiflow import SentenceStream, Window, strategies

# 已导出的环境变量优先于仓库根目录的 .env。
load_dotenv()

# 1. 请求大模型：流式返回的是 token 片段，不是句子。
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
)
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "用三句话介绍杭州。"}],
    stream=True,
)

# 2. 阈值输出：window_hybrid 策略不看标点，由最先触发的维度输出。
stream = SentenceStream("window_hybrid")
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("模型输出： " + sentence)

# 3. 尾句：flush() 输出未达到阈值的剩余内容。
for sentence in stream.flush():
    print("尾句： " + sentence)

# 4. 自定义阈值：基于预设派生，把窗口改成 20 字、10 个 token、累计 20 毫秒。
custom = strategies.window_hybrid.replace(window=Window(chars=20, tokens=10, max_wait=0.02))
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "用三句话介绍杭州。"}],
    stream=True,
)
stream = SentenceStream(custom)
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("模型输出： " + sentence)

# 5. 尾句：flush() 输出三个维度都未触发的剩余内容。
for sentence in stream.flush():
    print("尾句： " + sentence)
