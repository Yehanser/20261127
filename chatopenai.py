import openai
from langchain_openai import ChatOpenAI

model = ChatOpenAI(
    model="qwen3.5:4b",
    api_key="ollama",
    base_url="http://127.0.0.1:11434/v1",
    extra_body={"enable_thinking":False}
)

res = model.invoke("什么是微调")
print(res) 