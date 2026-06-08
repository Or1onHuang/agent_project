# app.py (V1.1 - 安全正式版)
import os
from dotenv import load_dotenv, find_dotenv

# 加载 .env 文件中的环境变量
load_dotenv(find_dotenv())

# 1. 导入需要的库
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from datetime import datetime
from tavily import TavilyClient

# 2. 定义你的第一个"工具"
@tool
def get_current_weather(location: str) -> str:
    """获取一个城市的当前天气。"""
    return f"{location}的天气是晴天，温度25°C。"

@tool
def get_current_time() -> str:
    """获取当前日期和时间。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def search_web(query: str) -> str:
    """搜索互联网，获取最新信息。当用户询问新闻、事实、实时数据时使用。"""
    tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    response = tavily.search(query, max_results=3)
    results = response.get("results", [])
    if not results:
        return "没有找到相关信息。"
    return "\n".join([f"- {r['title']}: {r['content']}" for r in results])

# 3. 初始化 DeepSeek 大模型
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1"
)

# 4. 把工具放进工具箱
tools = [get_current_weather , get_current_time , search_web]

# 5. 设置提示词模板
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个有用的助手。"),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# 6. 创建 Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=3,
    handle_parsing_errors=True
)

# 7. 测试你的 Agent
if __name__ == "__main__":
    print("Agent 已启动！")
    user_question = "帮我查一下杭州的天气怎么样 , 再告诉我几点了 , 然后搜一下今天有什么科技新闻"
    response = agent_executor.invoke({"input": user_question})
    print("\nAgent 最终回答：", response["output"])
    