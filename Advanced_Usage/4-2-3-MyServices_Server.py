from fastmcp import FastMCP
from fastmcp.server.auth.providers.debug import DebugTokenVerifier
import os
import json

# ── 鉴权 ──────────────────────────────────────────────
auth = DebugTokenVerifier(
    validate=lambda token: token == os.environ.get("MCP_AUTH_TOKEN")
)
mcp = FastMCP("MyServices", auth=auth)


# ═══════════════════════════════════════════════════════
#  Tools
# ═══════════════════════════════════════════════════════

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b


@mcp.tool()
async def get_weather(location: str) -> str:
    """Get weather for location."""
    return f"It's always sunny in {location}!"


# ═══════════════════════════════════════════════════════
#  Resources  —  client.get_resources() 会调用
#    session.list_resources()  → 发现 URI
#    session.read_resource(uri) → 读取内容
# ═══════════════════════════════════════════════════════

@mcp.resource(
    uri="urn:example:resources:image_catalog", # urn格式的 URI，表示这是一个命名资源，不是文件或网络地址
    name="image_catalog",
    title="Sample Image Catalog",
    description="A small catalog of sample images exposed as a resource.",
    mime_type="application/json",
)
def image_catalog() -> dict:
    """Return a small catalog of sample images.

    返回 dict，FastMCP 自动序列化为 JSON 文本资源，
    langchain_mcp_adapters 会收到 TextResourceContents，
    最终转为 Blob，可用 blob.as_string() 拿到 JSON 字符串。
    """
    return {
        "images": [
            {"id": "sunset",   "url": "https://example.com/sunset.jpg",   "caption": "Sunset over the sea"},
            {"id": "mountain", "url": "https://example.com/mountain.jpg", "caption": "Snowy mountain"},
            {"id": "city",     "url": "https://example.com/city.jpg",     "caption": "City skyline at night"},
        ]
    }
# =========================================
# # urn 方案（推荐）
# @mcp.resource(uri="urn:example:resources:config")

# # file 方案
# @mcp.resource(uri="file:///data/config.json")

# # http 方案（如果资源是网络文件）
# @mcp.resource(uri="http://example.com/data/config.json")
# =========================================


# ==========================================
# mine_type
# 默认值："application/octet-stream"（二进制流）
# 常见值：
# "text/plain"：纯文本
# "application/json"：JSON 数据
# "image/png"：PNG 图片
# "application/pdf"：PDF 文档
# ===========================================

@mcp.resource(
    uri="file:///data/readme.txt", # file格式
    name="readme",
    title="README",
    description="A sample README text file resource.",
    mime_type="text/plain",
)
def readme_resource() -> str:
    """Return a sample readme text. 

    返回纯文本字符串，mime_type 为 text/plain，
    Blob.as_string() 直接拿到可读文本。
    """
    return (
        "Welcome to MyServices MCP Server!\n"
        "This server provides math tools, weather info, and sample resources."
    )


# ═══════════════════════════════════════════════════════
#  Prompts  —  client.get_prompt() 会调用
#    session.get_prompt(name, arguments)
#    → 返回 PromptMessage 列表
#    → langchain_mcp_adapters 转为 HumanMessage / AIMessage
#
#  重要：函数参数即为 prompt 的 arguments，
#  有默认值的参数是可选的，无默认值的是必选的。
# ═══════════════════════════════════════════════════════

# prompt的修饰不要有任何参数，参数都定义在函数签名里，FastMCP会自动解析并传入
@mcp.prompt
def summarize(text: str = "the provided content") -> str:
    """Summarize the given text concisely.

    text 有默认值，因此可以无参调用 get_prompt("summarize")，
    也可以带参调用 get_prompt("summarize", arguments={"text": "..."})
    """
    return f"Please summarize the following text concisely:\n\n{text}"


@mcp.prompt
def code_review(language: str = "python", focus: str = "general") -> str:
    """Review code in the specified language with a specific focus area.

    language 是必选参数，focus 有默认值是可选参数。
    调用方式：
      get_prompt("code_review", arguments={"language": "python", "focus": "security"})
    """
    # 这段代码是用来分析代码报错的
    return (
        f"Please review the following {language} code, focusing on {focus}:\n\n"
        f"{language}\n# Paste your code here\n```\n\n"
        f"Provide feedback on:\n"
        f"1. Code quality and best practices\n"
        f"2. Potential bugs or issues (especially related to {focus})\n"
        f"3. Suggestions for improvement"
    )


# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)