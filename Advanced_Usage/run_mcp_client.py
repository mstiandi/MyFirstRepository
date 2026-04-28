import os
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp.shared.exceptions import McpError

async def main():
    # 请确保已在环境变量中设置 MCP_AUTH_TOKEN 并且服务器（4-2-3-Combined_Server.py）已启动
    client = MultiServerMCPClient(
        {
            "MyServices":{
                "transport": "http",
                "url": "http://127.0.0.1:8000/mcp",
                "headers": {
                    "Authorization": "Bearer " + os.environ.get('MCP_AUTH_TOKEN', "")
                }
            }
        }
    )

    # 加载该服务上的所有资源（Blob 列表）
    blobs = await client.get_resources("MyServices")
    if not blobs:
        print("No blobs returned. Check server and MCP_AUTH_TOKEN.")
        return

    # 只打印第一个资源的元数据与内容（按用户要求）
    blob = blobs[0]
    meta = getattr(blob, 'metadata', None) or {}
    mimetype = getattr(blob, 'mimetype', None) or meta.get('mime_type') or meta.get('mimetype')

    print(f"URI: {meta.get('uri')}")
    print(f"MIME type: {mimetype}")

    # as_string() 可能是同步或异步方法，先尝试同步调用，失败再尝试异步
    try:
        content = blob.as_string()
    except TypeError:
        # 如果 as_string 是 coroutine
        content = await blob.as_string()
    except Exception as e:
        content = f"(failed to read blob content: {e})"

    print("--- content start ---")
    print(content)
    print("--- content end ---")

    # --- 列出并获取 prompts，帮助定位 Unknown prompt 问题 ---
    try:
        async with client.session("MyServices") as session:
            try:
                prompts_list = await session.list_prompts()
                prompt_names = [p.name for p in prompts_list.prompts]
                print("Available prompts:", prompt_names)
            except Exception as e:
                print("list_prompts failed:", repr(e))

            # 使用 adapter 层的 client.get_prompt 来获取 LangChain 消息对象（带 .content）
            try:
                prompt_messages = await client.get_prompt("MyServices", "summarize")
                print("Loaded 'summarize' prompt messages:")
                for msg in prompt_messages:
                    # msg 是 HumanMessage 或 AIMessage，包含 content 属性
                    print(f"- ({msg.__class__.__name__}) {msg.content}")
            except McpError as me:
                print("MCP Error when fetching prompt via session:", me)
            except Exception as e:
                print("Failed to get prompt via adapter client:", repr(e))
    except Exception as e:
        print("Failed to open session for prompts:", repr(e))

if __name__ == '__main__':
    await main()
