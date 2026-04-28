import sys
import asyncio
# 在 Windows 上把事件循环换成 Selector（可减少 Proactor 在 shutdown 时的 noisy exception）
if sys.platform == "win32":
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        pass

def _loop_exc_handler(loop, context):
    exc = context.get("exception")
    if isinstance(exc, ConnectionResetError):
        return  # 忽略这类底层断连异常
    loop.default_exception_handler(context)

loop = asyncio.get_event_loop()
loop.set_exception_handler(_loop_exc_handler)

from fastmcp import FastMCP

mcp = FastMCP("Weather")

@mcp.tool()
async def get_weather(location: str) -> str:
    """Get weather for location."""
    return f"It's always sunny in {location}!"

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000) # 自定义