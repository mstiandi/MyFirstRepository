"""
修复脚本：将 `delete_database` 显式包装为 `Tool` 并打印 agent.tools 用于诊断。
在 notebook 中，你可以 `from Advanced_Usage.fix_delete_database import build_agent, delete_database_impl`，
然后使用 `delete_database_tool = Tool.from_function(func=delete_database_impl, name="delete_database")` 来确保注入正确。
"""
import os
from langchain.tools import Tool
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
try:
    from langgraph.checkpoint.memory import InMemorySaver
except Exception:
    InMemorySaver = None


def delete_database_impl(name: str) -> str:
    if os.path.exists(name):
        os.remove(name)
        return f"数据库 '{name}' 已成功删除！"
    return f"数据库 '{name}' 不存在！"


def build_agent(model, middleware=None, checkpointer=None, system_prompt=None):
    delete_database_tool = Tool.from_function(func=delete_database_impl, name="delete_database", description="删除指定名字的数据库")
    agent = create_agent(
        model=model,
        tools=[delete_database_tool],
        system_prompt=system_prompt or "你是一个严格执行指令的助手。当用户要求执行操作时，你必须调用对应的工具。",
        middleware=middleware or [],
        checkpointer=checkpointer or InMemorySaver() if InMemorySaver else None,
    )
    print('agent tools types:', [type(t) for t in getattr(agent, 'tools', [])])
    print('agent tools names:', [getattr(t, 'name', getattr(t, '__name__', repr(t))) for t in getattr(agent, 'tools', [])])
    return agent


if __name__ == '__main__':
    print('将此文件导入到 notebook，并调用 build_agent(model) 来构建并诊断 agent。')
