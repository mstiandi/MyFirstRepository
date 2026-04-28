# 搭个model
from langchain_openai import ChatOpenAI
import os
model = ChatOpenAI(
    model = "glm-5.1",
    api_key = os.environ['ZHIPUAI_API_KEY'],
    base_url= "https://open.bigmodel.cn/api/paas/v4/",
    temperature = 0.4, # 控制生成文本的随机程度，值越高生成的文本越随机，值越低生成的文本越确定
    max_tokens = 2048,
    timeout = 60,
    max_retries = 6  # default(默认值就是6) is 6, you can adjust it based on your needs
)

import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient  
from langchain.agents import create_agent

async def main():
    client = MultiServerMCPClient(
        {
            "math": {
                "transport": "http",
                "url": "http://127.0.0.1:8001/mcp",
            },
            "weather": {
                "transport": "http",  # match the server's streamable HTTP transport
                # Ensure you start your weather server on port 8000
                "url": "http://127.0.0.1:8000/mcp", # 自己生成的 4-3-Weather_Server.py 文件的运行结果
            }
        }
    )

    tools = await client.get_tools()
    print("tools:", [t.name for t in tools])
    agent = create_agent(
        model,
        tools  
    )
    math_response = await agent.ainvoke( # ainvoke 是异步调用模型的接口，支持在调用过程中动态注入上下文信息
        {"messages": [{"role": "user", "content": "what's (3 + 5) x 12?"}]}
    )
    import sys
    sys.stdout.flush()
    # 异步 同时invoke
    try:
        weather_response = await agent.ainvoke({"messages": [{"role": "user", "content": "what is the weather in nyc?"}]})
    except Exception as e:
        print("weather invoke raised:", repr(e))
        import traceback
        traceback.print_exc()
        weather_response = None
    print("=================================weather_response received==================================")
    print(math_response)
    print("=================================math_response end==========================================")
    print("=================================weather_response start========================================")
    print(weather_response)
    print("=================================weather_response end==========================================")
# 在 notebook 中直接使用 await 以在已有事件循环中运行
if __name__ == "__main__":
    asyncio.run(main())