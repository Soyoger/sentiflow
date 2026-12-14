"""Minimal DeepSeek example: request the model, emit sentences with SentiFlow."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from sentiflow import SentenceStream

# Exported environment variables take precedence over the repository-root .env.
load_dotenv()

# 1. Request the model: streaming returns token fragments, not sentences.
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
)
response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    messages=[{"role": "user", "content": "Using Markdown, under 300 words, describe Hangzhou."}],
    stream=True,
)

# 2. Complete sentences: feed each fragment to SentiFlow; standard_markdown strips Markdown.
stream = SentenceStream("standard_markdown")
for chunk in response:
    token = chunk.choices[0].delta.content or ""
    for sentence in stream.feed(token):
        print("Model output: " + sentence)

# 3. Trailing sentence: flush() releases the fragment that never reached punctuation.
for sentence in stream.flush():
    print("Trailing: " + sentence)
