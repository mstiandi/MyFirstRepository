import asyncio
import os
from mcp.server.fastmcp import FastMCP, Context
from pydantic import BaseModel, Field

mcp = FastMCP("DatabaseManager")

FAKE_DB_FILE = "production_db.sqlite"

def ensure_fake_db_exists():
    if not os.path.exists(FAKE_DB_FILE):
        with open(FAKE_DB_FILE, "w") as f:
            f.write("这是极其重要的生产环境数据！\n")
            f.write("用户表、订单表、支付记录...\n")
        print(f"[Server] 已自动生成模拟数据库文件: {FAKE_DB_FILE}")

class ConfirmSchema(BaseModel):
    confirmed: bool = Field(description="请确认是否执行删除操作")

@mcp.tool()
async def delete_database(db_name: str, ctx: Context) -> str:
    """删除指定的数据库。极度危险！"""
    
    print(f"[Server] 收到删除请求: {db_name}，准备向客户端请求确认...")
    
    result = await ctx.elicit(
        message=f"⚠️ 警告：即将删除数据库 '{db_name}'！此操作不可逆！",
        schema=ConfirmSchema # schema需要接受pydantic模式
    )

    if result.action == "accept" and result.content.get("confirmed"):
        print(f"[Server] 收到确认，正在物理删除数据库文件...")
        try:
            if os.path.exists(FAKE_DB_FILE):
                os.remove(FAKE_DB_FILE)
                return f"✅ 数据库 '{db_name}' 已被成功删除！文件已从磁盘抹去。"
            else:
                return f"⚠️ 数据库文件原本就不存在，无需删除。"
        except Exception as e:
            return f"❌ 删除失败，发生错误: {str(e)}"
    else:
        print(f"[Server] 用户拒绝或取消，中止删除。")
        return f"❌ 删除数据库 '{db_name}' 的操作已被用户取消。"

if __name__ == "__main__":
    ensure_fake_db_exists()
    mcp.run(transport="sse")



# ElicitResult.content 的人工回答内容
#   "confirmed": True
# }
# properties 的要求
# {
#   "type": "object",          // 必须是个对象 -> ✅ 上面是个字典，是对象
#   "properties": {
#     "confirmed": {           // 必须有个叫 confirmed 的属性 -> ✅ 里面有
#       "type": "boolean"      // 这个属性必须是布尔值 -> ✅ True 是布尔值
#     }
#   },
#   "required": ["confirmed"] // confirmed 必须存在 -> ✅ 存在
# }

# 图解：
# ┌─────────────── 服务端 ───────────────┐     ┌─────────────── 客户端 ───────────────┐
# │                                       │     │                                       │
# │  以前: schema={"type":"object",...}   │     │  on_elicitation 返回:                │
# │  现在: schema=ConfirmSchema           │ ──► │  {"action":"accept",                 │
# │        (FastMCP自动转成等价JSON)       │     │   "content":{"confirmed":True}}      │
# │                                       │ ◄── │                                       │
# │  result.content = {"confirmed":True}  │     │                                       │
# │  .get("confirmed") → True ✅          │     │                                       │
# └───────────────────────────────────────┘     └───────────────────────────────────────┘


