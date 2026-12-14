"""Minimal DeepSeek example: request the model, emit thresholded output with SentiFlow."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from sentiflow import SentenceStream, Window, strategies

# Exported environment variables take precedence over the repository-root .env.
load_dotenv()

# 1. Request the model: streaming returns token fragments, not sentences.
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
)
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "Describe Hangzhou in three sentences."}],
    stream=True,
)

# 2. Threshold output: window_hybrid ignores punctuation and uses the first trigger.
stream = SentenceStream("window_hybrid")
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("Model output: " + sentence)

# 3. Trailing output: flush() releases the rest that never reached the threshold.
for sentence in stream.flush():
    print("Trailing: " + sentence)

# 4. Custom thresholds: derive from the preset and set 20 chars, 10 tokens, 20 ms.
custom = strategies.window_hybrid.replace(window=Window(chars=20, tokens=10, max_wait=0.02))
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "Describe Hangzhou in three sentences."}],
    stream=True,
)
stream = SentenceStream(custom)
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("Model output: " + sentence)

# 5. Trailing output: flush() releases the rest that no dimension triggered.
for sentence in stream.flush():
    print("Trailing: " + sentence)
