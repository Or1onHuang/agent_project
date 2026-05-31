import requests
from openai import OpenAI

# 请在这里填入你的 DeepSeek API Key
DEEPSEEK_API_KEY = "sk-10e9d9ed30554c07b19473737e0be741"  # ← 替换成你自己的

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

def get_weather(city_name):
    """获取天气"""
    url = f"https://wttr.in/{city_name}?format=%C+%t"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.text.strip()
        return f"无法获取{city_name}的天气"
    except Exception as e:
        return f"查询出错：{e}"

def agent(user_input):
    """Agent主函数"""
    # 检查是否问天气
    if any(kw in user_input for kw in ["天气", "温度", "下雨", "晴天"]):
        city = user_input
        for kw in ["天气", "温度", "下雨", "晴天", "怎么样"]:
            city = city.replace(kw, "")
        city = city.strip()
        
        if city:
            weather = get_weather(city)
            return f"🌤️ {city}：{weather}"
        return "请问你想查哪个城市的天气？"
    
    # 其他问题调用大模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是友好的AI助手，用中文回答。"},
            {"role": "user", "content": user_input}
        ]
    )
    return response.choices[0].message.content

# 运行Agent
if __name__ == "__main__":
    print("🤖 AI Agent已启动！")
    print("试试问：北京天气怎么样？")
    print("输入 exit 退出\n")
    
    while True:
        text = input("你：")
        if text.lower() == "exit":
            print("再见！")
            break
        result = agent(text)
        print(f"Agent：{result}")